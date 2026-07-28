/**
 * ComplaintForm Component
 * ========================
 * The left panel showing "Log Customer Complaint" form.
 * 
 * Sections (matching the screenshots):
 * 1. Origin & Customer Details
 * 2. Product & Batch Identification
 * 3. Facility & Material Impact
 * 4. Defect Analysis
 * 5. AI Copilot Risk Assessment
 * + "Commit to QMS Ledger" button
 * 
 * How it works:
 * - All fields are READ from Redux state (useSelector)
 * - Fields are READ-ONLY (greyed out placeholders like "Awaiting AI extraction...")
 * - The AI copilot populates them via Redux dispatch(setComplaintData(...))
 * - Users don't type directly - they use the AI chat to fill/edit fields
 * - The "Commit to QMS Ledger" button saves the final state
 * 
 * Why read-only? The PRD specifies users must NOT fill the form manually.
 * They must use the AI assistant to fill it.
 */

import React from 'react';
import { useSelector } from 'react-redux';
import './ComplaintForm.css';

function ComplaintForm() {
  // Read complaint state from Redux store
  const complaint = useSelector((state) => state.complaint);

  /**
   * Handle "Commit to QMS Ledger" button click.
   * In a real app, this would finalize the complaint record.
   * Here, it's already saved to DB by the AI, so we just confirm.
   */
  const handleCommit = () => {
    if (complaint.status === 'Ready to Commit') {
      alert('Complaint committed to QMS Ledger successfully!');
    }
  };

  return (
    <div className="complaint-form">
      {/* Header with title and status badge */}
      <div className="form-header">
        <div>
          <h1 className="form-title">Log Customer Complaint</h1>
          <p className="form-subtitle">API & FDF Quality Assurance Module</p>
        </div>
        <span className={`status-badge ${complaint.status === 'Ready to Commit' ? 'status-ready' : 'status-pending'}`}>
          {complaint.status === 'Ready to Commit' && <span className="status-dot">●</span>}
          {complaint.status}
        </span>
      </div>

      {/* ===== SECTION 1: ORIGIN & CUSTOMER DETAILS ===== */}
      <div className="form-section">
        <h3 className="section-title">1. ORIGIN & CUSTOMER DETAILS</h3>
        <div className="field-row">
          <div className="field-group">
            <label className="field-label">Complaint Source</label>
            <input
              type="text"
              className={`field-input ${complaint.complaint_source ? 'filled' : ''}`}
              value={complaint.complaint_source}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
          <div className="field-group">
            <label className="field-label">Customer Name</label>
            <input
              type="text"
              className={`field-input ${complaint.customer_name ? 'filled' : ''}`}
              value={complaint.customer_name}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
        </div>
      </div>

      {/* ===== SECTION 2: PRODUCT & BATCH IDENTIFICATION ===== */}
      <div className="form-section">
        <h3 className="section-title">2. PRODUCT & BATCH IDENTIFICATION</h3>
        <div className="field-row">
          <div className="field-group">
            <label className="field-label">Product Name</label>
            <input
              type="text"
              className={`field-input ${complaint.product_name ? 'filled' : ''}`}
              value={complaint.product_name}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
          <div className="field-group">
            <label className="field-label">Product Strength</label>
            <input
              type="text"
              className={`field-input ${complaint.product_strength ? 'filled' : ''}`}
              value={complaint.product_strength}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
        </div>
        <div className="field-row">
          <div className="field-group">
            <label className="field-label">Batch / Lot Number</label>
            <input
              type="text"
              className={`field-input ${complaint.batch_lot_number ? 'filled' : ''}`}
              value={complaint.batch_lot_number}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
          <div className="field-group">
            <label className="field-label">Affected Quantity</label>
            <input
              type="text"
              className={`field-input ${complaint.affected_quantity ? 'filled' : ''}`}
              value={complaint.affected_quantity}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
        </div>
        <div className="field-row">
          <div className="field-group">
            <label className="field-label">Manufacturing Date</label>
            <input
              type="text"
              className={`field-input ${complaint.manufacturing_date ? 'filled' : ''}`}
              value={complaint.manufacturing_date}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
          <div className="field-group">
            <label className="field-label">Expiry Date</label>
            <input
              type="text"
              className={`field-input ${complaint.expiry_date ? 'filled' : ''}`}
              value={complaint.expiry_date}
              placeholder="Awaiting AI extraction..."
              readOnly
            />
          </div>
        </div>
      </div>

      {/* ===== SECTION 3: FACILITY & MATERIAL IMPACT ===== */}
      <div className="form-section">
        <h3 className="section-title">3. FACILITY & MATERIAL IMPACT</h3>
        <div className="field-row">
          <div className="field-group">
            <label className="field-label">Originating Site Block</label>
            <input
              type="text"
              className={`field-input ${complaint.originating_site_block ? 'filled' : ''}`}
              value={complaint.originating_site_block}
              placeholder="Awaiting AI classification..."
              readOnly
            />
          </div>
          <div className="field-group">
            <label className="field-label">Impacted Non-Product Materials (NPM)</label>
            <input
              type="text"
              className={`field-input ${complaint.impacted_npm ? 'filled' : ''}`}
              value={complaint.impacted_npm}
              placeholder="e.g., Primary packaging..."
              readOnly
            />
          </div>
        </div>
      </div>

      {/* ===== SECTION 4: DEFECT ANALYSIS ===== */}
      <div className="form-section">
        <h3 className="section-title">4. DEFECT ANALYSIS</h3>
        <div className="field-row full-width">
          <div className="field-group">
            <label className="field-label">Complaint Category</label>
            <input
              type="text"
              className={`field-input ${complaint.complaint_category ? 'filled' : ''}`}
              value={complaint.complaint_category}
              placeholder="Awaiting AI classification..."
              readOnly
            />
          </div>
        </div>
        <div className="field-row full-width">
          <div className="field-group">
            <label className="field-label">Complaint Description</label>
            <textarea
              className={`field-textarea ${complaint.complaint_description ? 'filled' : ''}`}
              value={complaint.complaint_description}
              placeholder="AI will synthesize the complaint into a formal QMS description..."
              readOnly
              rows={3}
            />
          </div>
        </div>
      </div>

      {/* ===== SECTION 5: AI COPILOT RISK ASSESSMENT ===== */}
      <div className="risk-assessment-section">
        <div className="risk-header">
          <svg className="risk-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
          </svg>
          <svg className="risk-ai-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5z"/>
            <path d="M2 17l10 5 10-5"/>
            <path d="M2 12l10 5 10-5"/>
          </svg>
          <h3 className="risk-title">copilot risk assessment</h3>
        </div>
        <div className="field-row">
          <div className="field-group">
            <label className="field-label risk-label">Severity (Suggested)</label>
            <input
              type="text"
              className={`field-input ${complaint.severity ? 'filled' : ''}`}
              value={complaint.severity}
              placeholder="Awaiting AI assessment..."
              readOnly
            />
          </div>
          <div className="field-group">
            <label className="field-label risk-label">Suggested Next Action</label>
            <input
              type="text"
              className={`field-input ${complaint.suggested_next_action ? 'filled' : ''}`}
              value={complaint.suggested_next_action}
              placeholder="Awaiting AI assessment..."
              readOnly
            />
          </div>
        </div>
        <div className="field-row full-width">
          <div className="field-group">
            <label className="field-label risk-label">Initial Risk Assessment</label>
            <textarea
              className={`field-textarea ${complaint.initial_risk_assessment ? 'filled' : ''}`}
              value={complaint.initial_risk_assessment}
              placeholder="Awaiting AI assessment..."
              readOnly
              rows={2}
            />
          </div>
        </div>
      </div>

      {/* ===== COMMIT BUTTON ===== */}
      <button
        className={`commit-button ${complaint.status === 'Ready to Commit' ? 'active' : 'disabled'}`}
        onClick={handleCommit}
        disabled={complaint.status !== 'Ready to Commit'}
      >
        Commit to QMS Ledger
      </button>
    </div>
  );
}

export default ComplaintForm;
