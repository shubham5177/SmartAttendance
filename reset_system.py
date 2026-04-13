"""
Reset Database - Delete All Employees and Start Fresh
This script completely resets the attendance system for a fresh start
"""

import sqlite3
import os
import shutil
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def reset_database():
    """Completely reset the attendance system"""

    print("="*70)
    print("🔄 RESETTING ATTENDANCE SYSTEM - STARTING FRESH")
    print("="*70)

    db_path = 'attendance.db'

    # Check if database exists
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()

            # Get current counts before deletion
            c.execute("SELECT COUNT(*) FROM employees")
            employee_count = c.fetchone()[0]

            c.execute("SELECT COUNT(*) FROM attendance")
            attendance_count = c.fetchone()[0]

            print(f"📊 Current data: {employee_count} employees, {attendance_count} attendance records")

            # Delete attendance records first (foreign key constraint)
            logger.info("Deleting attendance records...")
            c.execute("DELETE FROM attendance")
            deleted_attendance = c.rowcount

            # Delete employees
            logger.info("Deleting employees...")
            c.execute("DELETE FROM employees")
            deleted_employees = c.rowcount

            # Reset auto-increment counters
            try:
                c.execute("DELETE FROM sqlite_sequence WHERE name='employees'")
                c.execute("DELETE FROM sqlite_sequence WHERE name='attendance'")
                logger.info("Database sequences reset")
            except sqlite3.OperationalError:
                pass  # sqlite_sequence may not exist

            conn.commit()
            conn.close()

            print(f"✅ Deleted {deleted_employees} employees and {deleted_attendance} attendance records")

        except Exception as e:
            logger.error(f"Error resetting database: {str(e)}")
            print(f"❌ Database error: {str(e)}")
            return False
    else:
        print("ℹ️  No database file found (will be created fresh)")

    # Delete face recognition dataset
    dataset_path = "dataset"
    if os.path.exists(dataset_path):
        try:
            logger.info("Deleting face recognition dataset...")
            shutil.rmtree(dataset_path)
            print("✅ Face recognition dataset deleted")
        except Exception as e:
            logger.error(f"Error deleting dataset: {str(e)}")
            print(f"⚠️  Could not delete dataset: {str(e)}")

    # Delete CSV file if it exists
    csv_path = "attendance.csv"
    if os.path.exists(csv_path):
        try:
            os.remove(csv_path)
            print("✅ Old attendance CSV file deleted")
        except Exception as e:
            logger.error(f"Error deleting CSV: {str(e)}")

    # Delete log files
    log_files = ["recognition.log"]
    for log_file in log_files:
        if os.path.exists(log_file):
            try:
                os.remove(log_file)
                print(f"✅ Log file '{log_file}' deleted")
            except Exception as e:
                logger.error(f"Error deleting log: {str(e)}")

    print("\n" + "="*70)
    print("🎉 SYSTEM RESET COMPLETE!")
    print("="*70)
    print("What was reset:")
    print("  ✅ All employees deleted from database")
    print("  ✅ All attendance records deleted")
    print("  ✅ Face recognition dataset deleted")
    print("  ✅ Database auto-increment counters reset")
    print("  ✅ Old CSV file deleted")
    print("  ✅ Log files cleaned")
    print()
    print("🚀 Ready for fresh start!")
    print("="*70)

    return True

if __name__ == "__main__":
    reset_database()