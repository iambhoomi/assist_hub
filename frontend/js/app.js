const s0 = session();
if (!s0 || !["customer", "agent", "manager"].includes(s0.role)) { logout("Please sign in again."); throw new Error("No valid session"); }
const role = s0.role;
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const LABEL = { raised: "Raised", assigned: "Assigned", in_progress: "In progress", re_assigned: "Re-assigned", stuck: "Stuck", resolved: "Resolved" };
const NAV = {
  customer: [["queue", "My tickets"], ["profile", "Profile"]],
  agent: [["dash", "Dashboard"], ["queue", "My queue"], ["copilot", "Copilot"], ["ratings", "My ratings"], ["profile", "Profile"]],
  manager: [["dash", "Dashboard"], ["queue", "Live queue"], ["agents", "Agents"], ["categories", "Categories"], ["ratings", "Ratings"], ["profile", "Profile"]],
};
const LIST = { customer: "/get_all_tickets", agent: "/get_agent_queue", manager: "/get_manager_queue" };
// every time from the server is UTC; we always show Indian time
const fmt = (t) => (t ? new Date(/Z|[+-]\d\d:\d\d$/.test(t) ? t : t + "Z").toLocaleString("en-IN", { timeZone: "Asia/Kolkata", dateStyle: "medium", timeStyle: "short" }) : "");
// each person sees their own numbering: customers their #1, agents their #1, managers the ticket id
const ref = (t) => "#" + (role === "customer" ? t.number ?? t.id : role === "agent" ? t.agent_number ?? t.id : t.id);

let me = null, tickets = new Map(), view = "queue", filter = "open", q = "", agents = [], cats = [];
let d = null, tab = "chat", msgs = [], msgErr = false, stars = 0, notes = [], unread = 0;
const copD = [], copP = [];
let copDrawer = [];
const cur = () => (d ? copDrawer : copP);

/* ---------- helpers ---------- */
function modal(html, locked) {
  const dlg = $("#dlg"); dlg.className = "paper"; dlg.innerHTML = html;
  dlg.oncancel = (e) => locked && e.preventDefault();
  if (!dlg.open) dlg.showModal();
  const c = $("#cl"); if (c) c.onclick = () => dlg.close();
  return dlg;
}
const busy = async (btn, fn) => { if (btn.disabled) return; btn.disabled = true; try { return await fn(); } finally { btn.disabled = false; } };

/* ---------- shell ---------- */
$("#burger").onclick = () => $("#shell").classList.toggle("collapsed");
if (innerWidth < 860) $("#shell").classList.add("collapsed");
function renderNav() { $("#nav").innerHTML = NAV[role].map(([k, l]) => `<button class="${k === view ? "on" : ""}" data-view="${k}">${l}</button>`).join(""); }
$("#nav").onclick = (e) => {
  const b = e.target.closest("[data-view]"); if (!b) return;
  view = b.dataset.view; if (innerWidth < 860) $("#shell").classList.add("collapsed");
  renderMain();
};
const VIEWS = { dash: rDash, queue: rQueue, agents: rAgents, categories: rCats, ratings: rRatings, copilot: rCopilot, profile: rProfile };
function renderMain() { renderNav(); VIEWS[view](); }

/* ---------- notifications ---------- */
function drawBell() { $("#bellN").textContent = unread > 9 ? "9+" : unread; $("#bellN").hidden = !unread; }
function drawNotes() {
  $("#nbox").innerHTML = `<div class="nh"><b>Notifications</b></div>` + (notes.length ? notes.map((n) =>
    `<button class="ni ${n.is_read ? "" : "new"}" data-nt="${n.ticket_id || ""}"><span>${esc(n.message)}</span><small>${fmt(n.created_at)}</small></button>`).join("")
    : `<div class="empty" style="border:0">You're all caught up.</div>`);
}
async function loadNotes() {
  try { const r = await api("/notifications"); notes = r.items; unread = r.unread; } catch { /* bell stays empty */ }
  drawBell();
}
$("#bell").onclick = (e) => {
  e.stopPropagation(); const box = $("#nbox"); box.hidden = !box.hidden;
  if (box.hidden) return;
  drawNotes();
  if (unread) { unread = 0; drawBell(); notes.forEach((n) => (n.is_read = true)); api("/notifications/read", { method: "POST" }).catch(() => {}); }
};
document.addEventListener("click", (e) => { if (!e.target.closest("#nbox")) $("#nbox").hidden = true; });
$("#nbox").onclick = (e) => { const b = e.target.closest("[data-nt]"); if (b && b.dataset.nt) { $("#nbox").hidden = true; openTicket(+b.dataset.nt); } };

