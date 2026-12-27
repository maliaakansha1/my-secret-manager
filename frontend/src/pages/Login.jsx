import { useState } from "react";
import { Brand, Form, Password } from "../components/UI";
import { client } from "../services/api";

export default function Login({ login, notice }) {
  const [register, setRegister] = useState(false);
  const [message, setMessage] = useState(notice);
  async function submit(data) {
    if (!register) return login(data);
    await client()("accounts/register/", "POST", data);
    setRegister(false);
    setMessage("Account created. Sign in to open your vault.");
  }
  return (
    <div className="login">
      <section>
        <Brand />
        <svg
          className="vault"
          viewBox="0 0 420 400"
          fill="none"
          stroke="#5af1d0"
          strokeWidth="2"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <defs>
            <linearGradient id="face" x2="1" y2="1">
              <stop stopColor="#116b67" />
              <stop offset="1" stopColor="#07192d" />
            </linearGradient>
          </defs>
          <path
            d="M12 284 211 181 408 284 207 388Z"
            strokeDasharray="5 9"
            opacity=".55"
          />
          <path
            d="M49 275 213 190 370 275V295L207 375 49 295Z"
            fill="#0a353f"
          />
          <path d="M49 275 211 191 370 275 207 356Z" fill="#155154" />
          <path d="M80 101 236 27 341 79 187 156Z" fill="url(#face)" />
          <path d="M80 101 187 156V329L80 273Z" fill="#0b2d40" />
          <g transform="matrix(1 -.5 0 1 187 156)">
            <rect width="154" height="173" rx="10" fill="url(#face)" />
            <rect
              x="12"
              y="13"
              width="130"
              height="147"
              rx="9"
              fill="#092838"
            />
            <circle cx="74" cy="87" r="40" strokeWidth="7" />
            <path d="M74 49V87L42 108M74 87 106 108" strokeWidth="6" />
            <circle cx="74" cy="87" r="10" fill="#128574" strokeWidth="5" />
            <path d="M143 30V56M143 115V141" strokeWidth="9" />
          </g>
          <g transform="matrix(1 .5 0 1 50 154)">
            <rect width="88" height="97" rx="15" fill="url(#face)" />
            <path d="M31 43V32a13 13 0 0 1 26 0v11" strokeWidth="6" />
            <rect x="22" y="41" width="44" height="35" rx="6" fill="#5af1d0" />
            <path d="M44 52v12" stroke="#0b3442" strokeWidth="5" />
          </g>
        </svg>
      </section>
      <article>
        <h1>{register ? "Create account" : "Welcome back"}</h1>
        <p>
          {register
            ? "Set up your personal vault"
            : "For users and administrators"}
        </p>
        {message && <p role="status">{message}</p>}
        <Form
          key={String(register)}
          submit={submit}
          label={register ? "Create account" : "Sign in"}
        >
          <label>
            Username
            <input name="username" required autoComplete="username" />
          </label>
          {register && (
            <label>
              Email
              <input type="email" name="email" required autoComplete="email" />
            </label>
          )}
          <Password
            autoComplete={register ? "new-password" : "current-password"}
          />
        </Form>
        <button
          className="outline"
          onClick={() => {
            setMessage("");
            setRegister(!register);
          }}
        >
          {register ? "Back to sign in" : "Create account"}
        </button>
      </article>
    </div>
  );
}
