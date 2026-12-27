import { useState, useEffect } from "react";
import { Plus, Trash2 } from "lucide-react";
import {
  Badge,
  Name,
  Filter,
  Drawer,
  Form,
  Password,
  Value,
  title,
  date,
} from "../components/UI";
import { expiry, inputDate, days } from "../services/expiry";

export const environments = ["production", "testing", "development"];
export function Expiry({ item }) {
  const n = days(item);
  if (!item.expires_at) return "Never";
  if (item.is_expired || n <= 0) return <Badge value="expired" />;
  return (
    <span
      title={date(expiry(item.expires_at))}
      className={n <= 14 ? "soon" : ""}
    >
      {n <= 14
        ? "In " + n + (n === 1 ? " day" : " days")
        : expiry(item.expires_at).toLocaleDateString()}
    </span>
  );
}
export default function Secrets({ secrets, api, refresh, create }) {
  const [env, setEnv] = useState("");
  const [query, setQuery] = useState("");
  const [item, setItem] = useState(null);
  const [panel, setPanel] = useState(create ? "new" : "");
  const list = secrets.filter(
    (s) =>
      (!env || s.environment === env) &&
      [s.name, s.description, s.category, "#" + s.id]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase()),
  );
  const path = item ? "secrets/" + item.id + "/" : "secrets/";
  async function save(data) {
    data.expires_at = data.expires_at
      ? new Date(data.expires_at).toISOString()
      : null;
    await api(path, item ? "PUT" : "POST", data);
    refresh();
  }
  return (
    <>
      <header>
        <h1>My secrets</h1>
        <button
          className="primary"
          onClick={() => {
            setItem(null);
            setPanel("new");
          }}
        >
          <Plus />
          New secret
        </button>
      </header>
      <div className="tabs">
        {["", ...environments].map((v) => (
          <button key={v} aria-pressed={env === v} onClick={() => setEnv(v)}>
            {v ? title(v) : "All environments"}
          </button>
        ))}
      </div>
      <Filter
        placeholder="Search secrets by name, category or ID"
        value={query}
        onChange={setQuery}
      />
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Environment</th>
              <th>Expiry</th>
              <th>Version</th>
            </tr>
          </thead>
          <tbody>
            {list.map((s) => (
              <tr
                key={s.id}
                onClick={() => {
                  setItem(s);
                  setPanel("details");
                }}
              >
                <td>
                  <button className="plain">
                    <Name item={s} />
                  </button>
                </td>
                <td>
                  <Badge value={s.environment} />
                </td>
                <td>
                  <Expiry item={s} />
                </td>
                <td>v{s.current_version}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!list.length && <p>No secrets to show.</p>}
      {panel && (
        <Drawer
          title={
            panel === "details"
              ? item.name
              : panel === "edit"
                ? "Update secret"
                : "New secret"
          }
          close={() => setPanel("")}
        >
          {panel === "details" ? (
            <Details {...{ api, item, path, setPanel, refresh }} />
          ) : (
            <Form submit={save} label={item ? "Update secret" : "Save secret"}>
              <label>
                Name
                <input
                  name="name"
                  required
                  maxLength={100}
                  defaultValue={item?.name}
                />
              </label>
              <Password
                name="value"
                label={item ? "Replacement value" : "Value"}
                autoComplete="new-password"
              />
              <label>
                Category
                <select name="category" defaultValue={item?.category}>
                  {["database", "api_key", "password", "other"].map((v) => (
                    <option key={v} value={v}>
                      {title(v)}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Environment
                <select
                  name="environment"
                  defaultValue={item?.environment || env || "development"}
                >
                  {environments.map((v) => (
                    <option key={v} value={v}>
                      {title(v)}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Description
                <textarea name="description" defaultValue={item?.description} />
              </label>
              <label>
                Expiration (local time)
                <input
                  type="datetime-local"
                  name="expires_at"
                  defaultValue={inputDate(item?.expires_at)}
                />
              </label>
            </Form>
          )}
        </Drawer>
      )}
    </>
  );
}
function Details({ api, item, path, setPanel, refresh }) {
  const [versions, setVersions] = useState([]);
  const [error, setError] = useState("");
  const [version, setVersion] = useState(item.current_version);
  useEffect(() => {
    api(path + "versions/")
      .then((r) => setVersions(r.data))
      .catch((e) => setError(e.message));
  }, [api, path]);
  const current = version === item.current_version;
  return (
    <>
      <Badge value={item.environment} /> · Secret #{item.id}
      <p>{item.description}</p>
      <h3>Secret value · v{version}</h3>
      {item.is_expired ? (
        <Badge value="expired" />
      ) : (
        <Value
          key={version}
          read={async () =>
            (
              await api(
                path +
                  (current ? "" : "versions/" + version + "/") +
                  "retrieve/",
              )
            ).data.value
          }
        />
      )}
      <button className="primary wide" onClick={() => setPanel("edit")}>
        Update secret
      </button>
      <h3>Version history</h3>
      {versions.map((v) => (
        <button
          className="version"
          key={v.id}
          aria-pressed={version === v.version_number}
          onClick={() => setVersion(v.version_number)}
        >
          v{v.version_number}{" "}
          {v.version_number === item.current_version ? " · Current" : ""}
          <small>{date(v.created_at)}</small>
        </button>
      ))}
      {error && <p role="alert">{error}</p>}
      <button
        className="danger"
        onClick={async () => {
          if (confirm("Delete this secret and its history?"))
            try {
              await api(path, "DELETE");
              refresh();
            } catch (e) {
              setError(e.message);
            }
        }}
      >
        <Trash2 />
        Delete secret
      </button>
    </>
  );
}
