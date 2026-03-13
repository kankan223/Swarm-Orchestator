"""Social Media Agent 2.0 - Multi-Platform Campaign Generation"""
import json
from typing import Dict, List, Any
from uuid import UUID
from datetime import datetime, timedelta

from app.agents.base import agent_node, AgentIdentity, register_agent, LLMClient, emit_log


# Register the upgraded social media agent
social_identity_v2 = AgentIdentity(
    name="Content Strategist & Social Media Agent v2.0",
    agent_id="social_agent",
    purpose="Generate comprehensive multi-platform social media campaigns with platform-specific optimization",
    tools=["llm", "content_calendar", "platform_analytics", "trend_analysis"],
    memory_access=["events", "sessions", "speakers", "resolved_schedule", "participants"],
    trigger_conditions=["schedule_generated", "event_created", "speaker_confirmed"],
    outputs=["multi_platform_campaign", "content_calendar", "posting_schedule", "engagement_predictions"],
    requires_approval=True
)
register_agent(social_identity_v2)


@agent_node(social_identity_v2)
async def social_agent_v2(state: Dict[str, Any]) -> Dict[str, Any]:
    """Generate multi-platform social media campaign."""
    event_id = state.get("event_id")
    event = state.get("event")
    sessions = state.get("sessions", [])
    participants = state.get("participants", [])
    schedule = state.get("schedule", [])
    
    if not event:
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="skip",
            message="No event found for social media campaign generation",
            level="warning"
        )
        return state
    
    await emit_log(
        event_id=event_id,
        agent_name="social_agent",
        action="campaign_analysis",
        message="Analyzing event for multi-platform campaign strategy",
        level="info"
    )
    
    # Step 1: Extract event highlights and key selling points
    event_analysis = await analyze_event_for_social(event, sessions, participants, event_id)
    
    # Step 2: Generate platform-specific content strategy
    content_strategy = await develop_content_strategy(event_analysis, event_id)
    
    # Step 3: Create multi-platform campaign
    campaign = await generate_multi_platform_campaign(
        event_analysis, content_strategy, event_id
    )
    
    # Step 4: Build content calendar with optimal posting times
    content_calendar = await create_content_calendar(campaign, event, event_id)
    
    # Step 5: Generate engagement predictions
    engagement_metrics = await predict_engagement_metrics(campaign, event_id)
    
    await emit_log(
        event_id=event_id,
        agent_name="social_agent",
        action="campaign_generated",
        message=f"Generated multi-platform campaign with {len(campaign['platforms'])} platforms and {len(content_calendar['posts'])} total posts",
        level="success",
        meta_data={
            "platforms": list(campaign["platforms"].keys()),
            "total_posts": len(content_calendar["posts"]),
            "campaign_duration_days": content_calendar["campaign_duration_days"],
            "predicted_engagement": engagement_metrics["overall_prediction"]
        }
    )
    
    # Update state with comprehensive campaign data
    state["social_campaign"] = campaign
    state["content_calendar"] = content_calendar
    state["engagement_metrics"] = engagement_metrics
    state["social_media_queue"] = content_calendar["posts"]
    
    return state


