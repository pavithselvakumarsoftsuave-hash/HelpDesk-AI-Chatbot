import { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import ChatPanel from "./components/ChatPanel.jsx";
import { sendMessage } from "./api/chatApi.js";

const STORAGE_KEY = "service-desk-chat-state-v2";
const TITLE_MAX_LENGTH = 42;

function createId() {
  return crypto.randomUUID();
}

function titleFromMessage(text) {
  const trimmed = text.trim().replace(/\s+/g, " ");
  if (trimmed.length <= TITLE_MAX_LENGTH) return trimmed;
  return `${trimmed.slice(0, TITLE_MAX_LENGTH).trimEnd()}…`;
}

function createConversation() {
  const id = createId();
  return {
    id,
    sessionId: createId(),
    title: null,
    messages: [],
    ticket: null,
    createdAt: Date.now(),
  };
}

function loadStoredState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (!parsed.conversations || !parsed.activeId) return null;
    return parsed;
  } catch {
    return null;
  }
}

export default function App() {
  const stored = loadStoredState();
  const [conversations, setConversations] = useState(() => {
    if (stored?.conversations?.length) return stored.conversations;
    return [createConversation()];
  });
  const [activeId, setActiveId] = useState(() => {
    if (stored?.activeId && stored.conversations?.some((c) => c.id === stored.activeId)) {
      return stored.activeId;
    }
    return conversations[0].id;
  });
  const [isWaiting, setIsWaiting] = useState(false);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ conversations, activeId }));
  }, [conversations, activeId]);

  const activeConversation = conversations.find((c) => c.id === activeId) ?? conversations[0];

  function updateConversation(id, updater) {
    setConversations((prev) => prev.map((c) => (c.id === id ? updater(c) : c)));
  }

  async function handleSend(text) {
    const targetId = activeConversation.id;

    updateConversation(targetId, (c) => ({
      ...c,
      title: c.title ?? titleFromMessage(text),
      messages: [...c.messages, { text, kind: "user" }],
    }));
    setIsWaiting(true);

    try {
      const data = await sendMessage(activeConversation.sessionId, text);
      const kind = data.ticket_id ? "ticket" : "bot";

      updateConversation(targetId, (c) => ({
        ...c,
        messages: [...c.messages, { text: data.reply, kind }],
        ticket: data.ticket_id ? { ticketId: data.ticket_id, category: data.category } : c.ticket,
      }));
    } catch (err) {
      updateConversation(targetId, (c) => ({
        ...c,
        messages: [
          ...c.messages,
          { text: "Sorry, I couldn't reach the server. Please try again.", kind: "bot" },
        ],
      }));
    } finally {
      setIsWaiting(false);
    }
  }

  function handleNewConversation() {
    const conversation = createConversation();
    setConversations((prev) => [conversation, ...prev]);
    setActiveId(conversation.id);
    setIsWaiting(false);
  }

  function handleSelectConversation(id) {
    if (id === activeId) return;
    setActiveId(id);
    setIsWaiting(false);
  }

  return (
    <div className="app-shell">
      <Sidebar
        conversations={conversations}
        activeId={activeConversation.id}
        onSelectConversation={handleSelectConversation}
        onNewConversation={handleNewConversation}
      />
      <ChatPanel
        key={activeConversation.id}
        messages={activeConversation.messages}
        isWaiting={isWaiting}
        ticket={activeConversation.ticket}
        onSend={handleSend}
      />
    </div>
  );
}