/* ---------- queue ---------- */
function rQueue() {
  const all = [...tickets.values()].sort((a, b) => b.id - a.id), ql = q.toLowerCase();
  const list = all.filter((t) => (filter === "open" ? t.status !== "resolved" : filter === "resolved" ? t.status === "resolved" : true))
    .filter((t) => !ql || `${ref(t)} ${t.description} ${t.customer_name} ${t.assignee_name} ${t.category_label}`.toLowerCase().includes(ql));
  const n = (f) => all.filter(f).length;
  const staff = role !== "customer";
  const stats = ""; // the numbers live on the Dashboard
  $("#main").innerHTML = `<div class="head"><div><h2>${{ customer: "My tickets", agent: "My queue", manager: "Live queue" }[role]}</h2>
    <span class="muted">${staff ? "Updates appear the moment they happen." : "Track every request and chat with your agent."}</span></div>
    ${role === "customer" ? `<button class="btn" id="newT">+ New ticket</button>` : ""}</div>${stats}
    <div class="bar"><input id="srch" placeholder="Search tickets" aria-label="Search tickets" value="${esc(q)}">
    <div class="chips">${["open", "resolved", "all"].map((f) => `<button class="${f === filter ? "on" : ""}" data-f="${f}">${f[0].toUpperCase() + f.slice(1)}</button>`).join("")}</div></div>
    <div class="list">${list.length ? list.map(row).join("") : `<div class="empty">${role === "customer" ? "No tickets yet. Click “New ticket” and we'll take it from there." : "No tickets match right now."}</div>`}</div>`;
  if ($("#newT")) $("#newT").onclick = newTicket;
  $("#srch").oninput = (e) => { q = e.target.value; const p = e.target.selectionStart; rQueue(); const s = $("#srch"); s.focus(); s.setSelectionRange(p, p); };
}
const row = (t) => `<button class="row s-${t.status}" data-open="${t.id}"><span class="rid">${ref(t)}</span>
  <span style="min-width:0"><b>${esc(t.category_label || "General")}</b><span class="muted clip">“${esc(t.description)}”</span></span>
  <span class="rmeta">${role !== "customer" ? `<span>${esc(t.customer_name || "")}</span>` : ""}${role !== "agent" ? `<span class="muted">${t.assignee_name ? esc(t.assignee_name) : "Unassigned"}</span>` : ""}</span>
  <span class="pri ${t.priority}">${t.priority}</span><span class="pill ${t.status}">${LABEL[t.status]}</span></button>`;
$("#main").onclick = (e) => {
  const o = e.target.closest("[data-open]"), f = e.target.closest("[data-f]");
  if (o) openTicket(+o.dataset.open);
  if (f) { filter = f.dataset.f; rQueue(); }
};
async function loadTickets() {
  try { tickets = new Map((await api(LIST[role])).map((t) => [t.id, t])); } catch (e) { toast(e.message, "bad"); }
  if (view === "queue" || view === "dash") renderMain();
}

