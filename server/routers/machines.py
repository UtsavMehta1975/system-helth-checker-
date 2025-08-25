"""
Machines router for dashboard API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.orm import selectinload
from typing import Optional
import csv
import io
import logging
from datetime import datetime

from database import get_db
from models import (
    Machine, HealthReport, MachineWithLatestReport, 
    MachineListResponse, MachineResponse, HealthReportResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()

# More specific routes first
@router.get("/machines/stats")
async def get_machine_stats(db: AsyncSession = Depends(get_db)):
    """
    Get machine statistics for dashboard
    """
    try:
        # Get total machine count
        total_machines_result = await db.execute(select(func.count(Machine.id)))
        total_machines = total_machines_result.scalar() or 0
        
        # Get machines by OS
        os_stats_result = await db.execute(
            select(Machine.os_name, func.count(Machine.id))
            .group_by(Machine.os_name)
        )
        os_stats = dict(os_stats_result.all()) if os_stats_result.all() else {}
        
        # Get machines with issues (simplified approach)
        machines_with_issues = 0
        if total_machines > 0:
            # Get all machines with their latest reports
            machines_result = await db.execute(select(Machine))
            machines = machines_result.scalars().all()
            
            for machine in machines:
                try:
                    latest_report_query = select(HealthReport).where(
                        HealthReport.machine_id == machine.machine_id
                    ).order_by(desc(HealthReport.timestamp)).limit(1)
                    
                    latest_report_result = await db.execute(latest_report_query)
                    latest_report = latest_report_result.scalar_one_or_none()
                    
                    if latest_report:
                        has_issues = (
                            not latest_report.encrypted or
                            not latest_report.os_updated or
                            not latest_report.antivirus_status or
                            not latest_report.sleep_settings
                        )
                        if has_issues:
                            machines_with_issues += 1
                except Exception as e:
                    logger.warning(f"Error checking issues for machine {machine.machine_id}: {e}")
                    continue
        
        return {
            "total_machines": total_machines,
            "machines_with_issues": machines_with_issues,
            "machines_healthy": total_machines - machines_with_issues,
            "os_distribution": os_stats,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error retrieving machine stats: {e}")
        # Return default stats instead of throwing error
        return {
            "total_machines": 0,
            "machines_with_issues": 0,
            "machines_healthy": 0,
            "os_distribution": {},
            "last_updated": datetime.utcnow().isoformat(),
            "error": "Failed to retrieve statistics"
        }

@router.get("/machines/export")
async def export_machines_csv(
    os: Optional[str] = Query(None, description="Filter by operating system"),
    has_issues: Optional[bool] = Query(None, description="Filter by health issues"),
    db: AsyncSession = Depends(get_db)
):
    """
    Export machines data as CSV
    """
    try:
        # Build query similar to get_machines
        query = select(Machine).options(selectinload(Machine.health_reports))
        
        if os:
            query = query.where(Machine.os_name.ilike(f"%{os}%"))
        
        result = await db.execute(query)
        machines = result.scalars().all()
        
        # Create CSV data
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            "Machine ID", "Hostname", "OS", "OS Version", "Last IP", 
            "Last Updated", "Disk Encrypted", "OS Updated", 
            "Antivirus Status", "Sleep Settings", "Has Issues"
        ])
        
        # Write data rows
        for machine in machines:
            # Get latest health report
            latest_report_query = select(HealthReport).where(
                HealthReport.machine_id == machine.machine_id
            ).order_by(desc(HealthReport.timestamp)).limit(1)
            
            latest_report_result = await db.execute(latest_report_query)
            latest_report = latest_report_result.scalar_one_or_none()
            
            # Determine if machine has issues
            has_issues_flag = False
            if latest_report:
                has_issues_flag = (
                    not latest_report.encrypted or
                    not latest_report.os_updated or
                    not latest_report.antivirus_status or
                    not latest_report.sleep_settings
                )
            
            # Apply has_issues filter if specified
            if has_issues is not None and has_issues != has_issues_flag:
                continue
            
            writer.writerow([
                machine.machine_id,
                machine.hostname,
                machine.os_name,
                machine.os_version,
                machine.last_ip or "",
                machine.last_updated.isoformat(),
                latest_report.encrypted if latest_report else "Unknown",
                latest_report.os_updated if latest_report else "Unknown",
                latest_report.antivirus_status if latest_report else "Unknown",
                latest_report.sleep_settings if latest_report else "Unknown",
                "Yes" if has_issues_flag else "No"
            ])
        
        output.seek(0)
        
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=machines.csv"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting machines: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to export machines"
        )

@router.get("/machines/{machine_id}")
async def get_machine(machine_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get specific machine details with latest health report
    """
    try:
        # Get machine
        machine_query = select(Machine).where(Machine.machine_id == machine_id)
        machine_result = await db.execute(machine_query)
        machine = machine_result.scalar_one_or_none()
        
        if not machine:
            raise HTTPException(
                status_code=404,
                detail="Machine not found"
            )
        
        # Get latest health report
        latest_report_query = select(HealthReport).where(
            HealthReport.machine_id == machine.machine_id
        ).order_by(desc(HealthReport.timestamp)).limit(1)
        
        latest_report_result = await db.execute(latest_report_query)
        latest_report = latest_report_result.scalar_one_or_none()
        
        # Determine if machine has issues
        has_issues_flag = False
        if latest_report:
            has_issues_flag = (
                not latest_report.encrypted or
                not latest_report.os_updated or
                not latest_report.antivirus_status or
                not latest_report.sleep_settings
            )
        
        # Create responses
        machine_response = MachineResponse(
            id=machine.id,
            machine_id=machine.machine_id,
            hostname=machine.hostname,
            os_name=machine.os_name,
            os_version=machine.os_version,
            last_ip=machine.last_ip,
            last_updated=machine.last_updated
        )
        
        latest_report_response = None
        if latest_report:
            latest_report_response = HealthReportResponse(
                id=latest_report.id,
                machine_id=latest_report.machine_id,
                timestamp=latest_report.timestamp,
                encrypted=latest_report.encrypted,
                os_updated=latest_report.os_updated,
                antivirus_status=latest_report.antivirus_status,
                sleep_settings=latest_report.sleep_settings,
                report_hash=latest_report.report_hash
            )
        
        return MachineWithLatestReport(
            machine=machine_response,
            latest_report=latest_report_response,
            has_issues=has_issues_flag
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving machine: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve machine"
        )

