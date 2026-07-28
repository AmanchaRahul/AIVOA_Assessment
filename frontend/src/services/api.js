/**
 * API Service Layer
 * ==================
 * Centralizes all HTTP communication with the FastAPI backend.
 * Uses Axios for HTTP requests.
 * 
 * Why a separate service layer?
 * - Keeps API logic out of components and Redux slices
 * - Easy to change base URL, add auth headers, handle retries
 * - Single place to configure interceptors (e.g., token refresh)
 * 
 * Functions:
 * - sendMessage(): Send chat text to AI agent
 * - uploadDocument(): Upload PDF for extraction
 * - createComplaint(): Create complaint directly
 * - updateComplaint(): Update complaint fields
 * - getComplaint(): Get complaint by ID
 */

import axios from 'axios';

// Base URL for the FastAPI backend
// In development, React runs on :3000, FastAPI on :8000
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create an Axios instance with default configuration
const api = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Send a chat message to the AI agent.
 * 
 * @param {string} message - The user's text message
 * @param {number|null} complaintId - ID of existing complaint (for edits)
 * @returns {object} { response, complaint_data, tool_used }
 */
export const sendMessage = async (message, complaintId = null) => {
  const payload = {
    message,
    complaint_id: complaintId,
  };
  const response = await api.post('/chat', payload);
  return response.data;
};

/**
 * Upload a document (PDF/text) for AI extraction.
 * 
 * Uses FormData because we're sending a file (multipart/form-data).
 * 
 * @param {File} file - The file object from <input type="file">
 * @param {number|null} complaintId - ID of existing complaint (optional)
 * @returns {object} { response, complaint_data, tool_used }
 */
export const uploadDocument = async (file, complaintId = null) => {
  const formData = new FormData();
  formData.append('file', file);
  if (complaintId) {
    formData.append('complaint_id', complaintId.toString());
  }
  
  const response = await api.post('/chat/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

/**
 * Create a new complaint directly (used by "Commit to QMS Ledger" button).
 * @param {object} complaintData - All complaint fields
 * @returns {object} Created complaint with ID
 */
export const createComplaint = async (complaintData) => {
  const response = await api.post('/complaints', complaintData);
  return response.data;
};

/**
 * Update an existing complaint.
 * @param {number} id - Complaint ID
 * @param {object} updateData - Fields to update
 * @returns {object} Updated complaint
 */
export const updateComplaint = async (id, updateData) => {
  const response = await api.put(`/complaints/${id}`, updateData);
  return response.data;
};

/**
 * Get a complaint by ID.
 * @param {number} id - Complaint ID
 * @returns {object} Complaint data
 */
export const getComplaint = async (id) => {
  const response = await api.get(`/complaints/${id}`);
  return response.data;
};

export default api;
