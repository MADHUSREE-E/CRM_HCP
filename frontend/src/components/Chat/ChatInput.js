import React, { useState, useRef, useCallback } from 'react';
import { useSelector } from 'react-redux';
import LanguageSelector from './LanguageSelector';

function ChatInput({ onSend, disabled }) {
  const preferredLanguage = useSelector((state) => state.chat.detectedLanguage);
  const [text, setText] = useState('');
  const textareaRef = useRef(null);

  const handleSend = useCallback(() => {
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed, preferredLanguage);
    setText('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  }, [text, disabled, onSend, preferredLanguage]);

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleInput = (e) => {
    setText(e.target.value);
    const el = e.target;
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 150) + 'px';
  };

  return (
    <div className="chat-input-area">
      <div className="chat-input-toolbar">
        <LanguageSelector />
      </div>
      <div className="chat-input-box">
        <textarea
          ref={textareaRef}
          className="chat-textarea"
          value={text}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          placeholder="Describe Interaction in English, Telugu, or Hindi..."
          disabled={disabled}
          rows={2}
        />
        <button
          className={`chat-send-btn${disabled || !text.trim() ? ' chat-send-btn--disabled' : ''}`}
          onClick={handleSend}
          disabled={disabled || !text.trim()}
          aria-label="Send message"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
            <path d="M22 2L11 13" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </button>
      </div>
      <p className="chat-input-hint">
        💡 Try: <em>"Change the time to 4pm"</em> · <em>"What were my last visits with this doctor?"</em> · <em>Shift+Enter for new line</em> 🌐 <em>Multi-language support: English, Telugu, Hindi</em>
      </p>
    </div>
  );
}

export default ChatInput;
