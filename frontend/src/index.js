/**
 * React Entry Point
 * ==================
 * This file bootstraps the React application.
 * - Wraps the App component in Redux Provider (for global state)
 * - Renders into the #root div in public/index.html
 */

import React from 'react';
import ReactDOM from 'react-dom/client';
import { Provider } from 'react-redux';
import { store } from './store/store';
import App from './App';
import './index.css';

// Create a root and render the app wrapped in Redux Provider
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <Provider store={store}>
      <App />
    </Provider>
  </React.StrictMode>
);