/* ---------- dashboard ---------- */
let dashTimer;
function refreshDash() { clearTimeout(dashTimer); dashTimer = setTimeout(() => { if (view === "dash") rDash(); }, 1200); }
const COLORS = { raised: "#ffd27a", assigned: "#7aa2ff", re_assigned: "#5b82e0", in_progress: "#b79bff", stuck: "#ff8f8f", resolved: "#5fd6a5" };
const dur = (h) => (h == null ? "-" : h < 1 ? Math.max(1, Math.round(h * 60)) + " min" : h < 48 ? h.toFixed(1) + " h" : (h / 24).toFixed(1) + " days");
async function rDash() {
  if (!$("#main .kpis")) $("#main").innerHTML = `<div class="head"><h2>Dashboard</h2></div><div class="empty">Loading your numbers</div>`;
  let a; try { a = await api("/analytics/summary"); } catch (e) { return toast(e.message, "bad"); }
  if (view !== "dash") return;
  const hr = Number(new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata", hour: "numeric", hour12: false })) % 24;
  const hello = hr < 12 ? "Good morning" : hr < 17 ? "Good afternoon" : "Good evening";
  const today = new Date().toLocaleDateString("en-IN", { timeZone: "Asia/Kolkata", weekday: "long", day: "numeric", month: "long" });
  const mgr = role === "manager";
  const delta = a.created_prev_week ? Math.round(((a.created_this_week - a.created_prev_week) / a.created_prev_week) * 100) : null;
  const max = Math.max(1, ...a.daily.map((x) => Math.max(x.created, x.resolved)));
  let acc = 0;
  const stops = a.total ? Object.entries(a.by_status).filter(([, v]) => v).map(([k, v]) => { const st = acc; acc += (v / a.total) * 100; return `${COLORS[k]} ${st}% ${acc}%`; }).join(",") : "#2a4a86 0 100%";
  const bars = (items) => { const m = Math.max(1, ...items.map((i) => i.count)); return items.map((c) => `<div class="hb"><span class="clip">${esc(c.name)}</span><div class="track"><div class="fill" style="width:${(c.count / m) * 100}%"></div></div><b>${c.count}</b></div>`).join("") || `<span class="muted">No data yet.</span>`; };
  const attention = [...tickets.values()].filter((t) => t.status !== "resolved" && (t.priority === "high" || t.status === "stuck")).sort((x, y) => y.id - x.id).slice(0, 5);
  $("#main").innerHTML = `<div class="head"><div><h2>${hello}, ${esc(s0.name.split(" ")[0])}</h2><span class="muted">${today} · ${mgr ? "Here's how the desk is doing." : "Here's how your queue is doing."}</span></div></div>
    <div class="kpis">
      <div class="kpi"><span>Open tickets</span><b>${a.open}</b><small>${mgr ? `${a.unassigned} waiting for an agent` : "assigned to you"}</small></div>
      <div class="kpi"><span>Resolved</span><b>${a.resolved}</b><small>${a.resolved_this_week} in the last 7 days</small></div>
      <div class="kpi"><span>New this week</span><b>${a.created_this_week}</b><small>${delta === null ? "no earlier week to compare" : `${delta >= 0 ? "▲" : "▼"} ${Math.abs(delta)}% vs last week`}</small></div>
      <div class="kpi"><span>Avg resolution</span><b>${dur(a.avg_resolution_hours)}</b><small>from raised to resolved</small></div>
      <div class="kpi"><span>Customer rating</span><b>${a.avg_rating ? a.avg_rating + " ★" : "-"}</b><small>${a.rating_count} reviews · ${a.positive_pct}% positive</small></div></div>
    <div class="dgrid"><div class="card"><div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:.5rem"><h3>Last 14 days</h3><div class="legend"><span><i class="c1"></i>Raised</span><span><i class="c2"></i>Resolved</span></div></div>
      <div class="chart">${a.daily.map((x) => `<div class="col" title="${x.date}: ${x.created} raised, ${x.resolved} resolved"><div class="pair"><i class="c1" style="height:${(x.created / max) * 100}%"></i><i class="c2" style="height:${(x.resolved / max) * 100}%"></i></div><small>${x.date.slice(8)}</small></div>`).join("")}</div></div>
      <div class="card"><h3>By status</h3><div class="donutw"><div class="donut" style="background:conic-gradient(${stops})"><span><b>${a.total}</b>tickets</span></div>
      <div class="leg2">${Object.entries(a.by_status).map(([k, v]) => `<span><i style="background:${COLORS[k]}"></i>${LABEL[k]} · <b>${v}</b></span>`).join("")}</div></div></div></div>
    <div class="grid2" style="gap:1rem;align-items:start;margin-bottom:1rem"><div class="card"><h3 style="margin-bottom:.6rem">Top categories</h3>${bars(a.by_category)}</div>
      ${mgr ? `<div class="card" style="padding:0;overflow:auto"><h3 style="padding:1.2rem 1.3rem 0">Agent workload</h3><table><tr><th>Agent</th><th>Open</th><th>Resolved</th><th>Avg time</th><th>Rating</th></tr>
        ${a.agents.map((g) => `<tr><td><b>${esc(g.name)}</b><br><span class="muted">${esc(g.team || "No team")}</span></td><td>${g.open}</td><td>${g.resolved}</td><td>${dur(g.avg_resolution_hours)}</td><td>${g.avg_rating ? g.avg_rating + " ★ (" + g.rating_count + ")" : "-"}</td></tr>`).join("") || `<tr><td colspan="5" class="muted">No agents yet.</td></tr>`}</table></div>`
      : `<div class="card"><h3 style="margin-bottom:.6rem">By priority</h3>${bars(Object.entries(a.by_priority).map(([name, count]) => ({ name: name[0].toUpperCase() + name.slice(1), count })))}</div>`}</div>
    <div class="card"><h3 style="margin-bottom:.8rem">Needs attention</h3><div class="list">${attention.length ? attention.map(row).join("") : `<div class="empty">Nothing urgent right now.</div>`}</div></div>`;
}

/* ---------- customer: new ticket ---------- */
async function newTicket() {
  try { cats = await api("/categories"); } catch (e) { return toast(e.message, "bad"); }
  const dlg = modal(`<h3 style="margin-bottom:1rem">Open a ticket</h3><form id="nf">
    <div class="field"><label for="cat">Category</label><select id="cat">${cats.map((c) => `<option>${esc(c.name)}</option>`).join("")}<option value="__other">Other…</option></select></div>
    <div id="cuf" hidden><div class="field"><label for="cu">Your category</label><input id="cu" maxlength="40" placeholder="e.g. Account access"><small>Letters only.</small></div>
    <div class="field"><label for="cn2">What kind of issue is this?</label><textarea id="cn2" style="min-height:70px" maxlength="300" placeholder="A line or two, so we can review and add this category"></textarea></div></div>
    <div class="field"><label for="desc">Describe the problem</label><textarea id="desc" placeholder="What happened, and what did you expect?"></textarea><small>At least 10 characters.</small></div>
    <div class="field"><label for="files">Attachments (up to 5 files, 5 MB each)</label><input id="files" type="file" multiple><small>Images, PDF, text, log, CSV or JSON.</small></div>
    <div class="err" id="nerr" role="alert"></div>
    <div class="acts"><button class="btn" id="sub">Send ticket</button><button type="button" class="btn ghost" id="cl">Cancel</button></div></form>`);
  $("#cat").onchange = () => { $("#cuf").hidden = $("#cat").value !== "__other"; };
  $("#nf").onsubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData(), other = $("#cat").value === "__other";
    fd.append("description", $("#desc").value); fd.append("category", other ? $("#cu").value : $("#cat").value);
    if (other) fd.append("category_note", $("#cn2").value);
    [...$("#files").files].forEach((f) => fd.append("files", f));
    $("#nerr").textContent = "";
    await busy($("#sub"), async () => {
      try { const r = await api("/raise_ticket", { method: "POST", form: fd }); dlg.close(); toast("Ticket sent. We'll notify you as soon as someone picks it up.", "ok"); await loadTickets(); openTicket(r.ticket_id); }
      catch (ex) { $("#nerr").textContent = ex.message; }
    });
  };
}

/* ---------- agent / manager: set a ticket's category ---------- */
async function categoryModal() {
  try { cats = await api("/categories"); } catch (e) { return toast(e.message, "bad"); }
  const dlg = modal(`<h3 style="margin-bottom:1rem">Set category for ${ref(d)}</h3><form id="sf">
    <div class="field"><label for="sc">Category</label><select id="sc">${cats.map((c) => `<option ${c.name === d.category_label ? "selected" : ""}>${esc(c.name)}</option>`).join("")}<option value="__new">New category…</option></select></div>
    <div id="snf" hidden><div class="field"><label for="sn">Category name</label><input id="sn" maxlength="40"><small>Letters only.</small></div>
    <div class="field"><label for="sd">Why this category?</label><textarea id="sd" style="min-height:70px" maxlength="300"></textarea>${role === "agent" ? "<small>A manager reviews it before it joins the list.</small>" : ""}</div></div>
    <div class="err" id="serr" role="alert"></div><div class="acts"><button class="btn" id="sbtn">Save</button><button type="button" class="btn ghost" id="cl">Cancel</button></div></form>`);
  $("#sc").onchange = () => { $("#snf").hidden = $("#sc").value !== "__new"; };
  $("#sf").onsubmit = async (e) => {
    e.preventDefault(); const isNew = $("#sc").value === "__new";
    await busy($("#sbtn"), async () => {
      try { const r = await api(`/tickets/${d.id}/category`, { method: "POST", json: { category: isNew ? $("#sn").value : $("#sc").value, note: isNew ? $("#sd").value : null } }); dlg.close(); toast(r.message, "ok"); await refreshDetail(); }
      catch (ex) { $("#serr").textContent = ex.message; }
    });
  };
}

