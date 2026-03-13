"""Email agent implementation."""
import json
from typing import Dict, List, Any
from uuid import UUID

from app.agents.base import agent_node, AgentIdentity, register_agent, LLMClient
from app.agents.prompts.email import EMAIL_AGENT_SYSTEM_PROMPT, EMAIL_CONFIRMATION_PROMPT


# Register the email agent
email_identity = AgentIdentity(
    name="Communications & Targeted Mailing Agent",
    agent_id="email_agent",
    purpose="Generate personalized emails for event participants",
    tools=["llm", "email_service", "database"],
    memory_access=["participants", "events", "sessions", "venues"],
    trigger_conditions=["schedule_generated", "participant_registered", "approval_granted"],
    outputs=["email_queue", "email_logs"],
    requires_approval=True
)
register_agent(email_identity)


@agent_node(email_identity)
async def email_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Generate personalized emails for participants."""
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
    
    # Generate emails for each participant
    email_queue = []
    
    for participant in participants:
        email_content = await generate_personalized_email(
            participant, event, schedule, venues, event_id
        )
        
        if email_content:
            email_queue.append({
                "recipient_email": participant["email"],
                "recipient_name": participant["name"],
                "recipient_role": participant["role"],
                "subject": email_content["subject"],
                "body": email_content["body"],
                "status": "pending_approval"
            })
    
    await emit_log(
        event_id=event_id,
        agent_name="email_agent",
        action="emails_generated",
        message=f"Generated {len(email_queue)} personalized emails",
        level="info",
        meta_data={"email_count": len(email_queue)}
    )
    
    # Update state with email queue
    state["email_queue"] = email_queue
    
    return state


async def generate_personalized_email(
    participant: Dict,
    event: Dict,
    schedule: List[Dict],
    venues: List[Dict],
    event_id: UUID
) -> Dict[str, str]:
    """Generate personalized email for a participant."""
    llm = LLMClient()
    
    # Get relevant sessions for this participant
    participant_sessions = get_relevant_sessions(participant, schedule)
    
    # Build prompt with participant context
    prompt = f"""{EMAIL_AGENT_SYSTEM_PROMPT}

## Participant:
{json.dumps(participant, indent=2)}

## Event:
{json.dumps(event, indent=2)}

## Relevant Sessions:
{json.dumps(participant_sessions, indent=2)}

## Venues:
{json.dumps(venues, indent=2)}"""
    
    try:
        response = await llm.call_llm(prompt, max_tokens=1500)
        email_content = json.loads(response)
        
        await emit_log(
            event_id=event_id,
            agent_name="email_agent",
            action="email_created",
            message=f"Generated email for {participant['name']}",
            level="debug",
            meta_data={"recipient": participant["email"]}
        )
        
        return email_content
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="email_agent",
            action="email_failed",
            message=f"Failed to generate email for {participant['name']}: {str(e)}",
            level="error"
        )
        return None


def get_relevant_sessions(participant: Dict, schedule: List[Dict]) -> List[Dict]:
    """Get sessions relevant to a participant."""
    role = participant.get("role", "attendee")
    participant_sessions = []
    
    if role == "speaker":
        # Get sessions where this person is speaking
        for session in schedule:
            if session.get("speaker") == participant.get("name"):
                participant_sessions.append(session)
    
    elif role == "volunteer":
        # Get all sessions (volunteers need to know the full schedule)
        participant_sessions = schedule[:5]  # Limit to first 5 sessions
    
    elif role == "attendee":
        # Get a sample of sessions based on preferences
        participant_sessions = schedule[:3]  # First 3 sessions as highlights
    
    return participant_sessions


async def send_emails(email_queue: List[Dict], event_id: UUID) -> List[Dict]:
    """Send emails and track status."""
    from app.services.email_service import send_email
    
    sent_emails = []
    
    for email in email_queue:
        try:
            # Send email
            result = await send_email(
                to=email["recipient_email"],
                subject=email["subject"],
                body=email["body"]
            )
            
            # Update status
            email["status"] = "sent" if result["success"] else "failed"
            email["sent_at"] = result.get("timestamp")
            email["message_id"] = result.get("message_id")
            
            sent_emails.append(email)
            
            await emit_log(
                event_id=event_id,
                agent_name="email_agent",
                action="email_sent",
                message=f"Sent email to {email['recipient_name']}",
                level="info",
                meta_data={
                    "recipient": email["recipient_email"],
                    "status": email["status"]
                }
            )
            
        except Exception as e:
            email["status"] = "failed"
            email["error"] = str(e)
            sent_emails.append(email)
            
            await emit_log(
                event_id=event_id,
                agent_name="email_agent",
                action="email_send_failed",
                message=f"Failed to send email to {email['recipient_name']}: {str(e)}",
                level="error"
            )
    
    return sent_emails
