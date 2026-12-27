import {
  Plus,
  Server,
  KeyRound,
  CalendarClock,
  CalendarX,
  ShieldCheck,
  Users,
  Ban,
} from "lucide-react";
import { Badge, Name, date, title } from "../components/UI";
import { Expiry, environments } from "./Secrets";
import { days, expiry } from "../services/expiry";
import { Events } from "./Admin";

function Stats({ items }) {
  return (
    <div className="stats">
      {items.map(([label, n, Icon, color]) => (
        <section key={label}>
          <i className={color}>
            <Icon />
          </i>
          <div>
            {label}
            <strong>{n}</strong>
          </div>
        </section>
      ))}
    </div>
  );
}
function Card({ name, children, view }) {
  return (
    <section>
      <header>
        <h2>{name}</h2>
        {view && (
          <button className="link" onClick={view}>
            View all →
          </button>
        )}
      </header>
      {children}
    </section>
  );
}
export default function Dashboard(props) {
  return props.admin ? (
    <AdminDashboard {...props} />
  ) : (
    <PersonalDashboard {...props} />
  );
}
function PersonalDashboard({ secrets, go }) {
  const upcoming = secrets
    .filter((s) => !s.is_expired && days(s) <= 14)
    .sort((a, b) => expiry(a.expires_at) - expiry(b.expires_at));
  const recent = [...secrets].sort(
    (a, b) => new Date(b.updated_at) - new Date(a.updated_at),
  );
  const counts = environments.map(
    (v) => secrets.filter((s) => s.environment === v).length,
  );
  const first = (100 * counts[0]) / secrets.length;
  const second = (100 * (counts[0] + counts[1])) / secrets.length;
  function rows(items, soon) {
    return items.length ? (
      <div className="scroll">
        <table>
          <tbody>
            {items.slice(0, 5).map((s) => (
              <tr key={s.id}>
                <td>
                  <Name item={s} />
                </td>
                <td>
                  <Badge value={s.environment} />
                </td>
                <td>{soon ? <Expiry item={s} /> : date(s.updated_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    ) : (
      <p>
        {soon
          ? "No secrets expire in the next 14 days."
          : "Create your first secret to get started."}
      </p>
    );
  }
  return (
    <>
      <header>
        <h1>My dashboard</h1>
        <button className="primary" onClick={() => go(1, true)}>
          <Plus />
          New secret
        </button>
      </header>
      <Stats
        items={[
          ["My secrets", secrets.length, KeyRound],
          ["Expiring in 14 days", upcoming.length, CalendarClock, "amber"],
          [
            "Expired",
            secrets.filter((s) => s.is_expired).length,
            CalendarX,
            "pink",
          ],
        ]}
      />
      <div className="grid">
        <Card name="Upcoming expirations" view={() => go(1)}>
          {rows(upcoming, true)}
        </Card>
        <Card name="By environment">
          <div className="breakdown">
            <div
              className="ring"
              style={{
                background: secrets.length
                  ? "conic-gradient(#078673 0 " +
                    first +
                    "%,#76adfa " +
                    first +
                    "% " +
                    second +
                    "%,#ba91fa " +
                    second +
                    "%)"
                  : "#e7edf4",
              }}
            >
              <strong>
                {secrets.length}
                <small>Secrets</small>
              </strong>
            </div>
            <div>
              {environments.map((e, i) => (
                <p key={e}>
                  <span className={"dot " + e} />
                  {title(e)} <b>{counts[i]}</b>
                </p>
              ))}
            </div>
          </div>
        </Card>
      </div>
      <Card name="Recently updated secrets" view={() => go(1)}>
        {rows(recent)}
      </Card>
    </>
  );
}

function AdminDashboard({ apps, permissions, logs, retrievals, go, refresh }) {
  const week = Array.from({ length: 7 }, (_, i) => {
    const d = new Date();
    d.setDate(d.getDate() + i - 6);
    const n = retrievals.filter(
      (l) =>
        l.action === "APPLICATION_SECRET_RETRIEVED" &&
        l.status === "success" &&
        new Date(l.created_at).toDateString() === d.toDateString(),
    ).length;
    return {
      label: d.toLocaleDateString(undefined, {
        month: "short",
        day: "numeric",
      }),
      n,
    };
  });
  const max = Math.max(1, ...week.map((d) => d.n));
  return (
    <>
      <header>
        <h1>
          Dashboard <Badge value="administrator" />
        </h1>
        <button className="primary" onClick={() => go(2, true)}>
          <Plus />
          Register application
        </button>
      </header>
      <Stats
        items={[
          ["Applications", apps.length, Server],
          [
            "Active",
            apps.filter((a) => a.is_active).length,
            ShieldCheck,
            "green",
          ],
          ["Permissions", permissions.length, Users, "api_key"],
          [
            "Recent denials",
            logs.filter((l) => l.status === "denied").length,
            Ban,
            "amber",
          ],
        ]}
      />
      <div className="grid">
        <Card name="Application retrievals">
          <small>
            Last 7 days · Up to 100 successful application API calls
          </small>
          {week.every((d) => d.n === 0) ? (
            <div className="note">
              <strong>
                No successful application retrievals in the last 7 days.
              </strong>
              <p>
                This chart counts secrets fetched through the application API.
                Revealing a value in My secrets or granting access does not
                count.
              </p>
            </div>
          ) : (
            <div className="bars">
              {week.map((d) => (
                <div key={d.label}>
                  {d.n}
                  <div style={{ height: (d.n / max) * 145 }} />
                  <small>{d.label}</small>
                </div>
              ))}
            </div>
          )}
          <button className="link" onClick={refresh}>
            Refresh dashboard
          </button>
        </Card>
        <Card name="Application status" view={() => go(2)}>
          {apps.slice(0, 6).map((a) => (
            <div className="line" key={a.id}>
              <Server />
              {a.name}
              <Badge value={a.is_active ? "active" : "inactive"} />
            </div>
          ))}
          {!apps.length && <p>No applications registered.</p>}
        </Card>
      </div>
      <Card name="Recent audit events" view={() => go(4)}>
        <Events logs={logs.slice(0, 5)} />
      </Card>
    </>
  );
}
