import { useState } from "react";
import { api, setToken } from "../api";

export default function Account({ user, setUser }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [adminMsg, setAdminMsg] = useState("");

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const tok = await api.login(email, password);
      setToken(tok.access_token);
      setUser(await api.me());
      setPassword("");
    } catch (err) {
      setToken(null);
      setError(err.status === 401 ? "Email or password is wrong." : err.message);
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    setToken(null);
    setUser(null);
    setAdminMsg("");
  }

  async function checkAdmin() {
    try {
      setAdminMsg((await api.adminCheck()).message);
    } catch (err) {
      setAdminMsg(err.message);
    }
  }

  if (user) {
    return (
      <section className="screen">
        <h1>{user.full_name}</h1>
        <p className="lede">{user.email} · {user.role === "admin" ? "Administrator" : "Member"}</p>
        {user.role === "admin" && (
          <>
            <button className="btn" onClick={checkAdmin}>Check admin access</button>
            {adminMsg && <p className="note ok" role="status">{adminMsg}</p>}
          </>
        )}
        <button className="btn ghost" onClick={signOut}>Sign out</button>
      </section>
    );
  }

  return (
    <section className="screen">
      <h1>Sign in</h1>
      <p className="lede">Only needed for staff. Finding rooms and getting directions works without an account.</p>
      <form className="stack" onSubmit={submit}>
        <label>Email<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="username" required /></label>
        <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required /></label>
        <button className="btn primary" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      </form>
      {error && <p className="note error" role="alert">{error}</p>}
    </section>
  );
}
