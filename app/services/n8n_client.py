"""
n8n Webhook Client Service.

Sends the complete conversation to n8n for LLM analysis and booking.
Only called once when the conversation is finished.
"""

import httpx
from typing import List

from app.config import get_settings
from app.models.schemas import ConversationSubmission, BookingResult, PatientData, ChatMessage


class N8NClient:
    """
    Async HTTP client for n8n webhook communication.
    
    Sends the complete conversation transcript and patient data
    to n8n for processing. n8n will:
    - Analyse the conversation with an LLM
    - Extract/verify patient details
    - Determine the appropriate department
    - Create the booking
    - Send confirmation email
    """
    
    def __init__(self):
        """Initialize the n8n client with settings."""
        self.settings = get_settings()
        self.webhook_url = self.settings.n8n_webhook_url
        self.timeout = 60.0  # Longer timeout for LLM processing
    
    async def submit_conversation(
        self,
        session_id: str,
        patient_data: PatientData,
        transcript: List[ChatMessage]
    ) -> BookingResult:
        """
        Submit the complete conversation to n8n for processing.
        
        Args:
            session_id: Unique session identifier
            patient_data: Collected patient information
            transcript: Full list of chat messages
            
        Returns:
            BookingResult: Booking confirmation from n8n
        """
        # Hardcoded list of supported departments
        supported_departments = [
            "General Practice",
            "Cardiology",
            "Dermatology",
            "Paediatrics",
            "Orthopaedics",
            "Mental Health"
        ]
        
        # Prepare the submission payload
        submission = ConversationSubmission(
            session_id=session_id,
            patient_data=patient_data,
            transcript=transcript,
            supported_departments=supported_departments
        )
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    self.webhook_url,
                    json=submission.model_dump(),
                    headers={"Content-Type": "application/json"}
                )
                response.raise_for_status()
                
                # HTTP 200 means workflow was successful
                # Try to parse additional details from response, but success is guaranteed by status code
                try:
                    result_data = response.json()
                    # If n8n returns booking details, use them
                    if isinstance(result_data, dict) and result_data:
                        return BookingResult(
                            success=True,
                            message=result_data.get("message", "Your appointment has been successfully booked! You will receive a confirmation email shortly."),
                            booking_id=result_data.get("booking_id"),
                            appointment_time=result_data.get("appointment_time"),
                            department=result_data.get("department"),
                            doctor_name=result_data.get("doctor_name")
                        )
                except Exception:
                    pass  # Response might be empty or not JSON - that's fine
                
                # Default success response for HTTP 200
                return BookingResult(
                    success=True,
                    message="Your appointment has been successfully booked! You will receive a confirmation email shortly."
                )
                
            except httpx.TimeoutException:
                return BookingResult(
                    success=False,
                    message="The booking system is taking longer than expected. You'll receive a confirmation email once your appointment is scheduled."
                )
            except httpx.HTTPStatusError:
                return BookingResult(
                    success=False,
                    message="We couldn't complete your booking right now. Please try again or call us directly."
                )
            except Exception:
                return BookingResult(
                    success=False,
                    message="An error occurred. Please try again or contact us for assistance."
                )


# Singleton instance
n8n_client = N8NClient()
