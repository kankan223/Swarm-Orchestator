"""Email Agent 2.0 - Smart Segmentation & Personalization"""
import json
from typing import Dict, List, Any, Tuple
from uuid import UUID
from datetime import datetime

from app.agents.base import agent_node, AgentIdentity, register_agent, LLMClient, emit_log


# Register the upgraded email agent
email_identity_v2 = AgentIdentity(
    name="Communications & Targeted Mailing Agent v2.0",
    agent_id="email_agent",
    purpose="Generate hyper-personalized emails with smart segmentation for different participant roles",
    tools=["llm", "email_service", "database", "segmentation_engine"],
    memory_access=["participants", "events", "sessions", "venues", "resolved_schedule"],
    trigger_conditions=["schedule_generated", "participant_registered", "approval_granted", "conflict_resolved"],
    outputs=["segmented_email_queue", "email_campaigns", "personalization_metrics"],
    requires_approval=True
)
register_agent(email_identity_v2)


@agent_node(email_identity_v2)
async def email_agent_v2(state: Dict[str, Any]) -> Dict[str, Any]:
    """Generate personalized emails with smart segmentation."""
    event_id = state.get("event_id")
    participants = state.get("participants", [])
    event = state.get("event")
    schedule = state.get("schedule", [])
    venues = state.get("venues", [])
    
    if not participants:
        await emit_log(
            event_id=event_id,
            agent_name="email_agent",
            action="skip",
            message="No participants found for email generation",
            level="warning"
        )
        return state
    
    await emit_log(
        event_id=event_id,
        agent_name="email_agent",
        action="segmentation_start",
        message=f"Starting smart segmentation for {len(participants)} participants",
        level="info"
    )
    
    # Step 1: Smart Segmentation
    segments = await smart_segmentation(participants, schedule, event_id)
    
    await emit_log(
        event_id=event_id,
        agent_name="email_agent",
        action="segmentation_complete",
        message=f"Created {len(segments)} participant segments",
        level="info",
        meta_data={"segments": [s["name"] for s in segments]}
    )
    
    # Step 2: Generate segmented email campaigns
    email_campaigns = []
    total_emails = 0
    
    for segment in segments:
        await emit_log(
            event_id=event_id,
            agent_name="email_agent",
            action="campaign_generation",
            message=f"Generating campaign for {segment['name']} segment ({len(segment['participants'])} recipients)",
            level="info"
        )
        
        campaign = await generate_segmented_campaign(
            segment, event, schedule, venues, event_id
        )
        
        if campaign:
            email_campaigns.append(campaign)
            total_emails += len(campaign["emails"])
    
    # Step 3: Create unified email queue
    email_queue = []
    for campaign in email_campaigns:
        email_queue.extend(campaign["emails"])
    
    # Step 4: Generate personalization metrics
    metrics = await calculate_personalization_metrics(email_campaigns, participants)
    
    await emit_log(
        event_id=event_id,
        agent_name="email_agent",
        action="emails_generated",
        message=f"Generated {total_emails} hyper-personalized emails across {len(email_campaigns)} campaigns",
        level="success",
        meta_data={
            "total_emails": total_emails,
            "campaigns": len(email_campaigns),
            "segments": [s["name"] for s in segments],
            "personalization_score": metrics["overall_score"]
        }
    )
    
    # Update state with enhanced email data
    state["email_queue"] = email_queue
    state["email_campaigns"] = email_campaigns
    state["email_segments"] = segments
    state["personalization_metrics"] = metrics
    
    return state


async def smart_segmentation(participants: List[Dict], schedule: List[Dict], event_id: UUID) -> List[Dict]:
    """Advanced participant segmentation based on multiple factors."""
    llm = LLMClient()
    
    # Analyze participants and schedule for segmentation
    segmentation_prompt = f"""You are an expert email marketing strategist for tech events. 

PARTICIPANTS:
{json.dumps(participants[:20], indent=2)}  # Show sample for context

EVENT SCHEDULE:
{json.dumps(schedule, indent=2)}

Your task: Create smart email segments based on:
1. Role (speaker, attendee, volunteer, VIP, student, press)
2. Session relevance/engagement level
3. Communication preferences inferred from role
4. Priority level (VIPs get highest priority)

Return ONLY a JSON object with this structure:
{{
  "segments": [
    {{
      "name": "segment_name",
      "description": "Why this segment exists",
      "priority": "high|medium|low",
      "personalization_approach": "logistics|excitement|networking|technical",
      "tone": "professional|casual|enthusiastic|formal",
      "participants": ["participant_email1", "participant_email2", ...]
    }}
  ]
}}

Create 4-6 meaningful segments that would enable highly targeted communication."""
    
    try:
        response = await llm.call_llm(segmentation_prompt, max_tokens=2000)
        segmentation_result = json.loads(response)
        
        # Convert participant emails to full participant objects
        segments = []
        email_to_participant = {p["email"]: p for p in participants}
        
        for segment_data in segmentation_result.get("segments", []):
            segment_participants = []
            for email in segment_data.get("participants", []):
                if email in email_to_participant:
                    segment_participants.append(email_to_participant[email])
            
            segments.append({
                "name": segment_data["name"],
                "description": segment_data["description"],
                "priority": segment_data["priority"],
                "personalization_approach": segment_data["personalization_approach"],
                "tone": segment_data["tone"],
                "participants": segment_participants,
                "count": len(segment_participants)
            })
        
        return segments
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="email_agent",
            action="segmentation_failed",
            message=f"Smart segmentation failed: {str(e)}",
            level="error"
        )
        
        # Fallback to basic role-based segmentation
        return await fallback_segmentation(participants)


