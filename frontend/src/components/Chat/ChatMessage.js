import React from 'react';
import LanguageIndicator from './LanguageIndicator';

const TOOL_LABELS = {
  extract_and_log_interaction: '🔍 Extracted',
  edit_interaction: '✏️ Edited',
  get_hcp_history: '📖 History',
  analyze_sentiment: '💬 Sentiment',
  suggest_next_steps: '🎯 Next Steps',
};

function renderMarkdown(text) {
  if (!text) return '';
  return text
    .split('\n')
    .map((line, i) => {
      line = line
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>');
      if (line.startsWith('• ') || line.startsWith('- ')) {
        return `<div class="msg-bullet">${line.slice(2)}</div>`;
      }
      if (/^\d+\./.test(line)) {
        return `<div class="msg-bullet">${line}</div>`;
      }
      if (line.trim() === '') return '<div class="msg-spacer"></div>';
      return `<span>${line}</span><br/>`;
    })
    .join('');
}

function ChatMessage({ message }) {
  const isUser = message.role === 'user';
  const toolLabel = message.tool_used ? TOOL_LABELS[message.tool_used] : null;
  const languageInfo = message.language_info;

  return (
    <div className={`message-row message-row--${isUser ? 'user' : 'ai'}`}>
      {!isUser && (
        <div className="message-avatar">🤖</div>
      )}
      <div className={`message-bubble message-bubble--${isUser ? 'user' : 'ai'}${message.isError ? ' message-bubble--error' : ''}`}>
        {!isUser && languageInfo && languageInfo.is_translated && (
          <LanguageIndicator languageInfo={languageInfo} isVisible={true} />
        )}
        {toolLabel && (
          <div className="message-tool-badge">{toolLabel}</div>
        )}
        <div
          className="message-content"
          dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
        />
        <div className="message-time">
          {new Date(message.timestamp).toLocaleTimeString('en-IN', {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </div>
      </div>
      {isUser && (
        <div className="message-avatar message-avatar--user">👤</div>
      )}
    </div>
  );
}

export default ChatMessage;
