import React, { useEffect, useRef, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import TypingIndicator from './TypingIndicator';
import { sendMessage, addUserMessage } from '../../store/slices/chatSlice';
import '../../styles/Chat.css';

function ChatPanel() {
  const dispatch = useDispatch();
  const { messages, isLoading } = useSelector((s) => s.chat);
  const { formData, savedInteractionId } = useSelector((s) => s.interaction);
  const bottomRef = useRef(null);

  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isLoading]);

  const handleSend = useCallback(
    (text) => {
      dispatch(addUserMessage(text));
      dispatch(
        sendMessage({
          message: text,
          interactionId: savedInteractionId,
          currentFormState: formData,
        })
      );
    },
    [dispatch, formData, savedInteractionId]
  );

  return (
    <div className="chat-panel">
      <div className="chat-panel__header">
        <div className="chat-panel__header-left">
          <span className="chat-panel__robot-icon">🤖</span>
          <div>
            <div className="chat-panel__title">AI Assistant</div>
            <div className="chat-panel__subtitle">Describe your HCP interaction</div>
          </div>
        </div>
        <div className={`chat-panel__status${isLoading ? ' chat-panel__status--active' : ''}`}>
          {isLoading ? (
            <>
              <span className="status-dot status-dot--pulse" />
              Processing…
            </>
          ) : (
            <>
              <span className="status-dot status-dot--ready" />
              Ready
            </>
          )}
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}
        {isLoading && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      <ChatInput onSend={handleSend} disabled={isLoading} />
    </div>
  );
}

export default ChatPanel;
