export default function Sidebar({ conversations, activeId, onSelectConversation, onNewConversation }) {
  return (
    <aside className="rail">
      <div className="rail__brand">
        <div className="rail__mark">SD</div>
        <div className="rail__brand-text">
          <div className="rail__brand-name">Service Desk</div>
          <div className="rail__brand-sub">AI Triage Assistant</div>
        </div>
      </div>

      <button className="rail__new-button" type="button" onClick={onNewConversation}>
        <span className="rail__new-icon">+</span>
        New conversation
      </button>

      <div className="rail__divider" />

      <div className="rail__section">
        <div className="rail__label">Conversations</div>
        <div className="rail__list">
          {conversations.map((conversation) => (
            <button
              key={conversation.id}
              type="button"
              className={`conversation-item ${
                conversation.id === activeId ? "conversation-item--active" : ""
              }`}
              onClick={() => onSelectConversation(conversation.id)}
            >
              <span className="conversation-item__title">
                {conversation.title ?? "New conversation"}
              </span>
              {conversation.ticket && (
                <span className="conversation-item__meta">
                  <span className="conversation-item__ticket-dot" />
                  {conversation.ticket.ticketId}
                </span>
              )}
            </button>
          ))}
        </div>
      </div>

      <div className="rail__footer">
        <span className="status-dot" />
        Assistant online
      </div>
    </aside>
  );
}