async def analyze_event_for_social(event: Dict, sessions: List[Dict], participants: List[Dict], event_id: UUID) -> Dict:
    """Analyze event to extract key social media highlights."""
    llm = LLMClient()
    
    analysis_prompt = f"""You are a social media strategist analyzing a tech event for content opportunities.

EVENT DETAILS:
{json.dumps(event, indent=2)}

SESSIONS:
{json.dumps(sessions[:10], indent=2)}  # Show sample sessions

PARTICIPANTS (sample):
{json.dumps(participants[:15], indent=2)}  # Show sample participants

Analyze this event and identify:
1. Key highlights and unique selling points
2. Notable speakers and their expertise
3. Trending topics and technologies covered
4. Target audience demographics
5. Content angles that would generate engagement
6. Visual opportunities (sessions, networking, venue)

Return ONLY this JSON structure:
{{
  "event_highlights": ["highlight1", "highlight2", ...],
  "notable_speakers": [
    {{"name": "speaker_name", "expertise": "area", "title": "session_title"}}
  ],
  "trending_topics": ["topic1", "topic2", ...],
  "target_audience": {{
    "primary": "description",
    "secondary": "description",
    "demographics": ["trait1", "trait2", ...]
  }},
  "content_angles": [
    {{"angle": "description", "platforms": ["platform1", "platform2"], "engagement_potential": "high|medium|low"}}
  ],
  "visual_opportunities": ["opportunity1", "opportunity2", ...],
  "unique_selling_points": ["usp1", "usp2", ...]
}}"""
    
    try:
        response = await llm.call_llm(analysis_prompt, max_tokens=2000)
        analysis = json.loads(response)
        
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="analysis_complete",
            message=f"Event analysis complete: {len(analysis['event_highlights'])} highlights, {len(analysis['notable_speakers'])} notable speakers",
            level="info"
        )
        
        return analysis
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="analysis_failed",
            message=f"Event analysis failed: {str(e)}",
            level="error"
        )
        
        # Return basic analysis
        return {
            "event_highlights": ["Tech Summit 2026", "Innovation and Networking"],
            "notable_speakers": [{"name": "Industry Experts", "expertise": "Technology", "title": "Keynote Sessions"}],
            "trending_topics": ["AI", "Cloud Computing", "Innovation"],
            "target_audience": {"primary": "Tech Professionals", "secondary": "Students", "demographics": ["Tech-savvy", "Career-focused"]},
            "content_angles": [{"angle": "Innovation", "platforms": ["LinkedIn", "Twitter"], "engagement_potential": "high"}],
            "visual_opportunities": ["Networking", "Speaker Sessions"],
            "unique_selling_points": ["Expert Speakers", "Cutting-edge Topics"]
        }


async def develop_content_strategy(analysis: Dict, event_id: UUID) -> Dict:
    """Develop platform-specific content strategy."""
    llm = LLMClient()
    
    strategy_prompt = f"""You are a social media content strategist developing a multi-platform campaign.

EVENT ANALYSIS:
{json.dumps(analysis, indent=2)}

Develop a comprehensive content strategy for these platforms:
- LinkedIn (Professional, B2B focus)
- Twitter/X (Technical, real-time updates)
- Instagram (Visual, behind-the-scenes)

For each platform, define:
1. Content themes and focus areas
2. Posting frequency and optimal times
3. Content formats (text, images, videos, stories)
4. Tone and voice guidelines
5. Hashtag strategy
6. Engagement tactics

Return ONLY this JSON structure:
{{
  "platform_strategy": {{
    "linkedin": {{
      "focus": "professional networking",
      "content_themes": ["theme1", "theme2"],
      "posting_frequency": "posts_per_week",
      "optimal_times": ["time1", "time2"],
      "content_formats": ["format1", "format2"],
      "tone": "professional|insightful|authoritative",
      "hashtags": ["#hashtag1", "#hashtag2"],
      "engagement_tactics": ["tactic1", "tactic2"]
    }},
    "twitter": {{
      "focus": "real-time updates",
      "content_themes": ["theme1", "theme2"],
      "posting_frequency": "posts_per_day",
      "optimal_times": ["time1", "time2"],
      "content_formats": ["format1", "format2"],
      "tone": "technical|conversational|timely",
      "hashtags": ["#hashtag1", "#hashtag2"],
      "engagement_tactics": ["tactic1", "tactic2"]
    }},
    "instagram": {{
      "focus": "visual storytelling",
      "content_themes": ["theme1", "theme2"],
      "posting_frequency": "posts_per_week",
      "optimal_times": ["time1", "time2"],
      "content_formats": ["format1", "format2"],
      "tone": "inspirational|behind_scenes|visual",
      "hashtags": ["#hashtag1", "#hashtag2"],
      "engagement_tactics": ["tactic1", "tactic2"]
    }}
  }},
  "campaign_goals": ["goal1", "goal2"],
  "success_metrics": ["metric1", "metric2"]
}}"""
    
    try:
        response = await llm.call_llm(strategy_prompt, max_tokens=2000)
        strategy = json.loads(response)
        
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="strategy_developed",
            message=f"Content strategy developed for {len(strategy['platform_strategy'])} platforms",
            level="info"
        )
        
        return strategy
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="strategy_failed",
            message=f"Content strategy development failed: {str(e)}",
            level="error"
        )
        
        # Return basic strategy
        return {
            "platform_strategy": {
                "linkedin": {
                    "focus": "professional networking",
                    "content_themes": ["Innovation", "Leadership"],
                    "posting_frequency": "3-5 posts per week",
                    "optimal_times": ["9:00 AM", "12:00 PM", "5:00 PM"],
                    "content_formats": ["Text posts", "Articles", "Professional images"],
                    "tone": "professional",
                    "hashtags": ["#TechSummit2026", "#Innovation", "#Leadership"],
                    "engagement_tactics": ["Ask questions", "Share insights"]
                },
                "twitter": {
                    "focus": "real-time updates",
                    "content_themes": ["Tech trends", "Live updates"],
                    "posting_frequency": "2-4 posts per day",
                    "optimal_times": ["8:00 AM", "12:00 PM", "6:00 PM"],
                    "content_formats": ["Tweets", "Threads", "Images"],
                    "tone": "conversational",
                    "hashtags": ["#TechSummit2026", "#Tech", "#Innovation"],
                    "engagement_tactics": ["Polls", "Retweets"]
                },
                "instagram": {
                    "focus": "visual storytelling",
                    "content_themes": ["Behind the scenes", "Speaker highlights"],
                    "posting_frequency": "4-6 posts per week",
                    "optimal_times": ["10:00 AM", "2:00 PM", "7:00 PM"],
                    "content_formats": ["Images", "Stories", "Reels"],
                    "tone": "inspirational",
                    "hashtags": ["#TechSummit2026", "#TechLife", "#Innovation"],
                    "engagement_tactics": ["Stories", "IGTV"]
                }
            },
            "campaign_goals": ["Increase awareness", "Drive registrations"],
            "success_metrics": ["Engagement rate", "Reach", "Clicks"]
        }


