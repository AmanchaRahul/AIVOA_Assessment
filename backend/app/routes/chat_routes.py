"""
Chat Routes
=============
API endpoints for the AIVOA Copilot chat functionality.

Endpoints:
- POST /api/chat          → Process a text message through the AI agent
- POST /api/chat/upload   → Upload a PDF/document for AI extraction

These routes connect the frontend chat panel to the LangGraph AI agent.
The agent processes the input and returns both a chat response and structured
complaint data that populates the form.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import json

from app.database import get_db
from app.models import Complaint
from app.schemas import ChatMessage, ChatResponse
from app.agent import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat_with_agent(chat_message: ChatMessage, db: Session = Depends(get_db)):
    """
    Process a chat message through the AIVOA Copilot AI agent.
    
    Flow:
    1. Receive user message and optional complaint_id
    2. If complaint_id exists, load current complaint data (for edit context)
    3. Run the LangGraph agent with the message
    4. If agent returns complaint data:
       - No existing complaint → Create new complaint in DB
       - Existing complaint → Update it with new/changed fields
    5. Return the AI's response + complaint data to frontend
    
    The frontend uses the complaint_data in the response to populate the form.
    """
    # Load existing complaint data if we're editing
    existing_complaint_data = None
    complaint_record = None

    if chat_message.complaint_id:
        complaint_record = db.query(Complaint).filter(
            Complaint.id == chat_message.complaint_id
        ).first()
        if complaint_record:
            # Convert SQLAlchemy model to dict for the agent
            existing_complaint_data = {
                "complaint_source": complaint_record.complaint_source or "",
                "customer_name": complaint_record.customer_name or "",
                "product_name": complaint_record.product_name or "",
                "product_strength": complaint_record.product_strength or "",
                "batch_lot_number": complaint_record.batch_lot_number or "",
                "affected_quantity": complaint_record.affected_quantity or "",
                "manufacturing_date": complaint_record.manufacturing_date or "",
                "expiry_date": complaint_record.expiry_date or "",
                "originating_site_block": complaint_record.originating_site_block or "",
                "impacted_npm": complaint_record.impacted_npm or "",
                "complaint_category": complaint_record.complaint_category or "",
                "complaint_description": complaint_record.complaint_description or "",
                "structured_defect_summary": complaint_record.structured_defect_summary or "",
                "severity": complaint_record.severity or "",
                "suggested_next_action": complaint_record.suggested_next_action or "",
                "initial_risk_assessment": complaint_record.initial_risk_assessment or "",
            }

    # Run the AI agent
    try:
        agent_result = run_agent(
            user_message=chat_message.message,
            existing_complaint_data=existing_complaint_data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Agent error: {str(e)}")

    complaint_data = agent_result.get("complaint_data", {})
    tool_used = agent_result.get("tool_used", "")

    # Persist to database if we have complaint data
    if complaint_data:
        if complaint_record and tool_used == "edit_complaint":
            # UPDATE existing complaint - only change the fields that came back
            for field, value in complaint_data.items():
                if value and hasattr(complaint_record, field):
                    setattr(complaint_record, field, value)
            complaint_record.status = "Ready to Commit"
            db.commit()
            db.refresh(complaint_record)
            # Return full complaint data (merged)
            complaint_data = {
                "id": complaint_record.id,
                "complaint_source": complaint_record.complaint_source,
                "customer_name": complaint_record.customer_name,
                "product_name": complaint_record.product_name,
                "product_strength": complaint_record.product_strength,
                "batch_lot_number": complaint_record.batch_lot_number,
                "affected_quantity": complaint_record.affected_quantity,
                "manufacturing_date": complaint_record.manufacturing_date,
                "expiry_date": complaint_record.expiry_date,
                "originating_site_block": complaint_record.originating_site_block,
                "impacted_npm": complaint_record.impacted_npm,
                "complaint_category": complaint_record.complaint_category,
                "complaint_description": complaint_record.complaint_description,
                "structured_defect_summary": complaint_record.structured_defect_summary,
                "severity": complaint_record.severity,
                "suggested_next_action": complaint_record.suggested_next_action,
                "initial_risk_assessment": complaint_record.initial_risk_assessment,
                "status": complaint_record.status,
            }
        else:
            # CREATE new complaint
            new_complaint = Complaint(**{
                k: v for k, v in complaint_data.items()
                if hasattr(Complaint, k) and v
            })
            new_complaint.status = "Ready to Commit"
            db.add(new_complaint)
            db.commit()
            db.refresh(new_complaint)
            complaint_data["id"] = new_complaint.id
            complaint_data["status"] = "Ready to Commit"

    return ChatResponse(
        response=agent_result.get("response", "I've processed your request."),
        complaint_data=complaint_data if complaint_data else None,
        tool_used=tool_used
    )


@router.post("/chat/upload", response_model=ChatResponse)
async def upload_document(
    file: UploadFile = File(...),
    complaint_id: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload a PDF/document for AI extraction.
    
    Flow:
    1. Receive uploaded file (PDF, TXT, or other text format)
    2. Extract text content from the file
       - PDF: Use PyPDF2 to extract text from all pages
       - TXT/other: Read as UTF-8 text
    3. Pass extracted text to the AI agent with is_document=True
    4. Agent uses extract_document tool to parse complaint fields
    5. Create/update complaint in database
    6. Return AI response + extracted complaint data
    """
    # Read and extract text from the uploaded file
    content = await file.read()

    if file.filename.lower().endswith('.pdf'):
        # Extract text from PDF using PyPDF2
        import io
        from PyPDF2 import PdfReader

        try:
            pdf_reader = PdfReader(io.BytesIO(content))
            text_content = ""
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to read PDF: {str(e)}")
    else:
        # Assume text-based file
        try:
            text_content = content.decode('utf-8')
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail="File must be a PDF or text file")

    if not text_content.strip():
        raise HTTPException(status_code=400, detail="No text content could be extracted from the file")

    # Load existing complaint if editing
    existing_complaint_data = None
    complaint_record = None
    if complaint_id:
        complaint_record = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if complaint_record:
            existing_complaint_data = {
                "complaint_source": complaint_record.complaint_source or "",
                "customer_name": complaint_record.customer_name or "",
                "product_name": complaint_record.product_name or "",
                "product_strength": complaint_record.product_strength or "",
                "batch_lot_number": complaint_record.batch_lot_number or "",
                "affected_quantity": complaint_record.affected_quantity or "",
                "manufacturing_date": complaint_record.manufacturing_date or "",
                "expiry_date": complaint_record.expiry_date or "",
                "originating_site_block": complaint_record.originating_site_block or "",
                "impacted_npm": complaint_record.impacted_npm or "",
                "complaint_category": complaint_record.complaint_category or "",
                "complaint_description": complaint_record.complaint_description or "",
                "structured_defect_summary": complaint_record.structured_defect_summary or "",
                "severity": complaint_record.severity or "",
                "suggested_next_action": complaint_record.suggested_next_action or "",
                "initial_risk_assessment": complaint_record.initial_risk_assessment or "",
            }

    # Run AI agent with document content
    try:
        agent_result = run_agent(
            user_message=text_content,
            existing_complaint_data=existing_complaint_data,
            is_document=True
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Agent error: {str(e)}")

    complaint_data = agent_result.get("complaint_data", {})
    tool_used = agent_result.get("tool_used", "extract_document")

    # Persist to database
    if complaint_data:
        new_complaint = Complaint(**{
            k: v for k, v in complaint_data.items()
            if hasattr(Complaint, k) and v
        })
        new_complaint.status = "Ready to Commit"
        db.add(new_complaint)
        db.commit()
        db.refresh(new_complaint)
        complaint_data["id"] = new_complaint.id
        complaint_data["status"] = "Ready to Commit"

    return ChatResponse(
        response=agent_result.get("response", "Document processed successfully."),
        complaint_data=complaint_data if complaint_data else None,
        tool_used=tool_used
    )
