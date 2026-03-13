"""
Simplified Analytics Agent for LangGraph Integration
"""

import json
from typing import Dict, List, Any
from datetime import datetime
import uuid

async def analytics_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analytics Agent - Generates insights and metrics from swarm execution
    Compatible with LangGraph workflow
    """
    print("📊 Analytics Agent: Starting analytics generation...")
    
    try:
        # Extract data from state
        participants = state.get("participants", [])
        sessions = state.get("schedule", [])
        email_queue = state.get("email_queue", [])
        social_posts = state.get("social_posts", [])
        risk_flags = state.get("risk_flags", [])
        agent_logs = state.get("agent_logs", [])
        
        # Generate analytics
        analytics = {
            "participant_demographics": analyze_participants(participants),
            "session_metrics": analyze_sessions(sessions),
            "communication_metrics": analyze_communications(email_queue, social_posts),
            "risk_summary": analyze_risks(risk_flags),
            "performance_metrics": analyze_performance(agent_logs),
            "engagement_predictions": predict_engagement(participants, sessions),
            "generated_at": datetime.now().isoformat()
        }
        
        print("✅ Analytics Agent: Generated comprehensive analytics")
        
        return {
            "analytics": analytics
        }
        
    except Exception as e:
        print(f"❌ Analytics Agent Error: {str(e)}")
        return {
            "analytics": {
                "error": str(e),
                "generated_at": datetime.now().isoformat()
            }
        }

def analyze_participants(participants: List[Dict]) -> Dict[str, Any]:
    """Analyze participant demographics and distribution"""
    if not participants:
        return {"total": 0, "roles": {}, "confirmation_rate": 0}
    
    # Role distribution
    role_counts = {}
    for participant in participants:
        role = participant.get("role", "unknown")
        role_counts[role] = role_counts.get(role, 0) + 1
    
    # Confirmation rate
    confirmed = sum(1 for p in participants if p.get("confirmed", False))
    confirmation_rate = (confirmed / len(participants)) * 100 if participants else 0
    
    return {
        "total": len(participants),
        "roles": role_counts,
        "confirmation_rate": round(confirmation_rate, 1),
        "confirmed_count": confirmed,
        "pending_count": len(participants) - confirmed
    }

def analyze_sessions(sessions: List[Dict]) -> Dict[str, Any]:
    """Analyze session metrics and distribution"""
    if not sessions:
        return {"total": 0, "tracks": {}, "duration_stats": {}}
    
    # Track distribution
    track_counts = {}
    durations = []
    
    for session in sessions:
        track = session.get("track", "general")
        track_counts[track] = track_counts.get(track, 0) + 1
        
        duration = session.get("duration_minutes", 0)
        if duration > 0:
            durations.append(duration)
    
    # Duration statistics
    duration_stats = {}
    if durations:
        duration_stats = {
            "average": round(sum(durations) / len(durations), 1),
            "min": min(durations),
            "max": max(durations),
            "total": sum(durations)
        }
    
    # Expected attendance
    total_expected = sum(s.get("expected_attendance", 0) for s in sessions)
    
    return {
        "total": len(sessions),
        "tracks": track_counts,
        "duration_stats": duration_stats,
        "total_expected_attendance": total_expected,
        "average_session_size": round(total_expected / len(sessions), 1) if sessions else 0
    }

def analyze_communications(email_queue: List[Dict], social_posts: List[Dict]) -> Dict[str, Any]:
    """Analyze communication metrics"""
    return {
        "email_campaigns": {
            "total_queued": len(email_queue),
            "ready_to_send": len([e for e in email_queue if e.get("status") == "pending"]),
            "personalization_segments": len(set(e.get("recipient_role", "") for e in email_queue))
        },
        "social_media": {
            "total_posts": len(social_posts),
            "platforms": list(set(p.get("platform", "") for p in social_posts)),
            "post_types": list(set(p.get("post_type", "") for p in social_posts)),
            "ready_to_publish": len([p for p in social_posts if p.get("status") == "pending"])
        },
        "total_communications": len(email_queue) + len(social_posts)
    }

def analyze_risks(risk_flags: List[Dict]) -> Dict[str, Any]:
    """Analyze risk summary"""
    if not risk_flags:
        return {"total": 0, "by_severity": {}, "by_category": {}}
    
    # By severity
    severity_counts = {}
    for risk in risk_flags:
        severity = risk.get("severity", "UNKNOWN")
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # By category
    category_counts = {}
    for risk in risk_flags:
        category = risk.get("category", "UNKNOWN")
        category_counts[category] = category_counts.get(category, 0) + 1
    
    return {
        "total": len(risk_flags),
        "by_severity": severity_counts,
        "by_category": category_counts,
        "high_priority_count": severity_counts.get("HIGH", 0),
        "requires_immediate_attention": len([r for r in risk_flags if r.get("severity") == "HIGH"])
    }

def analyze_performance(agent_logs: List[Dict]) -> Dict[str, Any]:
    """Analyze agent performance metrics"""
    if not agent_logs:
        return {"total_actions": 0, "agent_performance": {}}
    
    # Agent performance
    agent_performance = {}
    total_duration = 0
    
    for log in agent_logs:
        agent_id = log.get("agent_id", "unknown")
        duration = log.get("duration_ms", 0)
        
        if agent_id not in agent_performance:
            agent_performance[agent_id] = {
                "actions": 0,
                "total_duration": 0,
                "errors": 0
            }
        
        agent_performance[agent_id]["actions"] += 1
        agent_performance[agent_id]["total_duration"] += duration
        
        if log.get("level") == "error":
            agent_performance[agent_id]["errors"] += 1
        
        total_duration += duration
    
    # Calculate averages
    for agent_id, perf in agent_performance.items():
        if perf["actions"] > 0:
            perf["average_duration"] = round(perf["total_duration"] / perf["actions"], 1)
        else:
            perf["average_duration"] = 0
    
    return {
        "total_actions": len(agent_logs),
        "total_duration": total_duration,
        "average_action_duration": round(total_duration / len(agent_logs), 1) if agent_logs else 0,
        "agent_performance": agent_performance,
        "error_rate": round(sum(perf["errors"] for perf in agent_performance.values()) / len(agent_logs) * 100, 1) if agent_logs else 0
    }

def predict_engagement(participants: List[Dict], sessions: List[Dict]) -> Dict[str, Any]:
    """Predict engagement metrics"""
    if not participants or not sessions:
        return {"overall_score": 0, "factors": {}}
    
    # Simple engagement scoring based on multiple factors
    factors = {}
    
    # Factor 1: Participant diversity (more roles = higher engagement)
    role_diversity = len(set(p.get("role", "") for p in participants))
    factors["role_diversity"] = min(role_diversity * 10, 30)  # Max 30 points
    
    # Factor 2: Session variety (more tracks = higher engagement)
    track_variety = len(set(s.get("track", "") for s in sessions))
    factors["track_variety"] = min(track_variety * 15, 25)  # Max 25 points
    
    # Factor 3: Confirmation rate (higher confirmation = higher engagement)
    confirmed_rate = sum(1 for p in participants if p.get("confirmed", False)) / len(participants)
    factors["confirmation_rate"] = confirmed_rate * 20  # Max 20 points
    
    # Factor 4: Communication readiness
    factors["communication_readiness"] = 15 if len(sessions) > 0 else 0  # Fixed 15 points
    
    # Factor 5: Risk management (fewer high risks = higher engagement)
    # This would be calculated from risk_flags in a real implementation
    factors["risk_management"] = 10  # Fixed 10 points for demo
    
    # Calculate overall score
    overall_score = sum(factors.values())
    
    return {
        "overall_score": round(overall_score, 1),
        "max_score": 100,
        "engagement_level": "High" if overall_score >= 80 else "Medium" if overall_score >= 60 else "Low",
        "factors": factors,
        "recommendations": generate_engagement_recommendations(overall_score, factors)
    }

def generate_engagement_recommendations(score: float, factors: Dict[str, float]) -> List[str]:
    """Generate recommendations to improve engagement"""
    recommendations = []
    
    if score < 60:
        recommendations.append("Consider increasing marketing efforts to boost attendance")
        recommendations.append("Add more diverse session tracks to appeal to broader audience")
    
    if factors.get("confirmation_rate", 0) < 15:
        recommendations.append("Send reminder emails to unconfirmed participants")
    
    if factors.get("role_diversity", 0) < 20:
        recommendations.append("Reach out to more speaker and industry professionals")
    
    if factors.get("track_variety", 0) < 15:
        recommendations.append("Add workshops or networking sessions to increase variety")
    
    return recommendations

# Export the agent function
analytics_agent = analytics_agent