/* ---------- manager pages ---------- */
async function rAgents() {
  try { agents = await api("/get_all_agents"); } catch (e) { toast(e.message, "bad"); }
  $("#main").innerHTML = `<div class="head"><div><h2>Agents</h2><span class="muted">Invite agents and see who is on the desk.</span></div></div>
    <div class="card" style="margin-bottom:1.3rem;padding:0;overflow:auto"><table><tr><th>Name</th><th>Email</th><th>Team</th><th>Phone</th></tr>
    ${agents.map((a) => `<tr><td><b>${esc(a.name)}</b></td><td>${esc(a.email)}</td><td><span class="pill">${esc(a.team || "No team")}</span></td><td>${esc(a.phone || "-")}</td></tr>`).join("") || `<tr><td colspan="4" class="muted">No agents yet. Invite the first one below.</td></tr>`}</table></div>
    <div class="card" style="max-width:660px"><h3 style="margin-bottom:.3rem">Invite an agent</h3><p class="muted" style="margin-bottom:1rem">A temporary password is emailed. They choose their own at first sign-in.</p>
    <form id="af"><div class="grid2"><div class="field"><label for="an">Full name</label><input id="an"></div><div class="field"><label for="ae">Email</label><input id="ae" type="email"></div>
    <div class="field"><label for="at">Team</label><input id="at" list="teams" placeholder="Billing"><datalist id="teams"><option>Billing</option><option>Delivery</option><option>Technical</option></datalist></div>
    <div class="field"><label for="ap">Phone (optional)</label><input id="ap"></div></div>
    <div class="err" id="aerr" role="alert"></div><button class="btn" id="asub">Send invite</button></form></div>`;
  $("#af").onsubmit = async (e) => {
    e.preventDefault(); $("#aerr").textContent = "";
    await busy($("#asub"), async () => {
      try { const r = await api("/create_agent", { method: "POST", json: { name: $("#an").value, email: $("#ae").value, team: $("#at").value, phone: $("#ap").value || null } }); toast(r.message, "ok"); rAgents(); }
      catch (ex) { $("#aerr").textContent = ex.message; }
    });
  };
}
async function rCats() {
  let sug = [];
  try { [cats, sug] = await Promise.all([api("/categories"), api("/categories/suggestions")]); } catch (e) { toast(e.message, "bad"); }
  $("#main").innerHTML = `<div class="head"><div><h2>Categories</h2><span class="muted">The list customers choose from, and new ones waiting for your approval.</span></div></div>
    <div class="grid2" style="gap:1rem;align-items:start">
    <div class="card"><h3 style="margin-bottom:1rem">Approved categories <span class="muted">(${cats.length})</span></h3>
      <div class="list" style="margin-bottom:1.2rem">${cats.map((c) => `<div class="row" style="grid-template-columns:1fr auto"><b>${esc(c.name)}</b><button class="btn danger sm" data-rm="${c.id}">Remove</button></div>`).join("") || `<div class="empty">No categories yet.</div>`}</div>
      <form id="cf" style="display:flex;gap:.6rem"><input id="cn" placeholder="New category name" maxlength="40" aria-label="New category"><button class="btn">Add</button></form><div class="err" id="cerr" style="margin-top:.5rem"></div></div>
    <div class="card"><h3 style="margin-bottom:.3rem">Suggested <span class="pill raised">${sug.length}</span></h3><p class="muted" style="margin-bottom:1rem">From customers who chose Other, and from agents. Add makes it a real category in the dropdown.</p>
      ${sug.map((x) => `<div class="sug"><b>${esc(x.name)}</b><div class="muted">${esc(x.description || "No description")}</div><div class="muted" style="font-size:.85rem">Suggested by ${esc(x.suggested_by || "someone")}</div>
        <div class="acts"><button class="btn sm" data-ap="${x.id}">Add</button><button class="btn ghost sm" data-rm="${x.id}">Dismiss</button></div></div>`).join("") || `<div class="empty">No suggestions right now.</div>`}</div></div>`;
  $("#cf").onsubmit = async (e) => { e.preventDefault(); try { await api("/categories", { method: "POST", json: { name: $("#cn").value } }); toast("Category added.", "ok"); rCats(); } catch (ex) { $("#cerr").textContent = ex.message; } };
  $("#main .grid2").onclick = async (e) => {
    const rm = e.target.closest("[data-rm]"), ap = e.target.closest("[data-ap]"), b = rm || ap;
    if (!b || b.disabled) return; b.disabled = true;
    try {
      if (ap) await api(`/categories/${ap.dataset.ap}/approve`, { method: "POST" });
      else await api(`/categories/${rm.dataset.rm}`, { method: "DELETE" });
      toast(ap ? "Added to the dropdown." : "Removed. Existing tickets keep their category.", "ok"); rCats();
    } catch (ex) { toast(ex.message, "bad"); b.disabled = false; }
  };
}
async function rRatings() {
  const mine = role === "agent";
  $("#main").innerHTML = `<div class="head"><h2>${mine ? "My ratings" : "Ratings"}</h2></div><div class="empty">Loading</div>`;
  let r; try { r = await api(mine ? "/my_ratings" : "/get_all_rating"); } catch (e) { return toast(e.message, "bad"); }
  const list = r.ratings, total = list.length, count = (n) => list.filter((x) => x.stars === n).length;
  const positive = total ? Math.round((list.filter((x) => x.stars >= 4).length / total) * 100) : 0;
  const by = {}; list.forEach((x) => { const k = x.agent_name || "Unknown"; (by[k] = by[k] || []).push(x.stars); });
  const avg = (a) => (a.reduce((s, v) => s + v, 0) / a.length).toFixed(1);
  $("#main").innerHTML = `<div class="head"><div><h2>${mine ? "My ratings" : "Ratings"}</h2><span class="muted">${mine ? "What customers said about tickets you resolved." : "What customers said once their ticket was resolved."}</span></div></div>
    <div class="stats"><div class="stat"><b>${r.average ?? "-"}</b><span class="muted">Average rating</span></div><div class="stat"><b>${total}</b><span class="muted">Total reviews</span></div><div class="stat"><b>${positive}%</b><span class="muted">Good or excellent (4-5)</span></div></div>
    <div class="grid2" style="gap:1rem;align-items:start"><div class="card"><h3 style="margin-bottom:1rem">Distribution</h3><div class="dist">${[5, 4, 3, 2, 1].map((n) => `<div class="drow"><span>${n} ★</span><div class="track"><div class="fill" style="width:${total ? (count(n) / total) * 100 : 0}%"></div></div><b>${count(n)}</b></div>`).join("")}</div>
    <p class="muted" style="margin-top:1rem">Excellent ${count(5)} · Good ${count(4)} · Okay ${count(3)} · Poor ${count(1) + count(2)}</p></div>
    ${mine ? "" : `<div class="card"><h3 style="margin-bottom:1rem">Agent performance</h3><div class="dist">${Object.entries(by).map(([k, v]) => `<div class="drow" style="grid-template-columns:1fr 90px 40px"><span class="clip">${esc(k)} <span class="muted">(${v.length})</span></span><div class="track"><div class="fill" style="width:${(avg(v) / 5) * 100}%"></div></div><b>${avg(v)}</b></div>`).join("") || `<span class="muted">No data yet.</span>`}</div></div>`}</div>
    <h3 style="margin:1.5rem 0 .8rem">Reviews</h3><div class="list">${list.map((x) => `<div class="card"><b style="color:#f5a623">${"★".repeat(x.stars)}${"☆".repeat(5 - x.stars)}</b> <span class="muted">Rated by ${esc(x.customer_name || "a customer")}${mine ? "" : " for " + esc(x.agent_name || "an agent")}</span><p>${esc(x.comments || "No comment")}</p></div>`).join("") || `<div class="empty">No reviews yet.</div>`}</div>`;
}

