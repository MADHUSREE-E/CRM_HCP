import React from 'react';

function TypingIndicator() {
  return (
    <div className="typing-indicator-wrapper">
      <div className="message-bubble message-bubble--ai">
        <div className="typing-indicator">
          <span className="typing-dot" />
          <span className="typing-dot" />
          <span className="typing-dot" />
        </div>
        <span className="typing-label">AI is thinking…</span>
      </div>
    </div>
  );
}

export default TypingIndicator;