async def fallback_segmentation(participants: List[Dict]) -> List[Dict]:
    """Fallback segmentation by role if AI segmentation fails."""
    role_groups = {}
    for participant in participants:
        role = participant.get("role", "attendee")
        if role not in role_groups:
            role_groups[role] = []
        role_groups[role].append(participant)
    
    segments = []
    for role, group in role_groups.items():
        segments.append({
            "name": f"{role.title()}s",
            "description": f"Basic role-based segmentation for {role}s",
            "priority": "medium",
            "personalization_approach": "excitement" if role == "attendee" else "logistics",
            "tone": "professional" if role in ["speaker", "vip"] else "casual",
            "participants": group,
            "count": len(group)
        })
    
    return segments


async def generate_segmented_campaign(
    segment: Dict,
    event: Dict,
    schedule: List[Dict],
    venues: List[Dict],
    event_id: UUID
) -> Dict:
    """Generate a personalized email campaign for a specific segment."""
    llm = LLMClient()
    
    # Get relevant sessions for this segment
    relevant_sessions = get_relevant_sessions_for_segment(segment, schedule)
    
    # Build segment-specific prompt
    campaign_prompt = f"""You are an expert email copywriter for tech events.

SEGMENT: {segment['name']}
Description: {segment['description']}
Count: {segment['count']} recipients
Personalization Approach: {segment['personalization_approach']}
Tone: {segment['tone']}

EVENT DETAILS:
{json.dumps(event, indent=2)}

RELEVANT SESSIONS:
{json.dumps(relevant_sessions, indent=2)}

VENUES:
{json.dumps(venues, indent=2)}

Generate 2-3 email templates for this segment. Each template should:
1. Have a compelling subject line
2. Use the {segment['tone']} tone
3. Focus on {segment['personalization_approach']}
4. Include personalization placeholders like {{name}}, {{session_title}}, {{room}}, {{time}}
5. Be 150-300 words long

Return ONLY this JSON structure:
{{
  "campaign_name": "Creative campaign name",
  "segment": "{segment['name']}",
  "templates": [
    {{
      "template_name": "template_name",
      "subject": "Compelling subject line",
      "body": "Email body with {{personalization}} placeholders",
      "personalization_variables": ["name", "session_title", "room", "time"]
    }}
  ]
}}"""
    
    try:
        response = await llm.call_llm(campaign_prompt, max_tokens=2500)
        campaign_data = json.loads(response)
        
        # Generate personalized emails for each participant
        emails = []
        for template in campaign_data.get("templates", []):
            for participant in segment["participants"]:
                personalized_email = await personalize_email_template(
                    template, participant, relevant_sessions, event_id
                )
                if personalized_email:
                    emails.append(personalized_email)
        
        return {
            "campaign_name": campaign_data["campaign_name"],
            "segment": segment["name"],
            "templates": campaign_data["templates"],
            "emails": emails,
            "sent_count": len(emails)
        }
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="email_agent",
            action="campaign_generation_failed",
            message=f"Campaign generation failed for {segment['name']}: {str(e)}",
            level="error"
        )
        return None