async def generate_multi_platform_campaign(analysis: Dict, strategy: Dict, event_id: UUID) -> Dict:
    """Generate comprehensive multi-platform campaign content."""
    llm = LLMClient()
    
    campaign_prompt = f"""You are a creative social media content creator generating a multi-platform campaign.

EVENT ANALYSIS:
{json.dumps(analysis, indent=2)}

CONTENT STRATEGY:
{json.dumps(strategy, indent=2)}

Generate a complete social media campaign with 5 core posts, each adapted for LinkedIn, Twitter, and Instagram.

For each post, create:
1. A compelling content idea/theme
2. LinkedIn version (professional, 1300 characters max)
3. Twitter version (concise, 280 characters max)
4. Instagram version (visual-focused, 2200 characters max)
5. Recommended visual elements
6. Optimal posting time
7. Call-to-action

Return ONLY this JSON structure:
{{
  "campaign_name": "Creative campaign name",
  "campaign_duration_days": 14,
  "platforms": {{
    "linkedin": {{
      "posts": [
        {{
          "post_id": "post_1_linkedin",
          "content_type": "announcement|speaker_spotlight|schedule_reveal|reminder|countdown",
          "content": "LinkedIn post content",
          "hashtags": ["#hashtag1", "#hashtag2"],
          "character_count": 1250,
          "visual_elements": ["Professional headshot", "Event branding"],
          "optimal_posting_time": "2024-06-01T09:00:00Z",
          "call_to_action": "Register now",
          "engagement_prediction": "high|medium|low"
        }}
      ]
    }},
    "twitter": {{
      "posts": [
        {{
          "post_id": "post_1_twitter",
          "content_type": "announcement|speaker_spotlight|schedule_reveal|reminder|countdown",
          "content": "Twitter post content",
          "hashtags": ["#hashtag1", "#hashtag2"],
          "character_count": 275,
          "visual_elements": ["Event graphic", "Speaker photo"],
          "optimal_posting_time": "2024-06-01T08:00:00Z",
          "call_to_action": "Link in bio",
          "engagement_prediction": "high|medium|low"
        }}
      ]
    }},
    "instagram": {{
      "posts": [
        {{
          "post_id": "post_1_instagram",
          "content_type": "announcement|speaker_spotlight|schedule_reveal|reminder|countdown",
          "content": "Instagram caption content",
          "hashtags": ["#hashtag1", "#hashtag2"],
          "character_count": 2100,
          "visual_elements": ["High-quality photo", "Event branding", "Story sequence"],
          "optimal_posting_time": "2024-06-01T10:00:00Z",
          "call_to_action": "Swipe up to register",
          "engagement_prediction": "high|medium|low"
        }}
      ]
    }}
  }},
  "campaign_timeline": "Description of campaign flow",
  "budget_recommendations": "Budget allocation suggestions"
}}"""
    
    try:
        response = await llm.call_llm(campaign_prompt, max_tokens=4000)
        campaign = json.loads(response)
        
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="campaign_content_generated",
            message=f"Generated campaign content: {len(campaign['platforms']['linkedin']['posts'])} LinkedIn posts, {len(campaign['platforms']['twitter']['posts'])} Twitter posts, {len(campaign['platforms']['instagram']['posts'])} Instagram posts",
            level="info"
        )
        
        return campaign
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="social_agent",
            action="campaign_generation_failed",
            message=f"Campaign generation failed: {str(e)}",
            level="error"
        )
        
        # Return basic campaign
        return {
            "campaign_name": "TechSummit 2026 Launch Campaign",
            "campaign_duration_days": 14,
            "platforms": {
                "linkedin": {"posts": []},
                "twitter": {"posts": []},
                "instagram": {"posts": []}
            },
            "campaign_timeline": "2-week pre-event campaign",
            "budget_recommendations": "Focus on LinkedIn ads and Twitter promotion"
        }