# General route last
@router.get("/machines", response_model=MachineListResponse)
async def get_machines(
    os: Optional[str] = Query(None, description="Filter by operating system"),
    has_issues: Optional[bool] = Query(None, description="Filter by health issues"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all machines with their latest health reports
    
    Supports filtering by operating system and health issues.
    """
    try:
        # Build base query
        query = select(Machine).options(selectinload(Machine.health_reports))
        
        # Apply OS filter
        if os:
            query = query.where(Machine.os_name.ilike(f"%{os}%"))
        
        # Apply pagination
        query = query.offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        machines = result.scalars().all()
        
        # Get total count for pagination
        count_query = select(func.count(Machine.id))
        if os:
            count_query = count_query.where(Machine.os_name.ilike(f"%{os}%"))
        
        count_result = await db.execute(count_query)
        total_count = count_result.scalar()
        
        # Build response with latest reports
        machine_responses = []
        for machine in machines:
            # Get latest health report
            latest_report_query = select(HealthReport).where(
                HealthReport.machine_id == machine.machine_id
            ).order_by(desc(HealthReport.timestamp)).limit(1)
            
            latest_report_result = await db.execute(latest_report_query)
            latest_report = latest_report_result.scalar_one_or_none()
            
            # Determine if machine has issues
            has_issues_flag = False
            if latest_report:
                has_issues_flag = (
                    not latest_report.encrypted or
                    not latest_report.os_updated or
                    not latest_report.antivirus_status or
                    not latest_report.sleep_settings
                )
            
            # Apply has_issues filter if specified
            if has_issues is not None and has_issues != has_issues_flag:
                continue
            
            # Create machine response
            machine_response = MachineResponse(
                id=machine.id,
                machine_id=machine.machine_id,
                hostname=machine.hostname,
                os_name=machine.os_name,
                os_version=machine.os_version,
                last_ip=machine.last_ip,
                last_updated=machine.last_updated
            )
            
            # Create latest report response if exists
            latest_report_response = None
            if latest_report:
                latest_report_response = HealthReportResponse(
                    id=latest_report.id,
                    machine_id=latest_report.machine_id,
                    timestamp=latest_report.timestamp,
                    encrypted=latest_report.encrypted,
                    os_updated=latest_report.os_updated,
                    antivirus_status=latest_report.antivirus_status,
                    sleep_settings=latest_report.sleep_settings,
                    report_hash=latest_report.report_hash
                )
            
            machine_with_report = MachineWithLatestReport(
                machine=machine_response,
                latest_report=latest_report_response,
                has_issues=has_issues_flag
            )
            
            machine_responses.append(machine_with_report)
        
        return MachineListResponse(
            machines=machine_responses,
            total_count=total_count
        )
        
    except Exception as e:
        logger.error(f"Error retrieving machines: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve machines"
        )
