"""
WebSocket Chat Router - Rule-Based Conversation.

Handles the scripted chat flow for collecting patient information.
Sends complete conversation to n8n only when finished.

Chat Stages:
1. greeting - Welcome message, ask for name
2. name - Collect name, ask for DOB
3. dob - Collect DOB, ask for email
4. email - Collect email, ask for symptoms
5. symptoms - Collect symptoms, show summary for confirmation
6. confirm - User confirms, submit to n8n
7. complete - Show booking result
"""

import json
from typing import Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.schemas import WebSocketMessage, PatientData, ChatMessage
from app.services.n8n_client import n8n_client


router = APIRouter(tags=["chat"])


# ============================================================================
# Session Storage
# ============================================================================

# In-memory session storage (Supabase-ready structure)
sessions: Dict[str, dict] = {}


def get_session(session_id: str) -> dict:
    """Get or create a session."""
    if session_id not in sessions:
        sessions[session_id] = {
            "stage": "greeting",
            "patient_data": PatientData(),
            "transcript": [],
            "status": "active"
        }
    return sessions[session_id]


# ============================================================================
# Chat Responses
# ============================================================================

RESPONSES = {
    "greeting": "Hello! Welcome to Sunrise Medical Centre. I'm here to help you book an appointment.\n\nWhat is your full name?",
    
    "name": "Thanks, {name}! 👋\n\nWhat is your date of birth? (e.g., 15/03/1985)",
    
    "dob": "Got it.\n\nWhat is your email address so we can send you a confirmation?",
    
    "email": "Perfect!\n\nPlease describe your symptoms or reason for visiting. Take your time to provide details.",
    
    "symptoms": """Thank you for sharing that information.

Here's a summary of your details:
• **Name:** {name}
• **Date of Birth:** {dob}
• **Email:** {email}
• **Reason for Visit:** {symptoms}

Type **yes** to confirm and submit, or **no** to start over.""",

    "processing": "⏳ Submitting your appointment request...\n\nPlease wait while we process your booking.",
    
    "error": "I didn't quite understand that. Could you please try again?"
}


# ============================================================================
# Connection Manager
# ============================================================================

class ConnectionManager:
    """Manages WebSocket connections."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
    
    async def send(self, session_id: str, message: WebSocketMessage):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(
                message.model_dump(exclude_none=True)
            )


manager = ConnectionManager()


# ============================================================================
# Chat Logic
# ============================================================================

def process_message(session: dict, user_input: str) -> str:
    """
    Process user input and return the next response.
    Updates session state based on current stage.
    """
    stage = session["stage"]
    patient = session["patient_data"]
    text = user_input.strip()
    
    # Handle confirmation stage specially
    if stage == "confirm":
        if text.lower() in ["yes", "y", "confirm", "ok"]:
            session["stage"] = "processing"
            return RESPONSES["processing"]
        elif text.lower() in ["no", "n", "restart", "start over"]:
            # Reset session
            session["stage"] = "greeting"
            session["patient_data"] = PatientData()
            session["transcript"] = []
            return RESPONSES["greeting"]
        else:
            return "Please type **yes** to confirm or **no** to start over."
    
    # Process based on current stage
    if stage == "greeting":
        if len(text) >= 2:
            patient.name = text
            session["stage"] = "name"
            return RESPONSES["name"].format(name=patient.name)
        return "Please enter your full name."
    
    elif stage == "name":
        # Simple DOB validation (contains numbers and separators)
        if any(c.isdigit() for c in text) and len(text) >= 6:
            patient.date_of_birth = text
            session["stage"] = "dob"
            return RESPONSES["dob"]
        return "Please enter a valid date of birth (e.g., 15/03/1985)."
    
    elif stage == "dob":
        # Simple email validation (contains @)
        if "@" in text and "." in text:
            patient.email = text
            session["stage"] = "email"
            return RESPONSES["email"]
        return "Please enter a valid email address."
    
    elif stage == "email":
        if len(text) >= 5:
            patient.symptoms = text
            session["stage"] = "symptoms"
            return RESPONSES["symptoms"].format(
                name=patient.name,
                dob=patient.date_of_birth,
                email=patient.email,
                symptoms=patient.symptoms
            )
        return "Please describe your symptoms or reason for visiting."
    
    elif stage == "symptoms":
        # Move to confirmation (shouldn't normally reach here)
        session["stage"] = "confirm"
        return RESPONSES["symptoms"].format(
            name=patient.name,
            dob=patient.date_of_birth,
            email=patient.email,
            symptoms=patient.symptoms
        )
    
    return RESPONSES["error"]


def add_to_transcript(session: dict, role: str, content: str):
    """Add a message to the transcript."""
    session["transcript"].append(
        ChatMessage(role=role, content=content)
    )


# ============================================================================
# WebSocket Endpoint
# ============================================================================

@router.websocket("/ws/chat/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for rule-based chat.
    
    Collects patient information through a scripted flow,
    then submits the complete conversation to n8n.
    """
    await manager.connect(websocket, session_id)
    session = get_session(session_id)
    
    # Send welcome message
    welcome = RESPONSES["greeting"]
    add_to_transcript(session, "assistant", welcome)
    
    await manager.send(session_id, WebSocketMessage(
        type="message",
        content=welcome,
        stage="greeting"
    ))
    
    try:
        while True:
            # Receive user message
            data = await websocket.receive_text()
            
            try:
                msg_data = json.loads(data)
                user_input = msg_data.get("message", "")
            except json.JSONDecodeError:
                user_input = data
            
            if not user_input.strip():
                continue
            
            # Add user message to transcript
            add_to_transcript(session, "user", user_input)
            
            # Process the message
            response = process_message(session, user_input)
            add_to_transcript(session, "assistant", response)
            
            # Check if we need to submit to n8n
            if session["stage"] == "processing":
                # Send processing message first
                await manager.send(session_id, WebSocketMessage(
                    type="status",
                    content=response,
                    stage="processing"
                ))
                
                # Submit to n8n
                result = await n8n_client.submit_conversation(
                    session_id=session_id,
                    patient_data=session["patient_data"],
                    transcript=session["transcript"]
                )
                
                # Update session and send result
                session["stage"] = "complete"
                session["status"] = "complete"
                
                add_to_transcript(session, "assistant", result.message)
                
                await manager.send(session_id, WebSocketMessage(
                    type="booking",
                    content=result.message,
                    stage="complete",
                    booking={
                        "success": result.success,
                        "department": result.department,
                        "appointment_time": result.appointment_time.isoformat() if result.appointment_time else None
                    }
                ))
            else:
                # Send normal response
                # After symptoms, move to confirm stage
                if session["stage"] == "symptoms":
                    session["stage"] = "confirm"
                
                await manager.send(session_id, WebSocketMessage(
                    type="message",
                    content=response,
                    stage=session["stage"]
                ))
                
    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception:
        manager.disconnect(session_id)
