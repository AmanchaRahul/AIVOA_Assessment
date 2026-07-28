/**
 * Redux Store Configuration
 * ==========================
 * Uses Redux Toolkit's configureStore for simplified store setup.
 * 
 * The store holds ALL application state in one place:
 * - complaint: The current complaint form data
 * - chat: Chat messages and loading state
 * 
 * Redux Toolkit provides:
 * - Automatic Redux DevTools integration
 * - Automatic thunk middleware for async operations
 * - Immutable state updates via Immer (write "mutable" code that's actually immutable)
 */

import { configureStore } from '@reduxjs/toolkit';
import complaintReducer from './complaintSlice';
import chatReducer from './chatSlice';

export const store = configureStore({
  reducer: {
    complaint: complaintReducer,  // Manages form data
    chat: chatReducer,            // Manages chat messages
  },
});