async def personalize_email_template(
    template: Dict,
    participant: Dict,
    relevant_sessions: List[Dict],
    event_id: UUID
) -> Dict:
    """Personalize email template for a specific participant."""
    
    # Get most relevant session for this participant
    best_session = get_best_session_for_participant(participant, relevant_sessions)
    
    # Personalization variables
    personalization_vars = {
        "name": participant.get("name", "Valued Attendee"),
        "email": participant.get("email", ""),
        "role": participant.get("role", "attendee").title(),
        "session_title": best_session.get("title", "Featured Session") if best_session else "Exciting Sessions",
        "session_time": format_session_time(best_session) if best_session else "Various Times",
        "session_room": best_session.get("assigned_room", "Main Venue") if best_session else "Multiple Venues",
        "speaker": best_session.get("speaker_id", "Industry Expert") if best_session else "Expert Speakers",
        "event_name": "TechSummit 2026",
        "event_date": "June 15, 2026",
        "venue": "Silicon Valley Convention Center"
    }
    
    # Replace placeholders in subject and body
    subject = template["subject"]
    body = template["body"]
    
    for var, value in personalization_vars.items():
        placeholder = "{{" + var + "}}"
        subject = subject.replace(placeholder, str(value))
        body = body.replace(placeholder, str(value))
    
    return {
        "id": str(uuid4()),
        "recipient_email": participant["email"],
        "recipient_name": participant["name"],
        "recipient_role": participant["role"],
        "segment": template.get("template_name", "General"),
        "subject": subject,
        "body": body,
        "personalization_score": calculate_personalization_score(template, personalization_vars),
        "status": "pending_approval",
        "created_at": datetime.utcnow().isoformat()
    }


def get_relevant_sessions_for_segment(segment: Dict, schedule: List[Dict]) -> List[Dict]:
    """Get sessions most relevant to a segment."""
    segment_name = segment["name"].lower()
    participants = segment["participants"]
    
    # Filter sessions based on segment characteristics
    relevant_sessions = []
    
    for session in schedule:
        # Check if any participants in this segment are speakers
        session_speaker = session.get("speaker_id", "").lower()
        if any(session_speaker in p["name"].lower() for p in participants):
            relevant_sessions.append(session)
            continue
        
        # Add sessions based on segment interests
        if "speaker" in segment_name:
            relevant_sessions.append(session)
        elif "vip" in segment_name:
            # VIPs get all sessions
            relevant_sessions.append(session)
        elif "student" in segment_name:
            # Students get technical sessions
            if "workshop" in session.get("session_type", "").lower() or "ai/ml" in session.get("track", "").lower():
                relevant_sessions.append(session)
        elif "attendee" in segment_name:
            # Attendees get popular sessions
            if session.get("expected_attendance", 0) > 80:
                relevant_sessions.append(session)
    
    return relevant_sessions[:5]  # Limit to top 5 relevant sessions


def get_best_session_for_participant(participant: Dict, sessions: List[Dict]) -> Dict:
    """Find the best session for a participant."""
    participant_name = participant.get("name", "").lower()
    participant_role = participant.get("role", "").lower()
    
    # Look for sessions where this person is speaking
    for session in sessions:
        if participant_name in session.get("speaker_id", "").lower():
            return session
    
    # For other roles, pick based on preferences
    if participant_role == "student":
        # Students get workshops
        for session in sessions:
            if "workshop" in session.get("session_type", "").lower():
                return session
    
    # Default: first session
    return sessions[0] if sessions else None


def format_session_time(session: Dict) -> str:
    """Format session time nicely."""
    if not session or not session.get("scheduled_start"):
        return "Various Times"
    
    start_time = session["scheduled_start"]
    if isinstance(start_time, str):
        try:
            dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            return dt.strftime("%I:%M %p")
        except:
            return start_time
    
    return str(start_time)


def calculate_personalization_score(template: Dict, vars_used: Dict) -> float:
    """Calculate how well personalized an email is."""
    template_vars = set(template.get("personalization_variables", []))
    used_vars = set(vars_used.keys())
    
    # Score based on percentage of template variables actually used
    if not template_vars:
        return 0.0
    
    used_count = len(template_vars.intersection(used_vars))
    score = (used_count / len(template_vars)) * 100
    
    return round(score, 1)


async def calculate_personalization_metrics(campaigns: List[Dict], participants: List[Dict]) -> Dict:
    """Calculate overall personalization metrics."""
    total_emails = sum(len(c.get("emails", [])) for c in campaigns)
    total_score = sum(
        sum(email.get("personalization_score", 0) for email in c.get("emails", []))
        for c in campaigns
    )
    
    overall_score = (total_score / total_emails) if total_emails > 0 else 0
    
    segment_metrics = []
    for campaign in campaigns:
        segment_emails = campaign.get("emails", [])
        segment_score = sum(e.get("personalization_score", 0) for e in segment_emails) / len(segment_emails) if segment_emails else 0
        
        segment_metrics.append({
            "segment": campaign["segment"],
            "email_count": len(segment_emails),
            "avg_personalization_score": round(segment_score, 1)
        })
    
    return {
        "overall_score": round(overall_score, 1),
        "total_emails": total_emails,
        "total_participants": len(participants),
        "coverage_percentage": round((total_emails / len(participants)) * 100, 1) if participants else 0,
        "segment_metrics": segment_metrics
    }
