import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const FONT_STACK = [
  "-apple-system",
  "BlinkMacSystemFont",
  "Segoe UI",
  "Roboto",
  "Helvetica",
  "Arial",
  "sans-serif",
].join(", ");

const styles = {
  page: {
    minHeight: "100vh",
    background: "#f8fafc",
    padding: "40px 16px",
    fontFamily: FONT_STACK,
    color: "#0f172a",
  },
  card: {
    maxWidth: 760,
    margin: "0 auto",
    background: "#ffffff",
    border: "1px solid #e2e8f0",
    borderRadius: 12,
    padding: 28,
    boxShadow: "0 1px 3px rgba(15, 23, 42, 0.06)",
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "flex-start",
    gap: 16,
    marginBottom: 24,
  },
  title: {
    margin: 0,
    fontSize: 22,
    fontWeight: 600,
    letterSpacing: "-0.01em",
  },
  subtitle: {
    margin: "6px 0 0 0",
    color: "#64748b",
    fontSize: 14,
  },
  badge: {
    fontSize: 12,
    fontWeight: 600,
    padding: "4px 10px",
    borderRadius: 999,
    whiteSpace: "nowrap",
  },
  tabs: {
    display: "flex",
    gap: 8,
    marginBottom: 20,
  },
  tabBtn: {
    padding: "8px 16px",
    fontSize: 14,
    fontWeight: 500,
    background: "#f1f5f9",
    border: "1px solid #e2e8f0",
    borderRadius: 8,
    cursor: "pointer",
    color: "#334155",
  },
  tabActive: {
    background: "#2563eb",
    color: "#ffffff",
    borderColor: "#2563eb",
  },
  field: {
    marginBottom: 16,
  },
  label: {
    display: "block",
    fontSize: 13,
    fontWeight: 500,
    color: "#334155",
    marginBottom: 6,
  },
  input: {
    width: "100%",
    padding: "10px 12px",
    fontSize: 15,
    border: "1px solid #cbd5e1",
    borderRadius: 8,
    outline: "none",
    boxSizing: "border-box",
    background: "#ffffff",
    color: "#0f172a",
  },
  actions: {
    display: "flex",
    alignItems: "center",
    gap: 12,
  },
  button: {
    padding: "10px 18px",
    fontSize: 15,
    fontWeight: 500,
    color: "#ffffff",
    background: "#2563eb",
    border: "none",
    borderRadius: 8,
    cursor: "pointer",
  },
  buttonDisabled: {
    background: "#93c5fd",
    cursor: "not-allowed",
  },
  helper: {
    fontSize: 13,
    color: "#64748b",
    marginTop: 8,
  },
  errorBox: {
    marginTop: 16,
    padding: 12,
    background: "#fef2f2",
    border: "1px solid #fecaca",
    borderRadius: 8,
    color: "#991b1b",
    fontSize: 14,
  },
  resultsHeader: {
    marginTop: 24,
    marginBottom: 12,
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    fontSize: 14,
  },
  copyAllBtn: {
    padding: "6px 12px",
    fontSize: 13,
    fontWeight: 500,
    color: "#1e293b",
    background: "#f1f5f9",
    border: "1px solid #e2e8f0",
    borderRadius: 6,
    cursor: "pointer",
  },
  list: {
    listStyle: "none",
    padding: 0,
    margin: 0,
    border: "1px solid #e2e8f0",
    borderRadius: 8,
    overflow: "hidden",
  },
  listItem: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 12,
    padding: "10px 14px",
    borderBottom: "1px solid #f1f5f9",
    background: "#ffffff",
  },
  email: {
    fontSize: 14,
    color: "#0f172a",
    overflow: "hidden",
    textOverflow: "ellipsis",
    whiteSpace: "nowrap",
  },
  copyBtn: {
    padding: "4px 10px",
    fontSize: 12,
    fontWeight: 500,
    color: "#2563eb",
    background: "#eff6ff",
    border: "1px solid #bfdbfe",
    borderRadius: 6,
    cursor: "pointer",
    whiteSpace: "nowrap",
  },
  emptyState: {
    marginTop: 24,
    color: "#94a3b8",
    fontSize: 14,
    textAlign: "center",
  },
};

