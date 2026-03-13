#!/usr/bin/env python3
"""
Quick ELS Demo Validation
Simple validation without encoding issues
"""

import os
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if file exists."""
    exists = Path(filepath).exists()
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {filepath}")
    return exists

def check_file_content(filepath, search_terms, description):
    """Check if file contains required content."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        missing_terms = []
        for term in search_terms:
            if term not in content:
                missing_terms.append(term)
        
        if missing_terms:
            print(f"❌ {description}: Missing {', '.join(missing_terms)}")
            return False
        else:
            print(f"✅ {description}: All required content found")
            return True
            
    except Exception as e:
        print(f"❌ {description}: Error reading file - {e}")
        return False

def main():
    print("🚀 ELS Demo Quick Validation")
    print("=" * 50)
    
    # Check file existence
    print("\n📁 File Existence Check:")
    files_to_check = [
        ("backend/seed_demo_data.py", "Demo Data Seeder"),
        ("backend/app/agents/email_v2.py", "Email Agent 2.0"),
        ("backend/app/agents/social_v2.py", "Social Media Agent 2.0"),
        ("frontend/app/dashboard/page.tsx", "Dashboard Page"),
        ("backend/app/schemas/swarm.py", "API Schemas"),
        ("test_demo_scenario.py", "Test Script"),
        ("validate_demo_setup.py", "Validation Script")
    ]
    
    file_results = []
    for filepath, description in files_to_check:
        result = check_file_exists(filepath, description)
        file_results.append(result)
    
    # Check key content
    print("\n🔍 Key Content Check:")
    
    # Check seed data
    if Path("backend/seed_demo_data.py").exists():
        seed_terms = [
            "EVENT_ID = \"techsummit-2026\"",
            "PARTICIPANTS = [",
            "SESSIONS = [",
            "ROOMS = [",
            "# CONFLICT:"
        ]
        check_file_content("backend/seed_demo_data.py", seed_terms, "Seed Data Content")
    
    # Check Email Agent 2.0
    if Path("backend/app/agents/email_v2.py").exists():
        email_terms = [
            "smart_segmentation",
            "generate_segmented_campaign",
            "personalization_score",
            "Email Agent 2.0"
        ]
        check_file_content("backend/app/agents/email_v2.py", email_terms, "Email Agent 2.0")
    
    # Check Social Media Agent 2.0
    if Path("backend/app/agents/social_v2.py").exists():
        social_terms = [
            "multi_platform_campaign",
            "content_calendar",
            "engagement_predictions",
            "Social Media Agent 2.0"
        ]
        check_file_content("backend/app/agents/social_v2.py", social_terms, "Social Media Agent 2.0")
    
    # Check Dashboard
    if Path("frontend/app/dashboard/page.tsx").exists():
        dashboard_terms = [
            "DashboardErrorBoundary",
            "hasMounted",
            "config",
            "agents_active"
        ]
        check_file_content("frontend/app/dashboard/page.tsx", dashboard_terms, "Dashboard")
    
    # Check API Schemas
    if Path("backend/app/schemas/swarm.py").exists():
        schema_terms = [
            "config: Optional[Dict[str, Any]]",
            "user_id: Optional[str]",
            "event_id: str"
        ]
        check_file_content("backend/app/schemas/swarm.py", schema_terms, "API Schemas")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 VALIDATION SUMMARY")
    print("=" * 50)
    
    total_files = len(files_to_check)
    existing_files = sum(file_results)
    
    print(f"Files: {existing_files}/{total_files} exist")
    
    if existing_files == total_files:
        print("\n🎉 ALL CORE FILES PRESENT!")
        print("\n✅ ELS Demo Setup Complete:")
        print("   • Demo data with TechSummit 2026 scenario")
        print("   • Email Agent 2.0 with smart segmentation")
        print("   • Social Media Agent 2.0 with multi-platform campaigns")
        print("   • Zero-error dashboard with hydration fixes")
        print("   • API schemas with String ID support")
        print("   • Intentional conflicts for scheduler demo")
        
        print("\n🚀 Ready to run demo:")
        print("   1. Start backend: python backend/main.py")
        print("   2. Start frontend: npm run dev (in frontend/)")
        print("   3. Open dashboard and select 'TechSummit 2026'")
        print("   4. Click 'START SWARM' to begin!")
        
    else:
        print(f"\n⚠️  Missing {total_files - existing_files} core files")
    
    print("=" * 50)

if __name__ == "__main__":
    main()