/* ---------- profile ---------- */
function rProfile() {
  $("#main").innerHTML = `<div class="head"><div><h2>Profile</h2><span class="muted">${esc(me.email)}</span></div></div>
    <div class="grid2" style="gap:1rem;align-items:start"><div class="card"><h3 style="margin-bottom:1rem">Your details</h3><form id="pf">
    <div class="field"><label>Name</label><input value="${esc(me.name)}" disabled></div>
    <div class="field"><label for="ph">Phone</label><input id="ph" value="${esc(me.phone || "")}" ${role === "customer" ? "" : "disabled"}></div>
    ${role === "customer" ? `<div class="field"><label for="co">City</label><input id="co" value="${esc(me.city || "")}"></div><div class="err" id="perr"></div><button class="btn">Save</button>`
      : role === "agent" ? `<div class="field"><label>Team</label><input value="${esc(me.team || "")}" disabled></div>` : ""}</form></div>
    <div class="card"><h3 style="margin-bottom:1rem">Change password</h3><form id="pw">
    <div class="field"><label for="p1">Current password</label><input id="p1" type="password" autocomplete="current-password"></div>
    <div class="field"><label for="p2">New password</label><input id="p2" type="password" autocomplete="new-password"><small>8+ characters, with upper, lower and a number.</small></div>
    <div class="err" id="werr"></div><button class="btn">Update password</button></form></div></div>`;
  if (role === "customer") $("#pf").onsubmit = async (e) => {
    e.preventDefault();
    try { me = await api("/me/profile", { method: "PUT", json: { phone: $("#ph").value || null, city: $("#co").value || null } }); toast("Profile saved.", "ok"); } catch (ex) { $("#perr").textContent = ex.message; }
  };
  $("#pw").onsubmit = async (e) => {
    e.preventDefault();
    try { await api("/change_password", { method: "POST", json: { current_password: $("#p1").value, new_password: $("#p2").value } }); toast("Password updated.", "ok"); $("#pw").reset(); $("#werr").textContent = ""; } catch (ex) { $("#werr").textContent = ex.message; }
  };
}
function forcePassword() {
  return new Promise((done) => {
    modal(`<h3>Set your new password</h3><p class="muted" style="margin:.4rem 0 1rem">Welcome to AssistHub. Replace the temporary password from your invite email to continue.</p><form id="fp">
      <div class="field"><label for="c1">Temporary password</label><input id="c1" type="password" autocomplete="current-password"></div>
      <div class="field"><label for="c2">New password</label><input id="c2" type="password" autocomplete="new-password"><small>8+ characters, with upper, lower and a number.</small></div>
      <div class="field"><label for="c3">Confirm new password</label><input id="c3" type="password" autocomplete="new-password"></div>
      <div class="err" id="ferr" role="alert"></div><button class="btn" id="fb" style="width:100%">Save and continue</button></form>`, true);
    $("#fp").onsubmit = async (e) => {
      e.preventDefault();
      if ($("#c2").value !== $("#c3").value) { $("#ferr").textContent = "The new passwords don't match."; return; }
      await busy($("#fb"), async () => {
        try { await api("/change_password", { method: "POST", json: { current_password: $("#c1").value, new_password: $("#c2").value } }); $("#dlg").close(); toast("Password updated.", "ok"); done(); }
        catch (ex) { $("#ferr").textContent = ex.message; }
      });
    };
  });
}