async def create_content_calendar(campaign: Dict, event: Dict, event_id: UUID) -> Dict:
    """Create a detailed content calendar with posting schedule."""
    
    # Flatten all posts from all platforms
    all_posts = []
    
    for platform, platform_data in campaign["platforms"].items():
        for post in platform_data["posts"]:
            post["platform"] = platform
            post["status"] = "pending_approval"
            post["created_at"] = datetime.utcnow().isoformat()
            all_posts.append(post)
    
    # Sort posts by optimal posting time
    all_posts.sort(key=lambda x: x.get("optimal_posting_time", ""))
    
    # Calculate campaign duration
    if all_posts:
        first_post = datetime.fromisoformat(all_posts[0]["optimal_posting_time"].replace('Z', '+00:00'))
        last_post = datetime.fromisoformat(all_posts[-1]["optimal_posting_time"].replace('Z', '+00:00'))
        campaign_duration = (last_post - first_post).days + 1
    else:
        campaign_duration = campaign.get("campaign_duration_days", 14)
    
    content_calendar = {
        "campaign_name": campaign["campaign_name"],
        "campaign_duration_days": campaign_duration,
        "total_posts": len(all_posts),
        "platform_breakdown": {
            platform: len(platform_data["posts"])
            for platform, platform_data in campaign["platforms"].items()
        },
        "posts": all_posts,
        "posting_schedule": generate_posting_schedule(all_posts),
        "content_mix": {
            "content_types": analyze_content_mix(all_posts),
            "posting_frequency": calculate_posting_frequency(all_posts, campaign_duration)
        }
    }
    
    await emit_log(
        event_id=event_id,
        agent_name="social_agent",
        action="calendar_created",
        message=f"Content calendar created: {len(all_posts)} posts over {campaign_duration} days",
        level="info"
    )
    
    return content_calendar


