"""
Pydantic models and schemas for the Medical Centre AI Agent.

These schemas define the data structures for the rule-based chat flow
and n8n webhook communication.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ============================================================================
# Patient Data
# ============================================================================

class PatientData(BaseModel):
    """Patient information collected during the conversation."""
    
    name: Optional[str] = None
    date_of_birth: Optional[str] = None
    email: Optional[str] = None
    symptoms: Optional[str] = None


# ============================================================================
# Chat Message
# ============================================================================

class ChatMessage(BaseModel):
    """A single message in the chat transcript."""
    
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")


# ============================================================================
# n8n Integration
# ============================================================================

class ConversationSubmission(BaseModel):
    """
    Complete conversation data sent to n8n webhook.
    Sent only when the conversation is complete.
    """
    
    session_id: str
    patient_data: PatientData
    transcript: List[ChatMessage]
    supported_departments: List[str]


class BookingResult(BaseModel):
    """
    Response from n8n after processing the conversation.
    Contains booking confirmation details.
    """
    
    success: bool = Field(default=False)
    department: Optional[str] = None
    appointment_time: Optional[datetime] = None
    message: str = Field(
        default="We're processing your request. You'll receive a confirmation email shortly."
    )


# ============================================================================
# WebSocket Messages
# ============================================================================

class WebSocketMessage(BaseModel):
    """Message format for WebSocket communication."""
    
    type: str = Field(..., description="'message', 'status', 'booking', 'error'")
    content: str = Field(..., description="Message content")
    stage: Optional[str] = None
    booking: Optional[dict] = None


# ============================================================================
# Department Models
# ============================================================================

class Department(BaseModel):
    """Information about a medical department."""
    
    id: str
    name: str
    description: str
    icon: str


class DepartmentList(BaseModel):
    """List of departments response."""
    
    departments: List[Department]
