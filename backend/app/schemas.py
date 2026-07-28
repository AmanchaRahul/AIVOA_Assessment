"""
Pydantic Schemas
=================
These schemas define the shape of data flowing in and out of the API.

- ComplaintBase: Shared fields (used for both create and update)
- ComplaintCreate: Schema for creating a new complaint
- ComplaintUpdate: Schema for updating existing fields (all optional)
- ComplaintResponse: Schema for API responses (includes id, timestamps)
- ChatMessage: Schema for chat messages sent to the AI copilot
- ChatResponse: Schema for AI copilot responses

Pydantic validates data automatically - if a request doesn't match
the schema, FastAPI returns a 422 error with details about what's wrong.
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ComplaintBase(BaseModel):
    """Base schema with all complaint fields. Used as a parent class."""
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    affected_quantity: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    originating_site_block: Optional[str] = None
    impacted_npm: Optional[str] = None
    complaint_category: Optional[str] = None
    complaint_description: Optional[str] = None
    structured_defect_summary: Optional[str] = None
    severity: Optional[str] = None
    suggested_next_action: Optional[str] = None
    initial_risk_assessment: Optional[str] = None
    status: Optional[str] = "Pending Triage"


class ComplaintCreate(ComplaintBase):
    """Schema for creating a new complaint - inherits all fields from Base."""
    pass


class ComplaintUpdate(ComplaintBase):
    """Schema for updating a complaint - all fields optional."""
    pass


class ComplaintResponse(ComplaintBase):
    """
    Schema for returning complaint data to the frontend.
    Includes the database-generated id and timestamps.
    
    model_config with from_attributes=True tells Pydantic to read data
    from SQLAlchemy model attributes (not just dict keys).
    """
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ChatMessage(BaseModel):
    """
    Schema for messages sent from the frontend chat panel.
    - message: The user's text input
    - complaint_id: Optional - if set, AI knows which complaint to edit
    """
    message: str
    complaint_id: Optional[int] = None


class ChatResponse(BaseModel):
    """
    Schema for AI copilot responses sent back to the frontend.
    - response: The AI's text reply shown in chat
    - complaint_data: The extracted/updated complaint fields (populates the form)
    - tool_used: Which tool the AI invoked ("log_complaint", "edit_complaint", "extract_document")
    """
    response: str
    complaint_data: Optional[dict] = None
    tool_used: Optional[str] = None
