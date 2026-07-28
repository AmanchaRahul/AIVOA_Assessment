/**
 * Complaint Redux Slice
 * ======================
 * Manages the state of the "Log Customer Complaint" form (left panel).
 * 
 * This slice handles:
 * - Storing all complaint form fields
 * - Updating individual fields (when AI fills them)
 * - Bulk updating all fields at once (when AI logs a new complaint)
 * - Resetting the form
 * - Tracking the complaint status ("Pending Triage" / "Ready to Commit")
 * 
 * How Redux Toolkit slices work:
 * - createSlice() auto-generates action creators from reducers
 * - Reducers can "mutate" state directly (Immer handles immutability)
 * - Export actions for components to dispatch, reducer for the store
 */

import { createSlice } from '@reduxjs/toolkit';

// Initial state - empty form, Pending Triage status
const initialState = {
  id: null,                          // Database ID (null until saved)
  complaint_source: '',
  customer_name: '',
  product_name: '',
  product_strength: '',
  batch_lot_number: '',
  affected_quantity: '',
  manufacturing_date: '',
  expiry_date: '',
  originating_site_block: '',
  impacted_npm: '',
  complaint_category: '',
  complaint_description: '',
  structured_defect_summary: '',
  severity: '',
  suggested_next_action: '',
  initial_risk_assessment: '',
  status: 'Pending Triage',
};

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    /**
     * Update a single field in the complaint form.
     * Usage: dispatch(updateField({ field: 'customer_name', value: 'Apollo Pharmacy' }))
     */
    updateField: (state, action) => {
      const { field, value } = action.payload;
      state[field] = value;
    },

    /**
     * Bulk update multiple fields at once.
     * Used when AI returns complaint data - sets all provided fields.
     * Usage: dispatch(setComplaintData({ customer_name: 'Apollo', product_name: 'Amox...' }))
     */
    setComplaintData: (state, action) => {
      const data = action.payload;
      Object.keys(data).forEach(key => {
        if (key in state && data[key] !== undefined && data[key] !== null) {
          state[key] = data[key];
        }
      });
      // If we have data, mark as Ready to Commit
      if (Object.keys(data).length > 0) {
        state.status = 'Ready to Commit';
      }
    },

    /**
     * Reset the form to empty state.
     * Used when user wants to start a fresh complaint.
     */
    resetComplaint: () => initialState,

    /**
     * Set the complaint status.
     * "Pending Triage" → waiting for AI to fill
     * "Ready to Commit" → all data filled, ready to save
     */
    setStatus: (state, action) => {
      state.status = action.payload;
    },
  },
});

// Export action creators (components dispatch these)
export const { updateField, setComplaintData, resetComplaint, setStatus } = complaintSlice.actions;

// Export the reducer (store uses this)
export default complaintSlice.reducer;
