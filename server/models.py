"""
Data models for System Health Monitoring
Pydantic models for API validation and SQLAlchemy models for database
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

# SQLAlchemy Models
class Machine(Base):
    """Database model for machines"""
    __tablename__ = "machines"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    machine_id = Column(String(36), unique=True, index=True, nullable=False)
    hostname = Column(String(255), nullable=False)
    os_name = Column(String(50), nullable=False)
    os_version = Column(String(100), nullable=False)
    last_ip = Column(String(45), nullable=True)  # IPv6 compatible
    last_updated = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship to health reports
    health_reports = relationship("HealthReport", back_populates="machine", cascade="all, delete-orphan")

class HealthReport(Base):
    """Database model for health reports"""
    __tablename__ = "health_reports"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    machine_id = Column(String(36), ForeignKey("machines.machine_id", ondelete="CASCADE"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    encrypted = Column(Boolean, nullable=False)
    os_updated = Column(Boolean, nullable=False)
    antivirus_status = Column(Boolean, nullable=False)
    sleep_settings = Column(Boolean, nullable=False)
    report_hash = Column(String(32), nullable=False)  # MD5 hash
    
    # Relationship to machine
    machine = relationship("Machine", back_populates="health_reports")

# Pydantic Models for API
class HealthReportCreate(BaseModel):
    """Pydantic model for creating health reports"""
    machine_id: str = Field(..., description="Unique machine identifier")
    hostname: str = Field(..., description="Machine hostname")
    os_name: str = Field(..., description="Operating system name")
    os_version: str = Field(..., description="Operating system version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Report timestamp")
    disk_encrypted: bool = Field(..., description="Disk encryption status")
    os_updated: bool = Field(..., description="OS update status")
    antivirus_status: bool = Field(..., description="Antivirus status")
    sleep_settings: bool = Field(..., description="Sleep settings status")
    report_hash: str = Field(..., description="Report hash for change detection")

class HealthReportResponse(BaseModel):
    """Pydantic model for health report responses"""
    id: int
    machine_id: str
    timestamp: datetime
    encrypted: bool
    os_updated: bool
    antivirus_status: bool
    sleep_settings: bool
    report_hash: str
    
    class Config:
        from_attributes = True

class MachineResponse(BaseModel):
    """Pydantic model for machine responses"""
    id: int
    machine_id: str
    hostname: str
    os_name: str
    os_version: str
    last_ip: Optional[str]
    last_updated: datetime
    
    class Config:
        from_attributes = True

class MachineWithLatestReport(BaseModel):
    """Pydantic model for machines with their latest health report"""
    machine: MachineResponse
    latest_report: Optional[HealthReportResponse] = None
    has_issues: bool = Field(..., description="Whether the machine has any health issues")
    
    class Config:
        from_attributes = True

class MachineListResponse(BaseModel):
    """Pydantic model for machine list responses"""
    machines: List[MachineWithLatestReport]
    total_count: int
    last_updated: datetime = Field(default_factory=datetime.utcnow)

class ReportResponse(BaseModel):
    """Pydantic model for report submission responses"""
    message: str
    machine_id: str
    report_id: int
    timestamp: datetime

# Query parameter models
class MachineFilters(BaseModel):
    """Pydantic model for machine filtering"""
    os: Optional[str] = Field(None, description="Filter by operating system")
    has_issues: Optional[bool] = Field(None, description="Filter by health issues")
    limit: int = Field(100, ge=1, le=1000, description="Number of results to return")
    offset: int = Field(0, ge=0, description="Number of results to skip")