/* ---------- ticket drawer ---------- */
async function openTicket(id) {
  try { d = await api(`/tickets/${id}`); } catch (e) { return toast(e.message, "bad"); }
  tab = "chat"; copDrawer = []; stars = 0;
  history.replaceState(null, "", "#ticket-" + id);
  $("#drawer").innerHTML = `<div class="dtop" id="top"></div><div class="dtabs" id="dtabs"></div><div class="dbody" id="body"></div>`;
  $("#drawer").classList.add("on"); $("#veil").classList.add("on");
  renderTop(); renderTabs(); loadMsgs();
}
async function loadMsgs() {
  msgs = []; msgErr = false;
  try { msgs = await api(`/tickets/${d.id}/messages`); } catch { msgErr = true; }
  if (d && tab === "chat") renderBody();
}
function closeDrawer() { d = null; $("#drawer").classList.remove("on"); $("#veil").classList.remove("on"); history.replaceState(null, "", location.pathname); }
$("#veil").onclick = closeDrawer;
document.addEventListener("keydown", (e) => e.key === "Escape" && d && !$("#dlg").open && closeDrawer());

const opt = (arr, cur) => arr.map(([v, l]) => `<option value="${v}" ${v === cur ? "selected" : ""}>${l}</option>`).join("");
const PRI = [["low", "Low"], ["medium", "Medium"], ["high", "High"]];
function renderTop() {
  const open = d.status !== "resolved";
  let acts = "";
  if (role === "agent" && open) acts = `${["assigned", "re_assigned"].includes(d.status) ? `<button class="btn" data-act="pick">Start working</button>` : ""}
    <select id="selStatus" aria-label="Status">${opt([["in_progress", "In progress"], ["stuck", "Stuck"], ["resolved", "Resolved"]].filter(([v]) => v !== d.status))}</select><button class="btn ghost" data-act="status">Update status</button><button class="btn ghost" data-cat="1">Set category</button>`;
  else if (role === "manager" && open) acts = `<button class="btn" data-pick="${d.assigned_to ? "reassign" : "assign"}">${d.assigned_to ? "Re-assign" : "Assign agent"}</button>
    ${d.assigned_to ? `<button class="btn ghost" data-act="unassign">Unassign</button>` : ""}
    <select id="selPri" aria-label="Priority">${opt(PRI, d.priority)}</select><button class="btn ghost" data-act="escalate">Set priority</button><button class="btn ghost" data-cat="1">Set category</button>`;
  let rate = "";
  if (role === "customer" && !open) rate = d.rating ? `<div class="lbl">Your rating</div><span style="color:#f5a623">${"★".repeat(d.rating.stars)}${"☆".repeat(5 - d.rating.stars)}</span> <span class="muted">${esc(d.rating.comments || "")}</span>`
    : `<div class="lbl">How did we do?</div><div class="stars" id="stars">${[1, 2, 3, 4, 5].map((n) => `<button data-star="${n}" aria-label="${n} stars">★</button>`).join("")}</div>
      <textarea id="rc" style="min-height:60px" placeholder="Tell us more (optional)"></textarea><div class="acts"><button class="btn" data-act="rate">Send rating</button></div>`;
  const who = role === "customer" ? `Agent: <b>${esc(d.assignee_name || "Not assigned yet")}</b>${d.assignee_team ? ` · ${esc(d.assignee_team)}` : ""}`
    : `Customer: <b>${esc(d.customer_name || "")}</b>${d.customer_email ? ` · ${esc(d.customer_email)}` : ""}`;
  $("#top").innerHTML = `<h3>Ticket ${ref(d)} <span class="pill ${d.status}">${LABEL[d.status]}</span><span class="pri ${d.priority}">${d.priority}</span>
    <button class="btn ghost sm" style="margin-left:auto" id="x">Close</button></h3>
    <div class="kv"><span>${who}</span>${role !== "customer" ? `<span>Agent: <b>${esc(d.assignee_name || "Not assigned")}</b></span>` : ""}</div>
    <div class="lbl">Issue</div><b>${esc(d.category_label || "General")}</b> ${d.category_pending ? `<span class="pill raised">Awaiting manager approval</span>` : ""}${d.category_note ? `<div class="muted">${esc(d.category_note)}</div>` : ""}
    <div class="lbl">What the customer said</div><div class="quote">${esc(d.description)}</div>
    ${d.attachments.length ? `<div class="lbl">Attachments</div><div class="acts" style="margin-top:0">${d.attachments.map((a) => `<button class="btn ghost sm" data-file="${a.id}">📎 ${esc(a.filename)}</button>`).join("")}</div>` : ""}
    <div class="acts">${acts}</div>${rate}`;
  $("#x").onclick = closeDrawer; renderComposer();
}
$("#drawer").onclick = async (e) => {
  const g = (s) => e.target.closest(s);
  if (g("[data-tab]")) { tab = g("[data-tab]").dataset.tab; renderTabs(); renderBody(); }
  if (g("[data-star]")) { stars = +g("[data-star]").dataset.star; document.querySelectorAll("#stars button").forEach((b) => b.classList.toggle("on", +b.dataset.star <= stars)); }
  if (g("[data-file]")) { try { const r = await api(`/attachments/${g("[data-file]").dataset.file}`); window.open(r.url, "_blank", "noopener"); } catch (ex) { toast(ex.message, "bad"); } }
  if (g("[data-act]")) act(g("[data-act]").dataset.act, g("[data-act]"));
  if (g("[data-pick]")) pickAgent(g("[data-pick]").dataset.pick);
  if (g("[data-cat]")) categoryModal();
  if (g("[data-use]")) { tab = "chat"; renderTabs(); renderBody(); $("#ci").value = copDrawer[+g("[data-use]").dataset.use].content; $("#ci").focus(); }
  if (g("[data-q]")) askCopilot(g("[data-q]").dataset.q);
  if (g("#retry")) loadMsgs();
};
async function act(name, el) {
  const v = (s) => $(s, $("#top")).value, id = d.id;
  const calls = {
    pick: () => api(`/pick_a_ticket_from_queue/${id}`, { method: "POST" }),
    status: () => api(`/change_status/${id}?status=${v("#selStatus")}`, { method: "POST" }),
    escalate: () => api(`/escalate/${id}?priority=${v("#selPri")}`, { method: "POST" }),
    unassign: () => api(`/unassign_agent?ticket_id=${id}`, { method: "POST" }),
    rate: () => stars ? api(`/add_rating/${id}`, { method: "POST", json: { stars, comment: $("#rc").value } }) : Promise.reject(new Error("Pick a star rating first.")),
  };
  await busy(el, async () => { try { const r = await calls[name](); toast(r.message || "Done", "ok"); await refreshDetail(); } catch (e) { toast(e.message, "bad"); } });
}
function pickAgent(kind) {
  const list = agents.filter((a) => a.id !== d.assigned_to);
  modal(`<h3 style="margin-bottom:1rem">${kind === "assign" ? "Assign" : "Re-assign"} ticket ${ref(d)}</h3>
    <div class="field"><label for="aq">Search by name, email or team</label><input id="aq" autocomplete="off"></div><div class="alist" id="al"></div><div class="acts"><button class="btn ghost" id="cl">Cancel</button></div>`);
  const draw = () => {
    const s = $("#aq").value.toLowerCase();
    $("#al").innerHTML = list.filter((a) => `${a.name} ${a.email} ${a.team || ""}`.toLowerCase().includes(s))
      .map((a) => `<button class="arow" data-aid="${a.id}"><b>${esc(a.name)}</b><span class="muted">${esc(a.email)} · ${esc(a.team || "No team")}</span></button>`).join("") || `<div class="empty">No matching agent.</div>`;
  };
  draw(); $("#aq").oninput = draw; $("#aq").focus();
  $("#al").onclick = async (e) => {
    const b = e.target.closest("[data-aid]"); if (!b || b.disabled) return; b.disabled = true;
    const path = kind === "assign" ? "assign_agent" : "re_assign_agent";
    try { const r = await api(`/${path}?agent_id=${b.dataset.aid}&ticket_id=${d.id}`, { method: "POST" }); $("#dlg").close(); toast(r.message, "ok"); await refreshDetail(); }
    catch (ex) { toast(ex.message, "bad"); b.disabled = false; }
  };
}
async function refreshDetail() {
  if (!d) return;
  try { d = await api(`/tickets/${d.id}`); const { attachments, rating, ...t } = d; tickets.set(t.id, t); renderTop(); if (view === "queue") rQueue(); if (tab === "history") renderBody(); }
  catch { closeDrawer(); toast("This ticket is no longer in your queue."); loadTickets(); }
}

