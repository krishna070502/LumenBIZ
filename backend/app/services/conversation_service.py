"""
Conversation Service - Persistent Chat Management.

Handles:
- Creating and retrieving conversations
- Storing orchestration responses
- Context summarization for long chats
- Session-aware conversation access
"""

from typing import Optional, List
from datetime import datetime
from uuid import UUID
import uuid

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation, Message, MessageRole
from app.models.user import User
from app.schemas.orchestration import OrchestratedResponse, Intent, RoadmapStep


class ConversationService:
    """Service for managing persistent conversations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_conversation(
        self,
        user_id: UUID,
        title: Optional[str] = None,
        business_profile_id: Optional[UUID] = None,
    ) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation(
            id=uuid.uuid4(),
            user_id=user_id,
            title=title or "New Consultation",
            business_profile_id=business_profile_id,
        )
        self.db.add(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation

    async def get_conversation(
        self,
        conversation_id: UUID,
        user_id: Optional[UUID] = None,
    ) -> Optional[Conversation]:
        """Get a conversation by ID, optionally filtered by user."""
        query = select(Conversation).where(Conversation.id == conversation_id)
        if user_id:
            query = query.where(Conversation.user_id == user_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def list_conversations(
        self,
        user_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> List[Conversation]:
        """List conversations for a user, most recent first."""
        query = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def add_message(
        self,
        conversation_id: UUID,
        role: MessageRole,
        content: str,
        agent_id: Optional[str] = None,
        agent_response: Optional[dict] = None,
        orchestration_data: Optional[dict] = None,
    ) -> Message:
        """Add a message to a conversation."""
        message = Message(
            id=uuid.uuid4(),
            conversation_id=conversation_id,
            role=role,
            content=content,
            agent_id=agent_id,
            agent_response=agent_response,
            orchestration_data=orchestration_data,
        )
        self.db.add(message)
        
        # Update conversation timestamp
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(updated_at=datetime.utcnow())
        )
        
        await self.db.commit()
        await self.db.refresh(message)
        return message

    async def save_orchestration_response(
        self,
        conversation_id: UUID,
        response: OrchestratedResponse,
        intent: Optional[dict] = None,
    ) -> None:
        """
        Save an orchestration response to the conversation.
        
        Stores:
        - The full response in orchestration_responses array
        - Last intent for context
        - Last roadmap for quick access
        """
        # Get current responses
        conversation = await self.get_conversation(conversation_id)
        if not conversation:
            return
        
        current_responses = conversation.orchestration_responses or []
        
        # Add new response (serialized)
        response_data = {
            "session_id": response.session_id,
            "summary": response.summary,
            "overall_confidence": response.overall_confidence,
            "total_tokens_used": response.total_tokens_used,
            "total_cost_estimate": response.total_cost_estimate,
            "timestamp": datetime.utcnow().isoformat(),
            "roadmap_count": len(response.roadmap),
            "agents_responded": len([r for r in response.agent_responses if r.status.value == "success"]),
        }
        current_responses.append(response_data)
        
        # Serialize roadmap
        roadmap_data = [
            {
                "order": step.order,
                "category": step.category,
                "title": step.title,
                "description": step.description,
                "priority": step.priority.value,
                "estimated_time": step.estimated_time,
                "agent_source": step.agent_source.value if step.agent_source else None,
            }
            for step in response.roadmap
        ]
        
        # Update conversation
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(
                orchestration_responses=current_responses,
                last_intent=intent,
                last_roadmap=roadmap_data,
                summary=response.summary[:500] if response.summary else None,
                updated_at=datetime.utcnow(),
            )
        )
        await self.db.commit()

    async def update_context_summary(
        self,
        conversation_id: UUID,
        summary: str,
    ) -> None:
        """Update the context summary for a long conversation."""
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(context_summary=summary, updated_at=datetime.utcnow())
        )
        await self.db.commit()

    async def get_context_for_continuation(
        self,
        conversation_id: UUID,
    ) -> dict:
        """
        Get context needed to continue a conversation.
        
        Returns:
        - Last intent
        - Last roadmap
        - Context summary (for long chats)
        - Recent messages summary
        """
        conversation = await self.get_conversation(conversation_id)
        if not conversation:
            return {}
        
        # Get recent messages for context
        recent_messages = []
        for msg in (conversation.messages or [])[-10:]:  # Last 10 messages
            recent_messages.append({
                "role": msg.role.value,
                "content": msg.content[:500],  # Truncate for context
            })
        
        return {
            "conversation_id": str(conversation.id),
            "title": conversation.title,
            "last_intent": conversation.last_intent,
            "last_roadmap": conversation.last_roadmap,
            "context_summary": conversation.context_summary,
            "recent_messages": recent_messages,
            "total_exchanges": len(conversation.orchestration_responses or []),
        }

    async def update_title(
        self,
        conversation_id: UUID,
        title: str,
    ) -> None:
        """Update conversation title."""
        await self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(title=title[:255], updated_at=datetime.utcnow())
        )
        await self.db.commit()

    async def delete_conversation(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> bool:
        """Delete a conversation (must belong to user)."""
        result = await self.db.execute(
            delete(Conversation)
            .where(Conversation.id == conversation_id)
            .where(Conversation.user_id == user_id)
        )
        await self.db.commit()
        return result.rowcount > 0
