import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble.jsx";
import Composer from "./Composer.jsx";

export default function ChatPanel({ messages, isWaiting, ticket, onSend }) {
  const threadRef = useRef(null);

  useEffect(() => {
    const el = threadRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages, isWaiting]);

  return (
    <section className="chat-panel">
      <div className="chat-panel__topbar">
        <div className="chat-panel__title">Asset Troubleshooting</div>
        <div className={`chat-panel__phase ${ticket ? "chat-panel__phase--escalated" : ""}`}>
          {ticket ? "Escalated to engineer" : "Diagnosing issue"}
        </div>
      </div>

      <div className="chat-panel__thread" ref={threadRef}>
        {messages.length === 0 && !isWaiting ? (
          <div className="empty-state">
            <div className="empty-state__mark">SD</div>
            <div className="empty-state__title">What's going on with your asset?</div>
            <div className="empty-state__hint">
              Describe the issue or ask how to do something — the assistant will take it from
              there.
            </div>
          </div>
        ) : (
          <>
            {messages.map((message, index) => (
              <MessageBubble key={index} text={message.text} kind={message.kind} />
            ))}
            {isWaiting && (
              <div className="message message--bot">
                <div className="message__bubble message__bubble--typing">
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                </div>
              </div>
            )}
          </>
        )}
      </div>
      <Composer disabled={isWaiting} onSend={onSend} />
    </section>
  );
}
