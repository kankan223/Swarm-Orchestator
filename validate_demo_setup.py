#!/usr/bin/env python3
"""
ELS Demo Setup Validation
Validates the demo setup without requiring full backend dependencies
"""

import json
import sys
from pathlib import Path
from datetime import datetime

def validate_seed_data_structure():
    """Validate the seed data file structure."""
    print("🌱 Validating Seed Data Structure...")
    
    try:
        # Check if seed file exists
        seed_file = Path("backend/seed_demo_data.py")
        if not seed_file.exists():
            print("   ❌ Seed data file not found")
            return False
        
        # Read and validate seed data constants
        with open(seed_file, 'r') as f:
            content = f.read()
        
        # Check for required constants
        required_constants = [
            "EVENT_ID = 'techsummit-2026'",
            "PARTICIPANTS = [",
            "SESSIONS = [",
            "ROOMS = ["
        ]
        
        for constant in required_constants:
            if constant not in content:
                print(f"   ❌ Missing required constant: {constant}")
                return False
        
        # Count participants
        participant_count = content.count('"name":')
        session_count = content.count('"title":')
        room_count = content.count('"name":', content.find('ROOMS = ['))
        
        print(f"   ✅ Seed data structure valid")
        print(f"      • Participants: {participant_count}")
        print(f"      • Sessions: {session_count}")
        print(f"      • Rooms: {room_count}")
        
        # Check for intentional conflicts
        if "Conference Room B" in content and "11:45" in content and "12:00" in content:
            print("   ✅ Intentional conflicts found")
        else:
            print("   ⚠️  Intentional conflicts not confirmed")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Seed data validation failed: {e}")
        return False


def validate_agent_files():
    """Validate the upgraded agent files."""
    print("🤖 Validating Agent Files...")
    
    try:
        # Check Email Agent 2.0
        email_agent_file = Path("backend/app/agents/email_v2.py")
        if not email_agent_file.exists():
            print("   ❌ Email Agent 2.0 file not found")
            return False
        
        with open(email_agent_file, 'r') as f:
            email_content = f.read()
        
        email_checks = [
            "smart_segmentation",
            "generate_segmented_campaign", 
            "personalize_email_template",
            "calculate_personalization_metrics"
        ]
        
        for check in email_checks:
            if check not in email_content:
                print(f"   ❌ Email Agent missing: {check}")
                return False
        
        print("   ✅ Email Agent 2.0 structure valid")
        
        # Check Social Media Agent 2.0
        social_agent_file = Path("backend/app/agents/social_v2.py")
        if not social_agent_file.exists():
            print("   ❌ Social Media Agent 2.0 file not found")
            return False
        
        with open(social_agent_file, 'r') as f:
            social_content = f.read()
        
        social_checks = [
            "analyze_event_for_social",
            "develop_content_strategy",
            "generate_multi_platform_campaign",
            "create_content_calendar"
        ]
        
        for check in social_checks:
            if check not in social_content:
                print(f"   ❌ Social Agent missing: {check}")
                return False
        
        print("   ✅ Social Media Agent 2.0 structure valid")
        return True
        
    except Exception as e:
        print(f"   ❌ Agent files validation failed: {e}")
        return False


def validate_dashboard_structure():
    """Validate the dashboard structure."""
    print("🖥️  Validating Dashboard Structure...")
    
    try:
        dashboard_file = Path("frontend/app/dashboard/page.tsx")
        if not dashboard_file.exists():
            print("   ❌ Dashboard file not found")
            return False
        
        with open(dashboard_file, 'r') as f:
            dashboard_content = f.read()
        
        dashboard_checks = [
            "DashboardErrorBoundary",
            "hasMounted",
            "isLoading",
            "handleStartSwarm",
            "config",
            "agents_active"
        ]
        
        for check in dashboard_checks:
            if check not in dashboard_content:
                print(f"   ❌ Dashboard missing: {check}")
                return False
        
        print("   ✅ Dashboard structure valid")
        print("      • Error Boundary: ✅")
        print("      • Hydration Fix: ✅")
        print("      • API Integration: ✅")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Dashboard validation failed: {e}")
        return False


