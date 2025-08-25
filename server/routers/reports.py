"""
Reports router for handling agent health report submissions
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from slowapi.util import get_remote_address
from slowapi import Limiter
import logging

from database import get_db
from models import (
    HealthReport, Machine, HealthReportCreate, 
    HealthReportResponse, ReportResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

@router.post("/report", response_model=ReportResponse)
@limiter.limit("10/minute")  # Rate limit: 10 reports per minute per IP
async def submit_health_report(
    report_data: HealthReportCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Submit a health report from an agent
    
    This endpoint receives health reports from monitoring agents and stores them
    in the database. It also updates the machine record with the latest information.
    """
    try:
        # Check if this report hash has already been processed (defense in depth)
        existing_report = await db.execute(
            select(HealthReport).where(
                and_(
                    HealthReport.machine_id == report_data.machine_id,
                    HealthReport.report_hash == report_data.report_hash
                )
            )
        )
        
        if existing_report.scalar_one_or_none():
            logger.info(f"Duplicate report hash received for machine {report_data.machine_id}")
            return ReportResponse(
                message="Report already processed",
                machine_id=report_data.machine_id,
                report_id=0,
                timestamp=report_data.timestamp
            )
        
        # Find or create machine record
        machine = await db.execute(
            select(Machine).where(Machine.machine_id == report_data.machine_id)
        )
        machine = machine.scalar_one_or_none()
        
        if not machine:
            # Create new machine record
            machine = Machine(
                machine_id=report_data.machine_id,
                hostname=report_data.hostname,
                os_name=report_data.os_name,
                os_version=report_data.os_version,
                last_ip=request.client.host if request.client else None
            )
            db.add(machine)
            logger.info(f"Created new machine record: {report_data.machine_id}")
        else:
            # Update existing machine record
            machine.hostname = report_data.hostname
            machine.os_name = report_data.os_name
            machine.os_version = report_data.os_version
            machine.last_ip = request.client.host if request.client else None
            machine.last_updated = report_data.timestamp
            logger.info(f"Updated machine record: {report_data.machine_id}")
        
        # Create health report
        health_report = HealthReport(
            machine_id=report_data.machine_id,
            timestamp=report_data.timestamp,
            encrypted=report_data.disk_encrypted,
            os_updated=report_data.os_updated,
            antivirus_status=report_data.antivirus_status,
            sleep_settings=report_data.sleep_settings,
            report_hash=report_data.report_hash
        )
        
        db.add(health_report)
        await db.commit()
        await db.refresh(health_report)
        
        logger.info(f"Health report submitted successfully for machine {report_data.machine_id}")
        
        return ReportResponse(
            message="Health report submitted successfully",
            machine_id=report_data.machine_id,
            report_id=health_report.id,
            timestamp=report_data.timestamp
        )
        
    except Exception as e:
        await db.rollback()
        logger.error(f"Error submitting health report: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to submit health report"
        )

@router.get("/report/{machine_id}/latest", response_model=HealthReportResponse)
async def get_latest_report(
    machine_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get the latest health report for a specific machine
    """
    try:
        # Get the latest report for the machine
        result = await db.execute(
            select(HealthReport)
            .where(HealthReport.machine_id == machine_id)
            .order_by(HealthReport.timestamp.desc())
            .limit(1)
        )
        
        report = result.scalar_one_or_none()
        
        if not report:
            raise HTTPException(
                status_code=404,
                detail=f"No health reports found for machine {machine_id}"
            )
        
        return report
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving latest report: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve health report"
        )

@router.get("/report/{machine_id}/history", response_model=list[HealthReportResponse])
async def get_report_history(
    machine_id: str,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    Get health report history for a specific machine
    """
    try:
        if limit < 1 or limit > 100:
            raise HTTPException(
                status_code=400,
                detail="Limit must be between 1 and 100"
            )
        
        # Get recent reports for the machine
        result = await db.execute(
            select(HealthReport)
            .where(HealthReport.machine_id == machine_id)
            .order_by(HealthReport.timestamp.desc())
            .limit(limit)
        )
        
        reports = result.scalars().all()
        
        if not reports:
            raise HTTPException(
                status_code=404,
                detail=f"No health reports found for machine {machine_id}"
            )
        
        return reports
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving report history: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve report history"
        )
