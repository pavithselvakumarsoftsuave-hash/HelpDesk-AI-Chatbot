import renderMarkdown from "../utils/renderMarkdown";

const LABELS = {
  user: "You",
  bot: "Assistant",
  ticket: "Assistant",
};

export default function MessageBubble({ text, kind }) {
  return (
    <div className={`message message--${kind}`}>
      <div className="message__meta">{LABELS[kind]}</div>
      <div className="message__bubble">
        {kind === "ticket" && <div className="message__flag">Ticket created</div>}
        {kind === "user" ? text : renderMarkdown(text)}
      </div>
    </div>
  );
}