/* ---------- drawer tabs ---------- */
function renderTabs() {
  const t = [["chat", "Conversation"], ["history", "Timeline"], ...(role === "agent" ? [["copilot", "Copilot"]] : [])];
  $("#dtabs").innerHTML = t.map(([k, l]) => `<button class="${k === tab ? "on" : ""}" data-tab="${k}">${l}</button>`).join("");
}
async function renderBody() {
  const b = $("#body"); if (!b || !d) return;
  if (tab === "chat") { b.innerHTML = `<div class="msgs" id="msgs"></div><div id="composer"></div>`; drawMsgs(); renderComposer(); }
  else if (tab === "history") {
    b.innerHTML = `<div class="tl" id="tl"><span class="muted">Loading</span></div>`;
    try { const h = await api(`/get_ticket_history/${d.id}`); $("#tl").innerHTML = h.slice().reverse().map((x) => `<div><b>${esc(x.action_performed)}</b><br><span class="muted">${fmt(x.created_at)}${x.agent_name ? " · " + esc(x.agent_name) : ""}</span></div>`).join("") || `<span class="muted">No activity yet.</span>`; }
    catch { $("#tl").innerHTML = `<div class="empty">Couldn't load the timeline. Close and reopen the ticket to retry.</div>`; }
  } else { b.innerHTML = copHTML(true); bindCop(); drawCop(); }
}
function drawMsgs() {
  const el = $("#msgs"); if (!el) return;
  if (msgErr) { el.innerHTML = `<div class="empty">We couldn't load this conversation.<br><button class="btn ghost sm" id="retry" style="margin-top:.6rem">Try again</button></div>`; return; }
  el.innerHTML = msgs.length ? msgs.map((m) => `<div class="msg ${m.sender_id === s0.user_id ? "me" : ""}"><small>${esc(m.sender_name)} · ${fmt(m.created_at)}</small>${esc(m.message)}</div>`).join("") : `<div class="empty">No messages yet. Say hello.</div>`;
  el.scrollTop = el.scrollHeight;
}
function appendMsg(m) { if (msgs.some((x) => x.id === m.id)) return; msgs.push(m); if (tab === "chat") drawMsgs(); }
function renderComposer() {
  const c = $("#composer"); if (!c || !d) return;
  if (!(role !== "manager" && d.status !== "resolved" && d.assigned_to)) {
    c.innerHTML = `<div class="note">${role === "manager" ? "Managers can read this conversation. Replies come from the customer and the assigned agent." : d.status === "resolved" ? "This ticket is resolved. Raise a new ticket if the problem is back." : "No agent is on this ticket yet. You can chat as soon as one is assigned."}</div>`; return;
  }
  if ($("#ci")) return;
  c.innerHTML = `<form class="composer" id="mf"><textarea id="ci" placeholder="Write a message" aria-label="Message"></textarea><button class="btn">Send</button></form>`;
  $("#mf").onsubmit = async (e) => {
    e.preventDefault(); const text = $("#ci").value.trim(); if (!text) return;
    await busy($("#mf button"), async () => { try { appendMsg(await api(`/tickets/${d.id}/messages`, { method: "POST", json: { text } })); $("#ci").value = ""; } catch (ex) { toast(ex.message, "bad"); } });
  };
  $("#ci").onkeydown = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("#mf").requestSubmit(); } };
}

