#!/usr/bin/env python3
"""
Script to clear test data from the System Health Monitoring database
This will remove all test machines and health reports
"""

import asyncio
import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import get_db
from models import Machine, HealthReport
from sqlalchemy import delete, text

async def clear_test_data():
    """Clear all test data from the database"""
    print("Clearing test data from System Health Monitoring...")
    
    async for db in get_db():
        try:
            # Count existing data
            machines_result = await db.execute(text("SELECT COUNT(*) FROM machines"))
            machines_count = machines_result.scalar()
            
            reports_result = await db.execute(text("SELECT COUNT(*) FROM health_reports"))
            reports_count = reports_result.scalar()
            
            print(f"Found {machines_count} machines and {reports_count} health reports")
            
            # Clear all data
            await db.execute(delete(HealthReport))
            await db.execute(delete(Machine))
            
            await db.commit()
            
            print("✅ All test data cleared successfully!")
            print("   Database is now empty and ready for real machine data.")
            
            return True
            
        except Exception as e:
            print(f"❌ Error clearing test data: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    print("🧹 System Health Monitoring - Test Data Cleaner")
    print("=" * 50)
    
    success = asyncio.run(clear_test_data())
    
    if success:
        print("\n✅ Database cleared successfully!")
        print("   Only real machine data will be shown now.")
    else:
        print("\n❌ Failed to clear database!")
        print("   Please check the error messages above.")
