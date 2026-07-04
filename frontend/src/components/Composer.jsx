import { useEffect, useRef, useState } from "react";

export default function Composer({ disabled, onSend }) {
  const [value, setValue] = useState("");
  const inputRef = useRef(null);

  useEffect(() => {
    if (!disabled) {
      inputRef.current?.focus();
    }
  }, [disabled]);

  function handleSubmit(event) {
    event.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
  }

  return (
    <form className="composer" onSubmit={handleSubmit}>
      <input
        ref={inputRef}
        className="composer__input"
        type="text"
        value={value}
        onChange={(event) => setValue(event.target.value)}
        placeholder="Describe your issue..."
        autoComplete="off"
        disabled={disabled}
      />
      <button className="composer__button" type="submit" disabled={disabled}>
        Send
      </button>
    </form>
  );
}
