import { useState, useEffect, useMemo } from "react";
import {
  House,
  KeyRound,
  Layers,
  ShieldCheck,
  ScrollText,
  LogOut,
  Menu,
  RefreshCw,
} from "lucide-react";
import { client, identify } from "./services/api";
import { Brand } from "./components/UI";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Secrets from "./pages/Secrets";
import { Applications, Permissions, Audit } from "./pages/Admin";

const retrievalPath =
  "audit/?action=APPLICATION_SECRET_RETRIEVED&status=success";
const links = [
  ["Dashboard", House, Dashboard],
  ["My secrets", KeyRound, Secrets],
  ["Applications", Layers, Applications],
  ["Permissions", ShieldCheck, Permissions],
  ["Audit logs", ScrollText, Audit],
];
export default function App() {
  const [session, setSession] = useState(null);
  const [notice, setNotice] = useState("");
  async function login({ username, password }) {
    const {
      data: { token },
    } = await client()("accounts/login/", "POST", { username, password });
    const api = client(token, () => logout("Session expired. Sign in again."));
    const admin = await identify(api);
    setSession({ username, api, admin });
  }
  function logout(message = "") {
    setSession(null);
    setNotice(message);
  }
  return session ? (
    <Workspace {...session} logout={logout} />
  ) : (
    <Login login={login} notice={notice} />
  );
}

function Workspace({ username, api, admin, logout }) {
  const [page, setPage] = useState(0);
  const [open, setOpen] = useState(false);
  const [revision, setRevision] = useState(0);
  const [result, setResult] = useState(null);
  const [create, setCreate] = useState(false);
  const [signingOut, setSigningOut] = useState(false);
  const refresh = () => setRevision((v) => v + 1);
  function go(index, newItem = false) {
    setOpen(false);
    setCreate(newItem);
    setPage(index);
    refresh();
  }
  const request = useMemo(() => {
    const paths = [
      "secrets/",
      "applications/",
      "applications/permissions/",
      "audit/",
      retrievalPath,
    ];
    const indexes =
      page === 0
        ? admin
          ? [1, 2, 3, 4]
          : [0]
        : page === 3
          ? [1, 2]
          : [page - 1];
    return indexes.map((i) => paths[i]);
  }, [page, admin, revision]);
  useEffect(() => {
    let active = true;
    Promise.all(request.map((path) => api(path)))
      .then((responses) => {
        if (active)
          setResult({
            request,
            data: Object.fromEntries(
              request.map((path, i) => [path, responses[i].data]),
            ),
          });
      })
      .catch((error) => {
        if (active) setResult({ request, error });
      });
    return () => {
      active = false;
    };
  }, [request, api]);
  async function signOut() {
    setSigningOut(true);
    try {
      await api("accounts/logout/", "POST");
      logout();
    } catch {
      logout(
        "Signed out locally. Server token revocation could not be confirmed.",
      );
    }
  }
  const Page = links[page][2];
  return (
    <div className="shell">
      <div className="mobile">
        <Brand />
        <button
          className="icon"
          aria-label="Menu"
          onClick={() => setOpen(!open)}
        >
          <Menu />
        </button>
      </div>
      <aside className={open ? "open" : ""}>
        <Brand />
        <nav>
          {links.slice(0, admin ? links.length : 2).map(([name, Icon], i) => (
            <button
              key={name}
              aria-current={page === i ? "page" : undefined}
              onClick={() => go(i)}
            >
              <Icon />
              {name}
            </button>
          ))}
        </nav>
        <footer>
          <i>{username[0].toUpperCase()}</i>
          <div>
            <b>{username}</b>
            <small>{admin ? "Administrator" : "User"}</small>
          </div>
          <button
            onClick={signOut}
            disabled={signingOut}
            aria-label="Sign out"
            title="Sign out"
            className="icon"
          >
            <LogOut />
          </button>
        </footer>
      </aside>
      <main>
        {result?.request !== request ? (
          <p role="status">Loading…</p>
        ) : result.error ? (
          <div role="alert">
            {result.error.message}
            <button onClick={refresh}>
              <RefreshCw />
              Retry
            </button>
          </div>
        ) : (
          <Page
            key={revision}
            api={api}
            admin={admin}
            go={go}
            create={create}
            refresh={() => go(page)}
            secrets={result.data["secrets/"]}
            apps={result.data["applications/"]}
            permissions={result.data["applications/permissions/"]}
            logs={result.data["audit/"]}
            retrievals={result.data[retrievalPath]}
          />
        )}
      </main>
    </div>
  );
}
