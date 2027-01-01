import { useState } from "react";
import { Server, Plus, RotateCw, Power, Trash2, RefreshCw } from "lucide-react";
import {
  Drawer,
  Form,
  Filter,
  Value,
  Badge,
  date,
  title,
} from "../components/UI";

export function Applications({ api, apps, create, refresh }) {
  const [query, setQuery] = useState("");
  const [panel, setPanel] = useState(create ? "new" : "");
  const [credentials, setCredentials] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const list = apps.filter((a) =>
    (a.name + " " + a.client_id).toLowerCase().includes(query.toLowerCase()),
  );
  async function issue(path, data) {
    setBusy(true);
    try {
      const r = await api(path, "POST", data);
      setCredentials(r.data);
      setPanel("credentials");
    } finally {
      setBusy(false);
    }
  }
  async function change(app, rotate) {
    const action = rotate
      ? "Rotate credentials and invalidate the old secret for"
      : app.is_active
        ? "Deactivate"
        : "Activate";
    if (!confirm(action + " " + app.name + "?")) return;
    setError("");
    setBusy(true);
    try {
      const path = "applications/" + app.id + "/";
      if (rotate) await issue(path + "rotate-secret/");
      else {
        await api(path + "status/", "PATCH", { is_active: !app.is_active });
        refresh();
      }
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <header>
        <h1>Applications</h1>
        <button
          disabled={busy}
          className="primary"
          onClick={() => setPanel("new")}
        >
          <Plus />
          Register application
        </button>
      </header>
      <Filter
        value={query}
        onChange={setQuery}
        placeholder="Search applications"
      />
      {error && <p role="alert">{error}</p>}
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Application</th>
              <th>Status</th>
              <th>Credentials</th>
              <th>Access</th>
            </tr>
          </thead>
          <tbody>
            {list.map((a) => (
              <tr key={a.id}>
                <td>
                  <span className="identity">
                    <i>
                      <Server />
                    </i>
                    <span>
                      <b>{a.name}</b>
                      <small>{a.client_id}</small>
                    </span>
                  </span>
                </td>
                <td>
                  <Badge value={a.is_active ? "active" : "inactive"} />
                </td>
                <td>
                  <button disabled={busy} onClick={() => change(a, true)}>
                    <RotateCw />
                    Rotate
                  </button>
                </td>
                <td>
                  <button disabled={busy} onClick={() => change(a, false)}>
                    <Power />
                    {a.is_active ? "Deactivate" : "Activate"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!list.length && <p>No applications to show.</p>}
      {panel && (
        <Drawer
          title={
            credentials ? "Application credentials" : "Register application"
          }
          close={() => {
            if (!busy) {
              if (credentials) {
                if (
                  confirm(
                    "Saved the credentials? You cannot view this client secret again.",
                  )
                )
                  refresh();
              } else setPanel("");
            }
          }}
        >
          {credentials ? (
            <>
              <p className="note">
                Save these credentials now. The client secret is shown only
                once.
              </p>
              <h3>Client ID</h3>
              <input readOnly value={credentials.client_id} />
              <h3>Client secret</h3>
              <Value read={() => credentials.client_secret} />
              <button className="primary wide" onClick={refresh}>
                I saved the credentials
              </button>
            </>
          ) : (
            <Form
              submit={(data) => issue("applications/", data)}
              label="Register application"
            >
              <label>
                Application name
                <input name="name" required />
              </label>
              <label>
                Description
                <textarea name="description" />
              </label>
              <p className="note">
                Save the credentials securely after registration.
              </p>
            </Form>
          )}
        </Drawer>
      )}
    </>
  );
}

export function Permissions({ api, apps, permissions, refresh }) {
  const [choices, setChoices] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const path = "applications/permissions/";
  async function openGrant() {
    setLoading(true);
    setError("");
    try {
      const result = await api(path + "secrets/");
      setChoices(result.data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }
  const list = permissions.filter((p) =>
    [p.application_name, p.secret_name, "#" + p.secret]
      .join(" ")
      .toLowerCase()
      .includes(query.toLowerCase()),
  );
  async function revoke(p) {
    if (
      !confirm(
        "Revoke " + p.application_name + " access to secret #" + p.secret + "?",
      )
    )
      return;
    try {
      await api(path + p.id + "/", "DELETE");
      refresh();
    } catch (e) {
      setError(e.message);
    }
  }
  return (
    <>
      <header>
        <h1>Permissions</h1>
        <button
          className="primary"
          disabled={!apps.length || loading}
          onClick={openGrant}
        >
          <Plus />
          {loading ? "Loading secrets…" : "Grant access"}
        </button>
      </header>
      <Filter
        value={query}
        onChange={setQuery}
        placeholder="Search by application, secret or ID"
      />
      {error && <p role="alert">{error}</p>}
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Application</th>
              <th>Secret</th>
              <th>Access</th>
              <th>Granted</th>
              <th>Revoke</th>
            </tr>
          </thead>
          <tbody>
            {list.map((p) => (
              <tr key={p.id}>
                <td>
                  <b>{p.application_name}</b>
                </td>
                <td>
                  #{p.secret} · {p.secret_name}
                </td>
                <td>
                  <Badge value="retrieve" />
                </td>
                <td>{date(p.created_at)}</td>
                <td>
                  <button
                    className="icon"
                    aria-label="Revoke"
                    onClick={() => revoke(p)}
                  >
                    <Trash2 />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!list.length && (
        <p>
          {apps.length
            ? "No permissions to show."
            : "Register an application before granting access."}
        </p>
      )}
      {choices && (
        <Drawer title="Grant access" close={() => setChoices(null)}>
          {choices.length === 0 ? (
            <p>No secrets are available to grant access to.</p>
          ) : (
            <Form
              label="Grant access"
              submit={async (data) => {
                await api(path, "POST", data);
                refresh();
              }}
            >
              <label>
                Application
                <select name="application">
                  {apps.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.name}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Secret
                <select name="secret" required defaultValue="">
                  <option value="" disabled>
                    Select a secret
                  </option>
                  {choices.map((secret) => (
                    <option key={secret.id} value={secret.id}>
                      #{secret.id} — {secret.name} — Owner: {secret.owner}
                    </option>
                  ))}
                </select>
              </label>
              <p className="note">
                This allows the application to retrieve the selected secret.
              </p>
            </Form>
          )}
        </Drawer>
      )}
    </>
  );
}

export function Events({ logs }) {
  return (
    <>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Actor</th>
              <th>Action</th>
              <th>Resource</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((l) => (
              <tr key={l.id}>
                <td>{date(l.created_at)}</td>
                <td>
                  <b>{l.actor_name}</b>
                  <small>{title(l.actor_type)}</small>
                </td>
                <td>{title(l.action)}</td>
                <td>
                  {title(l.resource_type)}{" "}
                  {l.resource_id != null ? "#" + l.resource_id : ""}
                </td>
                <td>
                  <Badge value={l.status} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!logs.length && <p>No events to show.</p>}
    </>
  );
}
export function Audit({ logs, refresh }) {
  const [page, setPage] = useState(0);
  const [filters, setFilters] = useState({});
  function change(key, value) {
    setPage(0);
    setFilters({ ...filters, [key]: value });
  }
  const rows = logs.filter((l) =>
    Object.entries(filters).every(
      ([k, v]) =>
        !v ||
        (k === "date"
          ? new Date(l.created_at).toDateString() ===
            new Date(v + "T00:00").toDateString()
          : l[k] === v),
    ),
  );
  return (
    <>
      <header>
        <h1>Audit logs</h1>
        <button onClick={refresh}>
          <RefreshCw />
          Refresh
        </button>
      </header>
      <p>Filtering the latest {logs.length} events (up to 100).</p>
      <div className="filters">
        <input
          type="date"
          aria-label="Date"
          onChange={(e) => change("date", e.target.value)}
        />
        {["actor_name", "action", "status"].map((k) => (
          <select
            key={k}
            aria-label={title(k)}
            onChange={(e) => change(k, e.target.value)}
          >
            <option value="">All · {title(k)}</option>
            {[...new Set(logs.map((l) => l[k]))].map((v) => (
              <option key={v} value={v}>
                {k === "actor_name" ? v : title(v)}
              </option>
            ))}
          </select>
        ))}
      </div>
      <Events logs={rows.slice(page * 10, page * 10 + 10)} />
      <div className="pager">
        <button disabled={!page} onClick={() => setPage(page - 1)}>
          Previous
        </button>
        {page + 1} / {Math.max(1, Math.ceil(rows.length / 10))}
        <button
          disabled={(page + 1) * 10 >= rows.length}
          onClick={() => setPage(page + 1)}
        >
          Next
        </button>
      </div>
    </>
  );
}
