// Change this if your backend runs somewhere else.
const API = "https://assist-hub-backend.onrender.com";

document.documentElement.dataset.theme = localStorage.getItem("fl_theme") || "dark";
function toggleTheme() {
  const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = t;
  localStorage.setItem("fl_theme", t);
}

const session = () => JSON.parse(localStorage.getItem("fl_session") || "null");
const saveSession = (d) =>
  localStorage.setItem("fl_session", JSON.stringify({ token: d.access_token, role: d.role, user_id: d.user_id, name: d.name }));

function logout(msg) {
  localStorage.removeItem("fl_session");
  if (msg) sessionStorage.setItem("fl_msg", msg);
  location.replace("index.html");
}

function errText(data, status) {
  const d = data && data.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d)) return d.map((e) => (e.msg || "").replace("Value error, ", "")).join(". ");
  return status >= 500 ? "Something went wrong on our side. Please try again." : "Request failed.";
}

async function api(path, o = {}) {
  const headers = {};
  const s = session();
  if (s) headers.Authorization = "Bearer " + s.token;
  let body;
  if (o.json) { headers["Content-Type"] = "application/json"; body = JSON.stringify(o.json); }
  else if (o.form) body = o.form;
  let r;
  try { r = await fetch(API + path, { method: o.method || "GET", headers, body }); }
  catch { throw new Error("Can't reach the server. Check that the backend is running."); }
  const data = await r.json().catch(() => null);
  if (r.status === 401 && !o.noAuth) { logout("Your session expired. Please sign in again."); throw new Error("Session expired"); }
  if (!r.ok) throw new Error(errText(data, r.status));
  return data;
}

function toast(msg, kind = "") {
  if ([...document.querySelectorAll(".toast")].some((t) => t.textContent === msg)) return; // no repeats
  const el = document.createElement("div");
  el.className = "toast " + kind;
  el.textContent = msg;
  document.getElementById("toasts").appendChild(el);
  setTimeout(() => el.remove(), 4500);
}

window.addEventListener("unhandledrejection", (e) => console.error(e.reason)); // keep users free of raw errors

function connectSocket(onEvent, onState) {
  let ws, tries = 0;
  const open = () => {
    ws = new WebSocket(API.replace(/^http/, "ws") + "/ws");
    ws.onopen = () => ws.send(JSON.stringify({ token: session().token }));
    ws.onmessage = (e) => {
      if (e.data === "pong") return;
      const m = JSON.parse(e.data);
      if (m.type === "ready") { tries = 0; onState(true); return; }
      onEvent(m);
    };
    ws.onclose = (ev) => {
      onState(false);
      if (ev.code === 4401) return logout("Please sign in again.");
      setTimeout(open, Math.min(1000 * 2 ** tries++, 15000));
    };
  };
  open();
  setInterval(() => ws.readyState === 1 && ws.send("ping"), 25000);
}