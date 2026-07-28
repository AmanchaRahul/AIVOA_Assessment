"""
Database Models
================
SQLAlchemy ORM models that map Python classes to PostgreSQL tables.

The Complaint model represents a customer complaint record in the QMS system.
Each field corresponds to a column in the 'complaints' table.

Key sections (matching the UI form):
1. Origin & Customer Details
2. Product & Batch Identification
3. Facility & Material Impact
4. Defect Analysis
5. AI Copilot Risk Assessment
"""

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Complaint(Base):
    """
    Complaint model - represents a single customer complaint in the QMS.
    
    The table stores all information extracted by the AI copilot,
    including the AI-generated risk assessment fields.
    """
    __tablename__ = "complaints"

    # Primary key - auto-incremented unique identifier
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # --- Section 1: ORIGIN & CUSTOMER DETAILS ---
    complaint_source = Column(String(100), nullable=True)   # e.g., "Pharmacy", "Email"
    customer_name = Column(String(255), nullable=True)       # e.g., "Apollo Pharmacy"

    # --- Section 2: PRODUCT & BATCH IDENTIFICATION ---
    product_name = Column(String(255), nullable=True)        # e.g., "Amoxicillin Capsules"
    product_strength = Column(String(100), nullable=True)    # e.g., "500 mg", "IP/BP"
    batch_lot_number = Column(String(100), nullable=True)    # e.g., "AMX240602"
    affected_quantity = Column(String(100), nullable=True)   # e.g., "12 capsules"
    manufacturing_date = Column(String(100), nullable=True)  # e.g., "March 2026"
    expiry_date = Column(String(100), nullable=True)         # e.g., "February 2028"

    # --- Section 3: FACILITY & MATERIAL IMPACT ---
    originating_site_block = Column(String(100), nullable=True)  # e.g., "Manufacturing"
    impacted_npm = Column(String(255), nullable=True)            # Non-Product Materials e.g., "Primary Packaging (Bottle)"

    # --- Section 4: DEFECT ANALYSIS ---
    complaint_category = Column(String(255), nullable=True)      # e.g., "Product Defect - Discoloration"
    complaint_description = Column(Text, nullable=True)          # Free text description
    structured_defect_summary = Column(Text, nullable=True)      # AI-synthesized formal QMS description

    # --- Section 5: AI COPILOT RISK ASSESSMENT ---
    severity = Column(String(50), nullable=True)                 # e.g., "Major", "Minor", "Critical"
    suggested_next_action = Column(Text, nullable=True)          # e.g., "Route to QA Investigation..."
    initial_risk_assessment = Column(Text, nullable=True)        # AI reasoning about the risk

    # --- Metadata ---
    status = Column(String(50), default="Pending Triage")        # "Pending Triage" or "Ready to Commit"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