def generate_posting_schedule(posts: List[Dict]) -> List[Dict]:
    """Generate a day-by-day posting schedule."""
    schedule = []
    
    # Group posts by date
    posts_by_date = {}
    for post in posts:
        post_time = datetime.fromisoformat(post["optimal_posting_time"].replace('Z', '+00:00'))
        date_key = post_time.strftime("%Y-%m-%d")
        
        if date_key not in posts_by_date:
            posts_by_date[date_key] = []
        posts_by_date[date_key].append(post)
    
    # Create schedule entries
    for date, day_posts in sorted(posts_by_date.items()):
        schedule.append({
            "date": date,
            "day_of_week": datetime.strptime(date, "%Y-%m-%d").strftime("%A"),
            "total_posts": len(day_posts),
            "posts": day_posts,
            "platforms": list(set(post["platform"] for post in day_posts))
        })
    
    return schedule


def analyze_content_mix(posts: List[Dict]) -> Dict:
    """Analyze the mix of content types."""
    content_types = {}
    
    for post in posts:
        content_type = post.get("content_type", "general")
        if content_type not in content_types:
            content_types[content_type] = 0
        content_types[content_type] += 1
    
    return content_types


def calculate_posting_frequency(posts: List[Dict], duration_days: int) -> Dict:
    """Calculate posting frequency by platform."""
    frequency = {}
    
    platform_posts = {}
    for post in posts:
        platform = post["platform"]
        if platform not in platform_posts:
            platform_posts[platform] = 0
        platform_posts[platform] += 1
    
    for platform, count in platform_posts.items():
        frequency[platform] = f"{count/duration_days:.1f} posts per day"
    
    return frequency


async def predict_engagement_metrics(campaign: Dict, event_id: UUID) -> Dict:
    """Predict engagement metrics for the campaign."""
    
    all_posts = []
    for platform_data in campaign["platforms"].values():
        all_posts.extend(platform_data["posts"])
    
    # Calculate predictions based on engagement predictions
    high_engagement = len([p for p in all_posts if p.get("engagement_prediction") == "high"])
    medium_engagement = len([p for p in all_posts if p.get("engagement_prediction") == "medium"])
    low_engagement = len([p for p in all_posts if p.get("engagement_prediction") == "low"])
    
    total_posts = len(all_posts)
    
    # Platform-specific predictions
    platform_predictions = {}
    for platform, platform_data in campaign["platforms"].items():
        platform_posts = platform_data["posts"]
        platform_high = len([p for p in platform_posts if p.get("engagement_prediction") == "high"])
        platform_predictions[platform] = {
            "total_posts": len(platform_posts),
            "high_engagement_posts": platform_high,
            "predicted_engagement_rate": f"{(platform_high / len(platform_posts) * 100):.1f}%" if platform_posts else "0%"
        }
    
    metrics = {
        "overall_prediction": "high" if high_engagement > total_posts * 0.6 else "medium" if high_engagement > total_posts * 0.3 else "low",
        "total_posts": total_posts,
        "engagement_breakdown": {
            "high_engagement_posts": high_engagement,
            "medium_engagement_posts": medium_engagement,
            "low_engagement_posts": low_engagement
        },
        "platform_predictions": platform_predictions,
        "success_probability": f"{(high_engagement / total_posts * 100):.1f}%" if total_posts > 0 else "0%",
        "recommendations": generate_engagement_recommendations(high_engagement, total_posts)
    }
    
    await emit_log(
        event_id=event_id,
        agent_name="social_agent",
        action="engagement_predicted",
        message=f"Engagement prediction: {metrics['overall_prediction']} overall, {metrics['success_probability']} success probability",
        level="info"
    )
    
    return metrics


def generate_engagement_recommendations(high_engagement_posts: int, total_posts: int) -> List[str]:
    """Generate recommendations based on engagement predictions."""
    recommendations = []
    
    success_rate = (high_engagement_posts / total_posts) * 100 if total_posts > 0 else 0
    
    if success_rate > 70:
        recommendations.append("Excellent content strategy! Focus on maintaining quality and consistency.")
    elif success_rate > 50:
        recommendations.append("Good content mix. Consider optimizing lower-performing content types.")
    else:
        recommendations.append("Review content strategy. Focus on more engaging content types like speaker spotlights and behind-the-scenes content.")
    
    recommendations.extend([
        "Monitor engagement metrics closely during campaign",
        "Be prepared to adjust posting times based on performance",
        "Engage with comments and responses promptly to boost visibility"
    ])
    
    return recommendations