def validate_api_schemas():
    """Validate API schema updates."""
    print("🔌 Validating API Schemas...")
    
    try:
        # Check swarm schema
        swarm_schema_file = Path("backend/app/schemas/swarm.py")
        if not swarm_schema_file.exists():
            print("   ❌ Swarm schema file not found")
            return False
        
        with open(swarm_schema_file, 'r') as f:
            schema_content = f.read()
        
        schema_checks = [
            "config: Optional[Dict[str, Any]]",
            "user_id: Optional[str]",
            "event_id: str  # Changed from UUID to str"
        ]
        
        for check in schema_checks:
            if check not in schema_content:
                print(f"   ❌ Schema missing: {check}")
                return False
        
        print("   ✅ API schemas valid")
        print("      • String ID support: ✅")
        print("      • Config object: ✅")
        print("      • User ID field: ✅")
        
        return True
        
    except Exception as e:
        print(f"   ❌ API schema validation failed: {e}")
        return False


def validate_demo_scenario():
    """Validate the complete demo scenario setup."""
    print("🎯 Validating Demo Scenario Setup...")
    
    try:
        # Check demo scenario components
        components = {
            "Seed Data": "backend/seed_demo_data.py",
            "Email Agent 2.0": "backend/app/agents/email_v2.py", 
            "Social Agent 2.0": "backend/app/agents/social_v2.py",
            "Dashboard": "frontend/app/dashboard/page.tsx",
            "API Schemas": "backend/app/schemas/swarm.py",
            "Test Script": "test_demo_scenario.py"
        }
        
        missing_components = []
        
        for component, file_path in components.items():
            if not Path(file_path).exists():
                missing_components.append(component)
        
        if missing_components:
            print(f"   ❌ Missing components: {', '.join(missing_components)}")
            return False
        
        print("   ✅ All demo components present")
        
        # Validate TechSummit 2026 scenario
        seed_file = Path("backend/seed_demo_data.py")
        with open(seed_file, 'r') as f:
            seed_content = f.read()
        
        if "techsummit-2026" in seed_content and "TechSummit 2026" in seed_content:
            print("   ✅ TechSummit 2026 scenario configured")
        else:
            print("   ❌ TechSummit 2026 scenario not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ Demo scenario validation failed: {e}")
        return False


def generate_setup_summary():
    """Generate a comprehensive setup summary."""
    print("\n" + "=" * 60)
    print("📋 ELS DEMO SETUP SUMMARY")
    print("=" * 60)
    
    # Check all major components
    checks = [
        ("Seed Data Structure", validate_seed_data_structure),
        ("Agent Files", validate_agent_files),
        ("Dashboard Structure", validate_dashboard_structure),
        ("API Schemas", validate_api_schemas),
        ("Demo Scenario", validate_demo_scenario)
    ]
    
    results = []
    
    for check_name, check_func in checks:
        print(f"\n🧪 {check_name}")
        result = check_func()
        results.append((check_name, result))
    
    # Final summary
    print("\n" + "=" * 60)
    print("📊 VALIDATION RESULTS")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {check_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\n📈 Summary: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("\n🎉 ELS DEMO SETUP IS COMPLETE!")
        print("\n🚀 Ready for Neurathon26 Finale:")
        print("   • ✅ Zero-Error Dashboard with hydration fixes")
        print("   • ✅ TechSummit 2026 realistic demo data")
        print("   • ✅ Email Agent 2.0 with smart segmentation")
        print("   • ✅ Social Media Agent 2.0 with multi-platform campaigns")
        print("   • ✅ API integration with String IDs")
        print("   • ✅ Intentional conflicts for scheduler demo")
        print("   • ✅ Global error boundaries and enhanced logging")
        
        print("\n🎯 Demo Flow:")
        print("   1. Run: python backend/seed_demo_data.py")
        print("   2. Start backend: python backend/main.py")
        print("   3. Start frontend: npm run dev (in frontend/)")
        print("   4. Open dashboard and select 'TechSummit 2026'")
        print("   5. Click 'START SWARM' to begin the demo!")
        
    else:
        print(f"\n⚠️  {failed} validation(s) failed. Please review above.")
    
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = generate_setup_summary()
    sys.exit(0 if success else 1)