/* ---------- copilot (agent page and ticket tab share this) ---------- */
const cpRoot = () => (d ? $("#drawer") : $("#main"));
function copHTML(inTicket) {
  const prompts = inTicket ? ["What's this customer's history and what else do they have open?", "Draft a reply explaining the fix", "Mark this ticket in progress", "Resolve this ticket"] : [];
  return `<div class="msgs" id="cmsgs"></div>${prompts.length ? `<div class="quick">${prompts.map((x) => `<button class="btn ghost sm" data-q="${esc(x)}">${esc(x)}</button>`).join("")}</div>` : ""}
    <form class="composer" id="cf"><textarea id="cin" placeholder="${inTicket ? "Ask about this ticket, change its status or draft a reply" : "Try: show the history for priya@example.com"}"></textarea><button class="btn">Send</button></form>`;
}
function bindCop() { $("#cf", cpRoot()).onsubmit = (e) => { e.preventDefault(); askCopilot($("#cin", cpRoot()).value); }; }
function rCopilot() {
  $("#main").innerHTML = `<div class="head"><div><h2>Copilot</h2><span class="muted">Look up a customer by name or email, or ask about a ticket. It only acts on tickets assigned to you, and only as you could by hand.</span></div></div>
    <div class="card paper" style="padding:0;display:flex;flex-direction:column;height:calc(100vh - 230px);min-height:420px;overflow:hidden">${copHTML(false)}</div>`;
  bindCop(); drawCop();
}
function drawCop() {
  const el = $("#cmsgs", cpRoot()); if (!el) return;
  const list = cur();
  el.innerHTML = list.length ? list.map((m, i) => `<div class="msg ${m.role === "user" ? "me" : ""}">${esc(m.content).replace(/\n/g, "<br>")}${(m.actions || []).map((a) => `<span class="acchip ${a.ok ? "" : "bad"}">${esc(a.summary)}</span>`).join("")}${m.draft && d ? `<br><button class="use" data-use="${i}">Use as reply</button>` : ""}</div>`).join("")
    : `<div class="empty">Ask in plain language. I can pull a customer's history, change the status of your tickets and draft replies for you to review.</div>`;
  el.scrollTop = el.scrollHeight;
}
async function askCopilot(text) {
  text = (text || "").trim(); if (!text) return;
  const list = cur(), history = list.slice(-10).map(({ role, content }) => ({ role, content }));
  list.push({ role: "user", content: text }); drawCop(); const inp = $("#cin", cpRoot()); if (inp) inp.value = "";
  try {
    const r = await api("/call_copilot", { method: "POST", json: { message: text, ticket_id: d ? d.id : null, history } });
    list.push({ role: "assistant", content: r.reply, actions: r.actions, draft: /draft|reply|write/i.test(text) }); drawCop();
    if (r.actions.length) { if (d) refreshDetail(); else loadTickets(); }
  } catch (e) { list.push({ role: "assistant", content: e.message }); drawCop(); }
}

/* ---------- live updates ---------- */
function onEvent(m) {
  if (m.type === "notification") {
    notes.unshift(m.notification); unread++; drawBell(); toast(m.notification.message, "ok");
    if (!$("#nbox").hidden) drawNotes(); return;
  }
  if (m.type === "ticket_removed") {
    tickets.delete(m.ticket_id);
    if (d && d.id === m.ticket_id) { closeDrawer(); toast(`Ticket #${m.ticket_id} was moved to another agent.`); }
  } else if (m.ticket) {
    tickets.set(m.ticket.id, m.ticket);
    if (d && d.id === m.ticket.id) { Object.assign(d, m.ticket); renderTop(); if (tab === "history") renderBody(); }
  } else if (m.type === "message") {
    if (d && d.id === m.ticket_id) appendMsg(m.message);
  }
  if (view === "queue") rQueue(); else if (view === "dash") refreshDash();
}

(async function init() {
  $("#uname").textContent = s0.name; $("#av").textContent = s0.name[0].toUpperCase();
  $("#urole").textContent = { customer: "Customer", agent: "Support agent", manager: "Support manager" }[role];
  try { me = await api("/me"); } catch { return; }
  view = role === "customer" ? "queue" : "dash";
  renderNav();
  if (me.must_change_password) await forcePassword();
  if (role !== "customer") { try { agents = await api("/get_all_agents"); } catch { /* loaded when needed */ } }
  await Promise.all([loadTickets(), loadNotes()]);
  connectSocket(onEvent, (on) => { $("#live").className = "live" + (on ? " on" : ""); $("#live span").textContent = on ? "Live" : "Reconnecting"; });
  const h = location.hash.match(/^#ticket-(\d+)$/); if (h) openTicket(+h[1]);
})();