"""
Complaint Routes
=================
REST API endpoints for CRUD operations on complaints.

Endpoints:
- POST   /api/complaints       → Create a new complaint
- GET    /api/complaints       → List all complaints
- GET    /api/complaints/{id}  → Get a single complaint by ID
- PUT    /api/complaints/{id}  → Update a complaint
- DELETE /api/complaints/{id}  → Delete a complaint

These are standard CRUD routes. The AI copilot uses these internally
to persist complaint data after extraction.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Complaint
from app.schemas import ComplaintCreate, ComplaintUpdate, ComplaintResponse

# Create a router - groups related endpoints together
router = APIRouter()


@router.post("/complaints", response_model=ComplaintResponse)
def create_complaint(complaint: ComplaintCreate, db: Session = Depends(get_db)):
    """
    Create a new complaint record in the database.
    
    Flow:
    1. Receive complaint data as JSON body (validated by Pydantic)
    2. Convert Pydantic model to dict, create SQLAlchemy model instance
    3. Add to session, commit transaction, refresh to get generated fields (id, timestamps)
    4. Return the created complaint
    """
    db_complaint = Complaint(**complaint.model_dump())
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    return db_complaint


@router.get("/complaints", response_model=List[ComplaintResponse])
def get_complaints(db: Session = Depends(get_db)):
    """Get all complaints, ordered by most recent first."""
    return db.query(Complaint).order_by(Complaint.created_at.desc()).all()


@router.get("/complaints/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    """
    Get a single complaint by its ID.
    Returns 404 if not found.
    """
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint


@router.put("/complaints/{complaint_id}", response_model=ComplaintResponse)
def update_complaint(complaint_id: int, complaint_update: ComplaintUpdate, db: Session = Depends(get_db)):
    """
    Update an existing complaint with new data.
    
    Flow:
    1. Find the complaint by ID (404 if not found)
    2. Only update fields that were explicitly provided (exclude_unset=True)
    3. Use setattr to update each field on the SQLAlchemy model
    4. Commit and return the updated complaint
    
    exclude_unset=True is crucial - it means if the frontend only sends
    {batch_lot_number: "NEW123"}, only that field gets updated.
    All other fields are preserved.
    """
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Only update fields that were actually sent in the request
    update_data = complaint_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(complaint, field, value)

    db.commit()
    db.refresh(complaint)
    return complaint


@router.delete("/complaints/{complaint_id}")
def delete_complaint(complaint_id: int, db: Session = Depends(get_db)):
    """Delete a complaint by ID."""
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    db.delete(complaint)
    db.commit()
    return {"message": "Complaint deleted successfully"}
