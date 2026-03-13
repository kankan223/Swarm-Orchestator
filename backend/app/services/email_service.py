"""Email service wrapper around Resend API."""
import os
from typing import Dict, Any
from datetime import datetime

import resend
from app.core.config import settings


class EmailService:
    """Email service with sandbox mode for demo."""
    
    def __init__(self):
        # Initialize Resend with API key
        if settings.RESEND_API_KEY:
            resend.api_key = settings.RESEND_API_KEY
        else:
            print("Warning: RESEND_API_KEY not configured")
    
    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        from_email: str = "noreply@techsummit2026.com"
    ) -> Dict[str, Any]:
        """Send email using Resend API."""
        
        # Check if in sandbox mode
        if settings.EMAIL_SANDBOX_MODE:
            # Log email instead of sending
            print(f"📧 [SANDBOX] Email to {to}")
            print(f"Subject: {subject}")
            print(f"Body: {body[:100]}...")
            
            return {
                "success": True,
                "message_id": f"sandbox_{datetime.now().isoformat()}",
                "timestamp": datetime.utcnow().isoformat(),
                "mode": "sandbox"
            }
        
        try:
            # Send real email
            params = {
                "from": f"TechSummit 2026 <{from_email}>",
                "to": [to],
                "subject": subject,
                "html": body.replace("\n", "<br>")
            }
            
            result = resend.Emails.send(params)
            
            return {
                "success": True,
                "message_id": result.get("id"),
                "timestamp": datetime.utcnow().isoformat(),
                "mode": "production"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
                "mode": "production"
            }
    
    async def send_batch(
        self,
        emails: list[Dict[str, str]],
        batch_size: int = 50
    ) -> list[Dict[str, Any]]:
        """Send emails in batches to respect rate limits."""
        results = []
        
        for i in range(0, len(emails), batch_size):
            batch = emails[i:i + batch_size]
            
            for email in batch:
                result = await self.send_email(
                    to=email["to"],
                    subject=email["subject"],
                    body=email["body"]
                )
                results.append(result)
            
            # Small delay between batches
            if i + batch_size < len(emails):
                import asyncio
                await asyncio.sleep(1)
        
        return results


# Global email service instance
email_service = EmailService()
