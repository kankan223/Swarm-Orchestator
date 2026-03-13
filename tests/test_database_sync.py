"""
Swarm Integrity Test Suite - Database-to-UI Sync Tests
Verifies TechSummit 2026 demo data accessibility and integrity
"""

import sqlite3
import sys
import os
from pathlib import Path
from typing import Dict, List, Tuple, Optional


class DatabaseSyncValidator:
    """Validate database data and UI synchronization"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            # Default to backend database location
            self.db_path = Path(__file__).parent.parent / "backend" / "els_dev.db"
        else:
            self.db_path = Path(db_path)
            
        self.connection = None
        
    def connect(self) -> bool:
        """Establish database connection"""
        try:
            self.connection = sqlite3.connect(str(self.db_path))
            self.connection.row_factory = sqlite3.Row  # Enable dict-like access
            print(f"✅ Connected to database: {self.db_path}")
            return True
        except Exception as e:
            print(f"❌ Database connection failed: {str(e)}")
            return False
    
    def check_database_exists(self) -> Tuple[str, str]:
        """Check if database file exists and is accessible"""
        print("\n🗄️  Checking Database Existence...")
        
        if not self.db_path.exists():
            return "FAILED", f"Database file not found: {self.db_path}"
        
        if not self.db_path.is_file():
            return "FAILED", f"Database path is not a file: {self.db_path}"
            
        # Check file size
        file_size = self.db_path.stat().st_size
        if file_size == 0:
            return "FAILED", "Database file is empty"
            
        return "PASSED", f"Database found ({file_size} bytes)"
    
    def check_table_structure(self) -> Tuple[str, str]:
        """Check if required tables exist with proper structure"""
        print("\n🏗️  Checking Table Structure...")
        
        required_tables = {
            'participants': ['id', 'name', 'email', 'role', 'company', 'registered'],
            'events': ['id', 'name', 'description', 'date', 'location'],
            'sessions': ['id', 'title', 'speaker_id', 'event_id', 'time_slot'],
            'approvals': ['id', 'event_id', 'agent_id', 'action_type', 'status']
        }
        
        cursor = self.connection.cursor()
        
        try:
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            existing_tables = {row[0] for row in cursor.fetchall()}
            
            missing_tables = set(required_tables.keys()) - existing_tables
            if missing_tables:
                return "FAILED", f"Missing tables: {missing_tables}"
            
            # Check table structures
            for table_name, required_columns in required_tables.items():
                cursor.execute(f"PRAGMA table_info({table_name});")
                table_columns = {row[1] for row in cursor.fetchall()}
                
                missing_columns = set(required_columns) - table_columns
                if missing_columns:
                    return "FAILED", f"Table '{table_name}' missing columns: {missing_columns}"
            
            return "PASSED", f"All required tables and columns present"
            
        except Exception as e:
            return "FAILED", f"Error checking table structure: {str(e)}"
    
    def check_techsummit_demo_data(self) -> Tuple[str, str]:
        """Check TechSummit 2026 demo data availability"""
        print("\n🎯 Checking TechSummit 2026 Demo Data...")
        
        cursor = self.connection.cursor()
        
        try:
            # Check events table for TechSummit 2026
            cursor.execute("SELECT * FROM events WHERE name LIKE '%TechSummit%' OR name LIKE '%2026%';")
            events = cursor.fetchall()
            
            if not events:
                return "FAILED", "No TechSummit 2026 events found in database"
            
            event = events[0]
            print(f"📋 Found event: {event['name']}")
            
            # Check participants count
            cursor.execute("SELECT COUNT(*) as count FROM participants WHERE event_id = ?;", (event['id'],))
            participant_count = cursor.fetchone()['count']
            
            if participant_count == 0:
                return "FAILED", "No participants found for TechSummit 2026"
            
            print(f"👥 Participants: {participant_count}")
            
            # Check if count matches expected (50)
            if participant_count != 50:
                return "FAILED", f"Expected 50 participants, found {participant_count}"
            
            # Check data quality
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(DISTINCT role) as roles,
                    COUNT(DISTINCT company) as companies,
                    SUM(CASE WHEN registered = 1 THEN 1 ELSE 0 END) as registered
                FROM participants 
                WHERE event_id = ?;
            """, (event['id'],))
            
            stats = cursor.fetchone()
            
            print(f"📊 Data Quality:")
            print(f"   - Total participants: {stats['total']}")
            print(f"   - Unique roles: {stats['roles']}")
            print(f"   - Unique companies: {stats['companies']}")
            print(f"   - Registered: {stats['registered']}")
            
            # Basic quality checks
            if stats['roles'] < 2:
                return "FAILED", "Insufficient role diversity in participants"
                
            if stats['companies'] < 5:
                return "FAILED", "Insufficient company diversity in participants"
            
            return "PASSED", f"TechSummit 2026 data complete ({participant_count} participants)"
            
        except Exception as e:
            return "FAILED", f"Error checking demo data: {str(e)}"
    
    def check_approval_data_integrity(self) -> Tuple[str, str]:
        """Check approval system data integrity"""
        print("\n✅ Checking Approval Data Integrity...")
        
        cursor = self.connection.cursor()
        
        try:
            # Check approvals table
            cursor.execute("SELECT COUNT(*) as count FROM approvals;")
            approval_count = cursor.fetchone()['count']
            
            print(f"📝 Total approvals: {approval_count}")
            
            # Check approval status distribution
            cursor.execute("""
                SELECT status, COUNT(*) as count 
                FROM approvals 
                GROUP BY status;
            """)
            status_dist = cursor.fetchall()
            
            print("📊 Approval Status Distribution:")
            for row in status_dist:
                print(f"   - {row['status']}: {row['count']}")
            
            # Check for pending approvals (should have some for testing)
            pending_count = sum(row['count'] for row in status_dist if row['status'] == 'pending')
            
            if pending_count == 0:
                return "FAILED", "No pending approvals found - approval queue would be empty"
            
            return "PASSED", f"Approval data integrity verified ({approval_count} total, {pending_count} pending)"
            
        except Exception as e:
            return "FAILED", f"Error checking approval data: {str(e)}"
    
    def check_session_data_integrity(self) -> Tuple[str, str]:
        """Check session data for event scheduling"""
        print("\n📅 Checking Session Data Integrity...")
        
        cursor = self.connection.cursor()
        
        try:
            # Check sessions table
            cursor.execute("SELECT COUNT(*) as count FROM sessions;")
            session_count = cursor.fetchone()['count']
            
            print(f"📚 Total sessions: {session_count}")
            
            if session_count == 0:
                return "FAILED", "No sessions found - event schedule would be empty"
            
            # Check session-speaker relationships
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT speaker_id) as speakers,
                    COUNT(DISTINCT time_slot) as time_slots,
                    COUNT(*) as sessions
                FROM sessions;
            """)
            session_stats = cursor.fetchone()
            
            print(f"📊 Session Statistics:")
            print(f"   - Unique speakers: {session_stats['speakers']}")
            print(f"   - Time slots: {session_stats['time_slots']}")
            print(f"   - Total sessions: {session_stats['sessions']}")
            
            # Basic integrity checks
            if session_stats['speakers'] == 0:
                return "FAILED", "No speakers assigned to sessions"
                
            if session_stats['time_slots'] == 0:
                return "FAILED", "No time slots defined for sessions"
            
            return "PASSED", f"Session data integrity verified ({session_count} sessions)"
            
        except Exception as e:
            return "FAILED", f"Error checking session data: {str(e)}"
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()


def run_database_sync_tests():
    """Run all database synchronization tests"""
    print("\n" + "="*60)
    print("🗄️  SWARM INTEGRITY TEST SUITE - DATABASE SYNC VALIDATION")
    print("="*60)
    
    validator = DatabaseSyncValidator()
    test_results = []
    
    try:
        # Test 1: Database existence
        status, details = validator.check_database_exists()
        test_results.append(("Database Existence", status, details))
        
        if status != "PASSED":
            print("\n❌ Database not accessible - cannot proceed with further tests")
            return test_results
        
        # Test 2: Connect to database
        if not validator.connect():
            test_results.append(("Database Connection", "FAILED", "Connection failed"))
            return test_results
        
        test_results.append(("Database Connection", "PASSED", "Connection established"))
        
        # Test 3: Table structure
        status, details = validator.check_table_structure()
        test_results.append(("Table Structure", status, details))
        
        # Test 4: TechSummit demo data
        status, details = validator.check_techsummit_demo_data()
        test_results.append(("TechSummit Demo Data", status, details))
        
        # Test 5: Approval data integrity
        status, details = validator.check_approval_data_integrity()
        test_results.append(("Approval Data Integrity", status, details))
        
        # Test 6: Session data integrity
        status, details = validator.check_session_data_integrity()
        test_results.append(("Session Data Integrity", status, details))
        
    except Exception as e:
        test_results.append(("Database Test Suite", "FAILED", str(e)))
    finally:
        validator.close()
    
    return test_results


if __name__ == "__main__":
    results = run_database_sync_tests()
    
    print("\n" + "="*60)
    print("📊 DATABASE SYNC TEST RESULTS SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, status, details in results:
        if status == "PASSED":
            print(f"✅ {test_name}: PASSED")
            print(f"   📝 {details}")
            passed += 1
        else:
            print(f"❌ {test_name}: {details}")
            failed += 1
    
    print(f"\n📈 RESULTS: {passed} PASSED, {failed} FAILED")
    
    if failed == 0:
        print("🎉 ALL DATABASE SYNC TESTS PASSED!")
    else:
        print("⚠️  SOME DATABASE TESTS FAILED - Review above details")
        
    print("="*60)
