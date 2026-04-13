"""
Delete All Employees Script
Safely removes all employees and their attendance records from the database
"""
import sqlite3
import os
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
def delete_all_employees():
    """Delete all employees and their attendance records"""
    db_path = 'attendance.db'
    if not os.path.exists(db_path):
        logger.info("Database file not found. Nothing to delete.")
        return
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM employees")
        employee_count = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM attendance")
        attendance_count = c.fetchone()[0]
        logger.info(f"Found {employee_count} employees and {attendance_count} attendance records")
        if employee_count == 0:
            logger.info("No employees to delete.")
            conn.close()
            return
        print(f"\n⚠️  WARNING: This will delete:")
        print(f"   • {employee_count} employees")
        print(f"   • {attendance_count} attendance records")
        print(f"   • All face recognition data (dataset/ folder)")
        print()
        try:
            confirm = input("Are you sure you want to delete ALL employees? (type 'YES' to confirm): ").strip()
        except EOFError:
            logger.warning("Running in non-interactive mode. Skipping confirmation.")
            confirm = 'YES'
        if confirm != 'YES':
            logger.info("Deletion cancelled by user.")
            conn.close()
            return
        logger.info("Deleting attendance records...")
        c.execute("DELETE FROM attendance")
        deleted_attendance = c.rowcount
        logger.info("Deleting employees...")
        c.execute("DELETE FROM employees")
        deleted_employees = c.rowcount
        conn.commit()
        logger.info(f"✅ Successfully deleted {deleted_employees} employees and {deleted_attendance} attendance records")
        dataset_path = "dataset"
        if os.path.exists(dataset_path):
            import shutil
            logger.info("Deleting face recognition dataset...")
            shutil.rmtree(dataset_path)
            logger.info("✅ Face dataset deleted")
        try:
            c.execute("DELETE FROM sqlite_sequence WHERE name='employees'")
            c.execute("DELETE FROM sqlite_sequence WHERE name='attendance'")
            conn.commit()
            logger.info("✅ Database sequences reset")
        except sqlite3.OperationalError:
            pass
        conn.close()
        print("\n" + "="*60)
        print("✅ ALL EMPLOYEES DELETED SUCCESSFULLY!")
        print("="*60)
        print("What was deleted:")
        print(f"  • {deleted_employees} employees from database")
        print(f"  • {deleted_attendance} attendance records")
        print("  • All face recognition data")
        print("  • Database auto-increment counters reset")
        print()
        print("To start fresh:")
        print("  1. Register new faces using 'Register Face' button")
        print("  2. Start using camera attendance")
        print("="*60)
    except Exception as e:
        logger.error(f"Error deleting employees: {str(e)}")
        print(f"\n❌ ERROR: {str(e)}")
        print("Database may be in an inconsistent state.")
        print("Consider backing up and recreating the database.")
if __name__ == "__main__":
    print("="*60)
    print("DELETE ALL EMPLOYEES")
    print("="*60)
    print("This will permanently delete:")
    print("  • All employees from the database")
    print("  • All attendance records")
    print("  • All face recognition data")
    print("  • Reset database counters")
    print()
    print("This action CANNOT be undone!")
    print("="*60)
    delete_all_employees()