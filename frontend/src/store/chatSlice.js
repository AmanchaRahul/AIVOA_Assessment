/**
 * Chat Redux Slice
 * ==================
 * Manages the AIVOA Copilot chat panel state (right panel).
 * 
 * This slice handles:
 * - Chat message history (user messages + AI responses)
 * - Loading state (shows typing indicator)
 * - Async API calls to the backend (via createAsyncThunk)
 * 
 * How createAsyncThunk works:
 * - Defines an async operation that dispatches pending/fulfilled/rejected actions
 * - extraReducers handles these lifecycle actions
 * - pending: set loading=true (shows typing indicator)
 * - fulfilled: add AI response to messages
 * - rejected: show error message
 * 
 * Message format:
 * { role: 'user'|'assistant', content: string, type: 'text'|'file' }
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { sendMessage, uploadDocument } from '../services/api';

/**
 * Async thunk for sending a chat message to the AI agent.
 * 
 * Flow:
 * 1. Dispatches 'pending' → loading=true, typing indicator shows
 * 2. Calls the backend /api/chat endpoint
 * 3. On success → dispatches 'fulfilled' with response data
 * 4. On failure → dispatches 'rejected' with error message
 */
export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, complaintId }, { rejectWithValue }) => {
    try {
      const response = await sendMessage(message, complaintId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to get AI response');
    }
  }
);

/**
 * Async thunk for uploading a document for AI extraction.
 * Same lifecycle as sendChatMessage but calls the upload endpoint.
 */
export const uploadFile = createAsyncThunk(
  'chat/uploadFile',
  async ({ file, complaintId }, { rejectWithValue }) => {
    try {
      const response = await uploadDocument(file, complaintId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to process document');
    }
  }
);

// Initial state
const initialState = {
  messages: [
    // Welcome message from the AI
    {
      role: 'assistant',
      content: "Ready to process new complaints. You can paste the raw email from the customer, or upload a PDF of the complaint report. I will extract the data and run the initial risk assessment.",
      type: 'text'
    }
  ],
  loading: false,    // True when waiting for AI response
  error: null,       // Error message if something fails
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    /**
     * Add a user message to the chat history.
     * Called immediately when user hits send (before API call).
     */
    addUserMessage: (state, action) => {
      state.messages.push({
        role: 'user',
        content: action.payload,
        type: 'text'
      });
    },

    /**
     * Add a file upload indicator to chat.
     * Shows the file name in a special message bubble.
     */
    addFileMessage: (state, action) => {
      state.messages.push({
        role: 'user',
        content: action.payload,
        type: 'file'
      });
    },

    /**
     * Clear all messages and reset to initial state.
     */
    clearChat: () => initialState,
  },

  /**
   * extraReducers handles the lifecycle of async thunks.
   * Each thunk generates 3 action types: pending, fulfilled, rejected.
   */
  extraReducers: (builder) => {
    builder
      // --- sendChatMessage lifecycle ---
      .addCase(sendChatMessage.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        // Add the AI's response to the chat
        state.messages.push({
          role: 'assistant',
          content: action.payload.response,
          type: 'text',
          tool_used: action.payload.tool_used
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.messages.push({
          role: 'assistant',
          content: `Error: ${action.payload}`,
          type: 'text'
        });
      })

      // --- uploadFile lifecycle ---
      .addCase(uploadFile.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(uploadFile.fulfilled, (state, action) => {
        state.loading = false;
        state.messages.push({
          role: 'assistant',
          content: action.payload.response,
          type: 'text',
          tool_used: action.payload.tool_used
        });
      })
      .addCase(uploadFile.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.messages.push({
          role: 'assistant',
          content: `Error processing document: ${action.payload}`,
          type: 'text'
        });
      });
  },
});

export const { addUserMessage, addFileMessage, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
