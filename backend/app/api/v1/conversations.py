"""
Conversations API - Persistent Chat History Management.

Endpoints:
- GET /conversations - List user's conversations
- POST /conversations - Create new conversation
- GET /conversations/{id} - Get conversation with messages
- POST /conversations/{id}/continue - Continue a conversation
- DELETE /conversations/{id} - Delete a conversation
"""

from typing import List, Optional
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.conversation_service import ConversationService
from app.models.conversation import MessageRole


router = APIRouter(prefix="/conversations", tags=["conversations"])


# =====================================================
# Request/Response Schemas
# =====================================================

class ConversationCreate(BaseModel):
    """Create a new conversation."""
    title: Optional[str] = None
    business_profile_id: Optional[UUID] = None


class ConversationSummary(BaseModel):
    """Summary of a conversation for listing."""
    id: UUID
    title: Optional[str]
    summary: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    last_intent_goal: Optional[str] = None
    
    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    """A message in a conversation."""
    id: UUID
    role: str
    content: str
    agent_id: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationDetail(BaseModel):
    """Full conversation with messages and context."""
    id: UUID
    title: Optional[str]
    summary: Optional[str]
    last_intent: Optional[dict] = None
    last_roadmap: Optional[list] = None
    context_summary: Optional[str] = None
    messages: List[MessageResponse] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ContinueRequest(BaseModel):
    """Request to continue a conversation."""
    query: str = Field(..., min_length=5)
    

class ContinueResponse(BaseModel):
    """Response with context for continuing."""
    conversation_id: str
    title: Optional[str]
    last_intent: Optional[dict]
    last_roadmap: Optional[list]
    context_summary: Optional[str]
    recent_messages: List[dict]
    total_exchanges: int


# =====================================================
# Endpoints
# =====================================================

@router.get("", response_model=List[ConversationSummary])
async def list_conversations(
    user_id: str,  # TODO: Get from auth token
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """
    List all conversations for the authenticated user.
    
    Returns conversations ordered by most recently updated.
    """
    service = ConversationService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    conversations = await service.list_conversations(
        user_id=user_uuid,
        limit=min(limit, 100),  # Cap at 100
        offset=offset,
    )
    
    return [
        ConversationSummary(
            id=conv.id,
            title=conv.title,
            summary=conv.summary,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=len(conv.messages) if conv.messages else 0,
            last_intent_goal=conv.last_intent.get("goal") if conv.last_intent else None,
        )
        for conv in conversations
    ]


@router.post("", response_model=ConversationSummary, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    request: ConversationCreate,
    user_id: str,  # TODO: Get from auth token
    db: AsyncSession = Depends(get_db),
):
    """Create a new conversation."""
    service = ConversationService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    conversation = await service.create_conversation(
        user_id=user_uuid,
        title=request.title,
        business_profile_id=request.business_profile_id,
    )
    
    return ConversationSummary(
        id=conversation.id,
        title=conversation.title,
        summary=conversation.summary,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0,
    )


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: UUID,
    user_id: str,  # TODO: Get from auth token
    db: AsyncSession = Depends(get_db),
):
    """
    Get a conversation with all messages and context.
    
    Includes:
    - All messages
    - Last intent and roadmap
    - Context summary (for resumption)
    """
    service = ConversationService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    conversation = await service.get_conversation(
        conversation_id=conversation_id,
        user_id=user_uuid,
    )
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        summary=conversation.summary,
        last_intent=conversation.last_intent,
        last_roadmap=conversation.last_roadmap,
        context_summary=conversation.context_summary,
        messages=[
            MessageResponse(
                id=msg.id,
                role=msg.role.value,
                content=msg.content,
                agent_id=msg.agent_id,
                created_at=msg.created_at,
            )
            for msg in (conversation.messages or [])
        ],
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


@router.get("/{conversation_id}/context", response_model=ContinueResponse)
async def get_conversation_context(
    conversation_id: UUID,
    user_id: str,  # TODO: Get from auth token
    db: AsyncSession = Depends(get_db),
):
    """
    Get context needed to continue a conversation.
    
    Use this before making a new query to include relevant context
    from previous exchanges.
    """
    service = ConversationService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    # Verify ownership
    conversation = await service.get_conversation(
        conversation_id=conversation_id,
        user_id=user_uuid,
    )
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    context = await service.get_context_for_continuation(conversation_id)
    
    return ContinueResponse(**context)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: UUID,
    user_id: str,  # TODO: Get from auth token
    db: AsyncSession = Depends(get_db),
):
    """Delete a conversation and all its messages."""
    service = ConversationService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    deleted = await service.delete_conversation(
        conversation_id=conversation_id,
        user_id=user_uuid,
    )
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")


@router.patch("/{conversation_id}/title")
async def update_conversation_title(
    conversation_id: UUID,
    title: str,
    user_id: str,  # TODO: Get from auth token
    db: AsyncSession = Depends(get_db),
):
    """Update the title of a conversation."""
    service = ConversationService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    # Verify ownership
    conversation = await service.get_conversation(
        conversation_id=conversation_id,
        user_id=user_uuid,
    )
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    await service.update_title(conversation_id, title)
    
    return {"status": "updated", "title": title}
