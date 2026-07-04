const BOLD_RE = /\*\*(.+?)\*\*/g;

function renderInline(text, keyPrefix) {
  const parts = [];
  let lastIndex = 0;
  let match;
  let index = 0;

  BOLD_RE.lastIndex = 0;
  while ((match = BOLD_RE.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push(text.slice(lastIndex, match.index));
    }
    parts.push(<strong key={`${keyPrefix}-b${index++}`}>{match[1]}</strong>);
    lastIndex = BOLD_RE.lastIndex;
  }

  if (lastIndex < text.length) {
    parts.push(text.slice(lastIndex));
  }

  return parts;
}

const BULLET_RE = /^\s*[-*]\s+(.*)$/;
const NUMBERED_RE = /^\s*\d+[.)]\s+(.*)$/;

export default function renderMarkdown(text) {
  const lines = (text || "").split("\n");
  const blocks = [];
  let listItems = null;
  let listType = null;

  const flushList = () => {
    if (!listItems) return;
    const Tag = listType === "ol" ? "ol" : "ul";
    blocks.push(
      <Tag key={`list-${blocks.length}`} className="message__list">
        {listItems.map((item, i) => (
          <li key={i}>{renderInline(item, `li${blocks.length}-${i}`)}</li>
        ))}
      </Tag>
    );
    listItems = null;
    listType = null;
  };

  lines.forEach((line, i) => {
    const bulletMatch = line.match(BULLET_RE);
    const numberedMatch = line.match(NUMBERED_RE);

    if (bulletMatch) {
      if (listType !== "ul") flushList();
      listType = "ul";
      listItems = listItems || [];
      listItems.push(bulletMatch[1]);
      return;
    }

    if (numberedMatch) {
      if (listType !== "ol") flushList();
      listType = "ol";
      listItems = listItems || [];
      listItems.push(numberedMatch[1]);
      return;
    }

    flushList();

    if (line.trim() === "") {
      return;
    }

    blocks.push(<p key={`p-${i}`}>{renderInline(line, `p${i}`)}</p>);
  });

  flushList();

  return blocks;
}