function App() {
  const [tab, setTab] = useState("scrape"); // "scrape" | "name"
  const [query, setQuery] = useState("https://fman.com.ng/members-list/");
  const [region, setRegion] = useState("usa");
  const [status, setStatus] = useState("idle");
  const [emails, setEmails] = useState([]);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(null);

  async function generateNameQuery() {
    setError("");
    try {
      const res = await fetch(`${API}/name-query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ region }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setQuery(data.query);
      setTab("scrape");
    } catch (e) {
      setError("Could not generate query: " + String(e));
    }
  }

  async function startScrape() {
    if (!query.trim()) return;
    setStatus("pending");
    setEmails([]);
    setError("");
    setCopied(null);

    console.log("API URL:", API);
    console.log("VITE_API_URL:", import.meta.env.VITE_API_URL);

    try {
      const res = await fetch(`${API}/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      pollJob(data.job_id);
    } catch (e) {
      setStatus("failed");
      setError(String(e));
    }
  }

  function pollJob(jobId) {
    const timer = setInterval(async () => {
      try {
        const res = await fetch(`${API}/jobs/${jobId}`);
        if (res.status === 404) {
          clearInterval(timer);
          setStatus("failed");
          setError("Job not found - the server may have restarted. Try again.");
          return;
        }
        const data = await res.json();
        if (data.status === "completed") {
          clearInterval(timer);
          setEmails(data.emails);
          setStatus("completed");
        } else if (data.status === "failed") {
          clearInterval(timer);
          setStatus("failed");
          setError(data.error || "Scrape failed");
        } else {
          setStatus(data.status);
        }
      } catch (e) {
        clearInterval(timer);
        setStatus("failed");
        setError(String(e));
      }
    }, 3000);
  }

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(label);
      setTimeout(() => setCopied(null), 1500);
    } catch (e) {
      setError("Copy failed: " + String(e));
    }
  }

  const busy = status === "pending" || status === "running";

  const statusBadge = (() => {
    if (status === "idle") return { text: "Ready", color: "#64748b", bg: "#f1f5f9" };
    if (busy) return { text: "Scraping", color: "#92400e", bg: "#fef3c7" };
    if (status === "completed") return { text: "Done", color: "#166534", bg: "#dcfce7" };
    return { text: "Failed", color: "#991b1b", bg: "#fee2e2" };
  })();

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <header style={styles.header}>
          <div>
            <h1 style={styles.title}>Email Extractor</h1>
            <p style={styles.subtitle}>
              Extract emails from directory pages or any URL.
            </p>
          </div>
          <span
            style={{
              ...styles.badge,
              color: statusBadge.color,
              background: statusBadge.bg,
            }}
          >
            {statusBadge.text}
          </span>
        </header>

        <div style={styles.tabs}>
          <button
            onClick={() => setTab("scrape")}
            style={{
              ...styles.tabBtn,
              ...(tab === "scrape" ? styles.tabActive : {}),
            }}
          >
            Scrape
          </button>
          <button
            onClick={() => setTab("name")}
            style={{
              ...styles.tabBtn,
              ...(tab === "name" ? styles.tabActive : {}),
            }}
          >
            Name
          </button>
        </div>

        {tab === "name" && (
          <div style={styles.field}>
            <label style={styles.label}>Region</label>
            <select
              value={region}
              onChange={(e) => setRegion(e.target.value)}
              style={styles.input}
            >
              <option value="usa">USA</option>
              <option value="uk">UK</option>
              <option value="canada">Canada</option>
              <option value="europe">Europe</option>
              <option value="asia">Asia</option>
            </select>
            <button
              onClick={generateNameQuery}
              style={{ ...styles.button, marginTop: 12 }}
            >
              Generate query from name
            </button>
            <p style={styles.helper}>
              Picks a name from the regional database and builds a search
              query. The scraper then finds only real, published emails.
            </p>
          </div>
        )}

        {tab === "scrape" && (
          <>
            <div style={styles.field}>
              <label style={styles.label}>Search query or URL</label>
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. USA association membership directory or https://example.com/members"
                style={styles.input}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !busy) startScrape();
                }}
              />
            </div>

            <div style={styles.actions}>
              <button
                onClick={startScrape}
                disabled={busy}
                style={{
                  ...styles.button,
                  ...(busy ? styles.buttonDisabled : {}),
                }}
              >
                {busy ? "Scraping..." : status === "failed" ? "Retry" : "Scrape"}
              </button>
              {busy && <span style={styles.helper}>Up to 90 seconds.</span>}
            </div>

            {status === "failed" && (
              <div style={styles.errorBox}>
                <strong>Failed.</strong> {error}
              </div>
            )}

            {status === "completed" && (
              <div style={styles.resultsHeader}>
                <div>
                  <strong>{emails.length}</strong>{" "}
                  {emails.length === 1 ? "email" : "emails"} found
                </div>
                {emails.length > 0 && (
                  <button
                    onClick={() => copyText(emails.join("\n"), "all")}
                    style={styles.copyAllBtn}
                  >
                    {copied === "all" ? "Copied!" : "Copy all"}
                  </button>
                )}
              </div>
            )}

            {emails.length > 0 && (
              <ul style={styles.list}>
                {emails.map((e) => (
                  <li key={e} style={styles.listItem}>
                    <code style={styles.email}>{e}</code>
                    <button
                      onClick={() => copyText(e, e)}
                      style={styles.copyBtn}
                      title="Copy email"
                    >
                      {copied === e ? "Copied!" : "Copy"}
                    </button>
                  </li>
                ))}
              </ul>
            )}

            {status === "idle" && (
              <p style={styles.emptyState}>
                No results yet. Enter a query or URL and click Scrape.
              </p>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default App;