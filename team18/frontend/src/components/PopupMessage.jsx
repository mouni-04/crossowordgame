import React from 'react';
import './PopupMessage.css';

function PopupMessage({ show, type = 'info', message, onClose }) {
  if (!show) return null;
  return (
    <div className={`popup-message popup-${type}`} onClick={onClose}>
      <div className="popup-message-content">
        <span className="popup-message-icon">
          {type === 'success' ? '🎉' : type === 'error' ? '❌' : 'ℹ️'}
        </span>
        <span className="popup-message-text">{message}</span>
        <button className="popup-message-close" onClick={onClose}>
          ×
        </button>
      </div>
    </div>
  );
}

export default PopupMessage;
