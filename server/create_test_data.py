#!/usr/bin/env python3
"""
Script to create test data for the System Health Monitoring dashboard
This will add sample machines and health reports to demonstrate the system
"""

import asyncio
import sys
import os
import uuid
from datetime import datetime, timedelta
import random

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import get_db
from models import Machine, HealthReport

async def create_test_data():
    """Create test machines and health reports"""
    print("Creating test data for System Health Monitoring...")
    
    async for db in get_db():
        try:
            # Create test machines
            test_machines = [
                {
                    "machine_id": str(uuid.uuid4()),
                    "hostname": "DESKTOP-ABC123",
                    "os_name": "Windows",
                    "os_version": "Windows 11 Pro",
                    "last_ip": "192.168.1.100"
                },
                {
                    "machine_id": str(uuid.uuid4()),
                    "hostname": "MACBOOK-PRO-001",
                    "os_name": "macOS",
                    "os_version": "macOS Sonoma 14.0",
                    "last_ip": "192.168.1.101"
                },
                {
                    "machine_id": str(uuid.uuid4()),
                    "hostname": "UBUNTU-SERVER-01",
                    "os_name": "Linux",
                    "os_version": "Ubuntu 22.04 LTS",
                    "last_ip": "192.168.1.102"
                },
                {
                    "machine_id": str(uuid.uuid4()),
                    "hostname": "WINDOWS-LAPTOP-01",
                    "os_name": "Windows",
                    "os_version": "Windows 10 Pro",
                    "last_ip": "192.168.1.103"
                },
                {
                    "machine_id": str(uuid.uuid4()),
                    "hostname": "DEBIAN-WORKSTATION",
                    "os_name": "Linux",
                    "os_version": "Debian 12",
                    "last_ip": "192.168.1.104"
                }
            ]
            
            # Create machines
            created_machines = []
            for machine_data in test_machines:
                machine = Machine(
                    machine_id=machine_data["machine_id"],
                    hostname=machine_data["hostname"],
                    os_name=machine_data["os_name"],
                    os_version=machine_data["os_version"],
                    last_ip=machine_data["last_ip"],
                    last_updated=datetime.utcnow() - timedelta(hours=random.randint(1, 24))
                )
                db.add(machine)
                created_machines.append(machine)
            
            await db.commit()
            print(f"✅ Created {len(created_machines)} test machines")
            
            # Create health reports for each machine
            total_reports = 0
            for machine in created_machines:
                # Create 3-5 health reports per machine (with different timestamps)
                num_reports = random.randint(3, 5)
                
                for i in range(num_reports):
                    # Create timestamp (most recent first)
                    timestamp = datetime.utcnow() - timedelta(
                        hours=random.randint(1, 168),  # Last week
                        minutes=random.randint(0, 59)
                    )
                    
                    # Random health status (some machines have issues)
                    has_issues = random.random() < 0.3  # 30% chance of issues
                    
                    if has_issues:
                        # Create some health issues
                        encrypted = random.choice([True, False])
                        os_updated = random.choice([True, False])
                        antivirus_status = random.choice([True, False])
                        sleep_settings = random.choice([True, False])
                    else:
                        # All healthy
                        encrypted = True
                        os_updated = True
                        antivirus_status = True
                        sleep_settings = True
                    
                    # Create report hash (shorter version)
                    report_hash = f"test_{i:02d}"
                    
                    health_report = HealthReport(
                        machine_id=machine.machine_id,
                        timestamp=timestamp,
                        encrypted=encrypted,
                        os_updated=os_updated,
                        antivirus_status=antivirus_status,
                        sleep_settings=sleep_settings,
                        report_hash=report_hash
                    )
                    
                    db.add(health_report)
                    total_reports += 1
            
            await db.commit()
            print(f"✅ Created {total_reports} health reports")
            
            # Show summary
            print("\n📊 Test Data Summary:")
            print(f"   • Machines: {len(created_machines)}")
            print(f"   • Health Reports: {total_reports}")
            print(f"   • Average reports per machine: {total_reports / len(created_machines):.1f}")
            
            # Show machine details
            print("\n🖥️  Created Machines:")
            for machine in created_machines:
                print(f"   • {machine.hostname} ({machine.os_name} {machine.os_version})")
            
            print("\n🎉 Test data created successfully!")
            print("   You can now refresh your dashboard to see the data.")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating test data: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    print("🚀 System Health Monitoring - Test Data Generator")
    print("=" * 50)
    
    success = asyncio.run(create_test_data())
    
    if success:
        print("\n✅ Test data generation completed!")
        print("   Your dashboard should now show sample machines and health data.")
    else:
        print("\n❌ Test data generation failed!")
        print("   Please check the error messages above.")
