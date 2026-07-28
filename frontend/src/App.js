/**
 * App Component
 * ==============
 * The root component that establishes the two-panel layout:
 * - Left: ComplaintForm (Log Customer Complaint)
 * - Right: ChatPanel (AIVOA Copilot)
 * 
 * Layout uses CSS Grid with 60/40 split (form gets more space).
 */

import React from 'react';
import ComplaintForm from './components/ComplaintForm';
import ChatPanel from './components/ChatPanel';
import './App.css';

function App() {
  return (
    <div className="app">
      {/* Top accent bar - purple gradient matching screenshots */}
      <div className="top-bar"></div>
      
      {/* Main two-panel layout */}
      <div className="app-layout">
        {/* Left Panel - Complaint Form */}
        <div className="left-panel">
          <ComplaintForm />
        </div>
        
        {/* Right Panel - AI Chat */}
        <div className="right-panel">
          <ChatPanel />
        </div>
      </div>
    </div>
  );
}

export default App;
