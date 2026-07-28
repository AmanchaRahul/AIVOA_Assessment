/**
 * ChatPanel Component
 * ====================
 * The right panel showing the "AIVOA Copilot" AI chat interface.
 * 
 * Structure:
 * - Header: "AIVOA Copilot" title + status dot
 * - Message area: Scrollable chat bubbles (user = purple, AI = white)
 * - Input area: Text input + file upload (paperclip) + send button
 * 
 * How it connects to the AI:
 * 1. User types a message and hits send (or Enter)
 * 2. Message is added to Redux chat state (shows immediately in UI)
 * 3. sendChatMessage async thunk is dispatched
 * 4. Loading state shows typing indicator (...)
 * 5. On response, AI message appears + complaint form auto-populates
 * 
 * File upload:
 * - Clicking the paperclip opens a file picker (PDF, TXT)
 * - Selected file triggers uploadFile thunk
 * - AI extracts complaint data from the document
 */

import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChatMessage, uploadFile, addUserMessage, addFileMessage } from '../store/chatSlice';
import { setComplaintData } from '../store/complaintSlice';
import './ChatPanel.css';

function ChatPanel() {
  const dispatch = useDispatch();
  const { messages, loading } = useSelector((state) => state.chat);
  const complaint = useSelector((state) => state.complaint);
  
  const [inputMessage, setInputMessage] = useState('');
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  /**
   * Handle sending a text message.
   * 
   * Flow:
   * 1. Add user message to chat immediately (optimistic UI)
   * 2. Dispatch sendChatMessage thunk (calls backend API)
   * 3. When response arrives, chat slice adds AI message
   * 4. We also check if response has complaint_data → update form
   */
  const handleSend = async () => {
    if (!inputMessage.trim() || loading) return;

    const message = inputMessage.trim();
    setInputMessage('');

    // Add user message to chat
    dispatch(addUserMessage(message));

    // Send to AI agent and wait for response
    const result = await dispatch(sendChatMessage({
      message,
      complaintId: complaint.id  // Pass current complaint ID for edit context
    }));

    // If the AI returned complaint data, update the form
    if (result.payload && result.payload.complaint_data) {
      dispatch(setComplaintData(result.payload.complaint_data));
    }
  };

  /**
   * Handle file upload.
   * Triggered when user selects a file via the paperclip button.
   */
  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    // Show file name in chat
    dispatch(addFileMessage(file.name));

    // Upload to backend for AI extraction
    const result = await dispatch(uploadFile({
      file,
      complaintId: complaint.id
    }));

    // Update form with extracted data
    if (result.payload && result.payload.complaint_data) {
      dispatch(setComplaintData(result.payload.complaint_data));
    }

    // Reset file input so the same file can be re-uploaded
    event.target.value = '';
  };

  /**
   * Handle Enter key press to send message.
   * Shift+Enter for new line (in a textarea - but we use input here).
   */
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-panel">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-left">
          <svg className="chat-header-icon" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5z"/>
            <path d="M2 17l10 5 10-5"/>
            <path d="M2 12l10 5 10-5"/>
          </svg>
          <div>
            <h2 className="chat-title">AIVOA Copilot</h2>
            <p className="chat-subtitle">Drop complaint files or paste text below.</p>
          </div>
        </div>
        <span className="online-dot"></span>
      </div>

      {/* Messages Area */}
      <div className="messages-area">
        {messages.map((msg, index) => (
          <div key={index} className={`message-wrapper ${msg.role}`}>
            {/* Icon for AI messages */}
            {msg.role === 'assistant' && (
              <div className="message-icon">
                {msg.tool_used ? (
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#10B981" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                ) : (
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
                  </svg>
                )}
              </div>
            )}
            
            {/* Message bubble */}
            <div className={`message-bubble ${msg.role} ${msg.type === 'file' ? 'file-message' : ''}`}>
              {msg.type === 'file' ? (
                <div className="file-indicator">
                  <svg className="file-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#E74C3C" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                    <polyline points="14 2 14 8 20 8"/>
                    <line x1="16" y1="13" x2="8" y2="13"/>
                    <line x1="16" y1="17" x2="8" y2="17"/>
                  </svg>
                  <div className="file-info">
                    <span className="file-name">{msg.content}</span>
                    <span className="file-type">PDF Document</span>
                  </div>
                </div>
              ) : (
                <p className="message-text">{msg.content}</p>
              )}
            </div>

            {/* Icon for user messages */}
            {msg.role === 'user' && msg.type !== 'file' && (
              <div className="message-icon user-icon">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
              </div>
            )}
          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="message-wrapper assistant">
            <div className="message-icon">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
              </svg>
            </div>
            <div className="typing-indicator">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <div className="input-container">
          {/* File upload button (paperclip) */}
          <button
            className="attach-button"
            onClick={() => fileInputRef.current?.click()}
            disabled={loading}
            title="Upload a complaint document (PDF)"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/>
            </svg>
          </button>
          
          {/* Hidden file input */}
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            accept=".pdf,.txt,.doc,.docx"
            style={{ display: 'none' }}
          />

          {/* Text input */}
          <input
            type="text"
            className="chat-input"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type a message or paste a complaint..."
            disabled={loading}
          />

          {/* Send button */}
          <button
            className="send-button"
            onClick={handleSend}
            disabled={!inputMessage.trim() || loading}
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
          </button>
        </div>
        
        {/* Footer */}
        <p className="powered-by">POWERED BY LANGGRAPH</p>
      </div>
    </div>
  );
}

export default ChatPanel;
