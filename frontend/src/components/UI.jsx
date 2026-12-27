import { useState, useEffect, useRef } from "react";
import {
  Copy,
  Check,
  Eye,
  EyeOff,
  X,
  Search,
  Database,
  KeyRound,
  Lock,
  Box,
} from "lucide-react";

export const title = (s) =>
  s === "api_key"
    ? "API Key"
    : s
        .toLowerCase()
        .replaceAll("_", " ")
        .replace(/^./, (c) => c.toUpperCase());
export const date = (s) =>
  new Date(s).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
export function Brand() {
  return (
    <div className="brand">
      <svg
        width="52"
        height="56"
        viewBox="0 0 52 56"
        fill="none"
        stroke="currentColor"
        strokeWidth="5"
      >
        <path d="M26 3 48 16V40L26 53 4 40V16Z M14 23V35L26 42 38 35V21L26 14 18 19 26 27" />
        <circle cx="26" cy="28" r="3" />
      </svg>
      Secret
      <br />
      Manager
    </div>
  );
}
export function Badge({ value }) {
  return <span className={"badge " + value}>{title(value)}</span>;
}
export function Name({ item }) {
  const Icon = {
    database: Database,
    password: Lock,
    api_key: KeyRound,
    other: Box,
  }[item.category];
  return (
    <span className="identity">
      <i className={item.category}>
        <Icon size={20} />
      </i>
      <span>
        <b className="mono">{item.name}</b>
        <small>
          {title(item.category)} · #{item.id}
        </small>
      </span>
    </span>
  );
}
export function Filter({ value, onChange, placeholder }) {
  return (
    <label className="search">
      <Search size={19} />
      <input
        type="search"
        aria-label={placeholder}
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </label>
  );
}
export function Drawer({ title, close, children }) {
  const ref = useRef(null);
  useEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
    >
      <header>
        <h2>{title}</h2>
        <button className="icon" aria-label="Close" onClick={close}>
          <X />
        </button>
      </header>
      {children}
    </dialog>
  );
}
export function Form({ submit, label, children }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function save(e) {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      await submit(Object.fromEntries(new FormData(e.currentTarget)));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <form onSubmit={save}>
      {children}
      {error && <div role="alert">{error}</div>}
      <button className="primary" disabled={busy}>
        {busy ? "Please wait…" : label}
      </button>
    </form>
  );
}
export function Password({
  label = "Password",
  name = "password",
  autoComplete = "current-password",
  required = true,
}) {
  const [show, setShow] = useState(false);
  return (
    <label>
      {label}
      <span className="field">
        <input
          required={required}
          name={name}
          type={show ? "text" : "password"}
          autoComplete={autoComplete}
        />
        <button
          type="button"
          className="icon"
          aria-label={show ? "Hide" : "Show"}
          onClick={() => setShow(!show)}
        >
          {show ? <EyeOff /> : <Eye />}
        </button>
      </span>
    </label>
  );
}
export function Value({ read }) {
  const [value, setValue] = useState(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const mounted = useRef(true);
  useEffect(
    () => () => {
      mounted.current = false;
    },
    [],
  );
  useEffect(() => {
    const clear = () => {
      setValue(null);
      setMessage("");
    };
    const timer = setTimeout(clear, 15000);
    document.addEventListener("visibilitychange", clear);
    return () => {
      clearTimeout(timer);
      document.removeEventListener("visibilitychange", clear);
    };
  }, [value, message]);
  async function access(copy) {
    setBusy(true);
    try {
      const text = value ?? (await read());
      if (!mounted.current || document.hidden) return;
      if (copy) {
        await navigator.clipboard.writeText(text);
        setMessage("Copied");
      } else setValue(text);
    } catch (e) {
      setMessage(e.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div>
      <div className="field">
        <input
          aria-label="Secret value"
          className="mono"
          readOnly
          value={value ?? "••••••••••••••"}
        />
        <button
          className="icon"
          disabled={busy}
          aria-label={value === null ? "Reveal" : "Hide"}
          onClick={() => (value === null ? access(false) : setValue(null))}
        >
          {value === null ? <Eye /> : <EyeOff />}
        </button>
        <button
          className="icon"
          disabled={busy}
          aria-label="Copy"
          onClick={() => access(true)}
        >
          {message === "Copied" ? <Check /> : <Copy />}
        </button>
      </div>
      <small role="status">{message}</small>
    </div>
  );
}
