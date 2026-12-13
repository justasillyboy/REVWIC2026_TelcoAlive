/* TelcoAlive dashboard: replays one simulated outage (data/scene.json). Deterministic: window.TA.setT(h). */
"use strict";
const OPC = {Viettel: "#f2566d", VNPT: "#3d95f2", MobiFone: "#21b981"};
const M = {OFF: 0, COV: 1, NES: 2, FULL: 3, RELAY: 4};
const fmt = n => Math.round(n).toLocaleString("vi-VN");
const pct = (x, d = 1) => (x * 100).toFixed(d).replace(".", ",") + "%";
const $ = id => document.getElementById(id);
const DPR = 2;
let D, terrain, K = 0, view = "ops", sel = null, cellsOf = [], cellSites = [], kids = [], clusters = [];

function params() { return Object.fromEntries(new URLSearchParams(location.search)); }

async function load() {
  D = await (await fetch("data/scene.json")).json();
  terrain = new Image(); terrain.src = "data/terrain.png"; await terrain.decode();
  const n = D.sites.length;
  kids = Array.from({length: n}, () => []);
  D.sites.forEach((s, i) => { if (s.parent >= 0) kids[s.parent].push(i); s.idx = i; s.name = `${s.op}-${String(i).padStart(3, "0")}`; });
  cellsOf = D.sites.map(s => s.cells);
  cellSites = D.cells.pop.map(() => []);
  cellsOf.forEach((cs, i) => cs.forEach(j => cellSites[j].push(i)));
  const cl = new Map();
  D.cells.cluster.forEach((c, j) => { if (!D.cells.base[j]) return; if (!cl.has(c)) cl.set(c, []); cl.get(c).push(j); });
  clusters = [...cl.entries()].map(([id, cells]) => ({id, cells, pop: cells.reduce((a, j) => a + D.cells.pop[j], 0)}))
    .filter(c => c.pop > 300).sort((a, b) => b.pop - a.pop);
  clusters.forEach((c, r) => c.label = `Cụm dân cư #${String(r + 1).padStart(2, "0")}`);
  $("scenSub").textContent = `${D.meta.region} · kịch bản #${D.meta.seed} · truyền dẫn viba theo cây`;
  $("mapTag").innerHTML = `<b style="color:#e6edf7">Bản sao số Bảo Yên</b> · địa hình Copernicus DEM 30 m · dân số WorldPop 2020 · ` +
    `130 trạm tổng hợp của 3 nhà mạng · ${fmt(D.meta.baseline_pop)} dân trong vùng phủ`;
  setupCanvas($("map"), 884, 758); setupCanvas($("timeline"), 1876, 172);
  document.querySelectorAll(".tabs button").forEach(b => b.onclick = () => setView(b.dataset.view));
  $("map").onclick = e => {
    const r = $("map").getBoundingClientRect(), z = r.width / 884, x = (e.clientX - r.left) / z, y = (e.clientY - r.top) / z;
    let best = null, bd = 1e9;
    D.sites.forEach(s => { const [sx, sy] = proj(s.lon, s.lat); const d = (sx - x) ** 2 + (sy - y) ** 2; if (d < bd) { bd = d; best = s; } });
    if (bd < 400) { sel = best.idx; setView("site"); }
  };
  const p = params();
  if (p.view) view = p.view;
  if (p.site) sel = D.sites.findIndex(s => s.name === p.site || s.id === p.site);
  setView(view, false);
  setT(p.t ? parseFloat(p.t) : 0);
  if (p.play) play(parseFloat(p.speed || "2"));
}

function setupCanvas(c, w, h) { c.width = w * DPR; c.height = h * DPR; c.style.width = w + "px"; c.style.height = h + "px"; c.getContext("2d").setTransform(DPR, 0, 0, DPR, 0, 0); }

// map projection: terrain image fitted by height, centred
function imgRect() { const h = 758, w = h * D.meta.terrain.w / D.meta.terrain.h; return {x: (884 - w) / 2, y: 0, w, h}; }
function proj(lon, lat) {
  const [lo0, la0, lo1, la1] = D.meta.bbox, r = imgRect();
  return [r.x + (lon - lo0) / (lo1 - lo0) * r.w, r.y + (la1 - lat) / (la1 - la0) * r.h];
}

// ---------- state at step k ----------
function stepState(k) {
  const modes = D.v3.modes[k], serving = D.v3.serving[k], soc = D.v3.soc[k];
  const n = D.sites.length, nc = D.cells.pop.length;
  const covered = new Uint8Array(nc), coverers = new Uint16Array(nc);
  for (let i = 0; i < n; i++) if (serving[i] && modes[i] !== M.RELAY) for (const j of cellsOf[i]) { covered[j] = 1; coverers[j]++; }
  const floor = D.meta.floor_wh;
  const usable = soc.map(x => Math.max(x - floor, 0));
  const draw = D.sites.map((s, i) => modes[i] === M.COV ? s.w_cov : modes[i] === M.RELAY ? D.meta.relay_w : 0);
  const powered = D.sites.map((s, i) => modes[i] === M.FULL);
  const life = D.sites.map((s, i) => powered[i] ? Infinity : draw[i] > 0 ? usable[i] / draw[i] : Infinity);
  const effLife = D.sites.map((s, i) => { let L = life[i], j = s.parent; while (j >= 0) { L = Math.min(L, life[j]); j = D.sites[j].parent; } return L; });
  return {k, modes, serving, soc, usable, covered, coverers, draw, powered, life, effLife};
}

function setT(h) {
  K = Math.max(0, Math.min(D.meta.steps - 1, Math.round(h / D.meta.dt_h)));
  render();
}
function setView(v, rerender = true) {
  view = v;
  document.querySelectorAll(".tabs button").forEach(b => b.classList.toggle("on", b.dataset.view === v));
  if (rerender && D) render();
}
function setSite(name) { sel = D.sites.findIndex(s => s.name === name || s.id === name); render(); }
let timer = null;
function play(speed = 2) { // speed: simulated hours per real second
  clearInterval(timer); let h = K * D.meta.dt_h;
  timer = setInterval(() => { h += speed / 30; if (h >= 72) { clearInterval(timer); h = 71.75; } setT(h); }, 1000 / 30);
}

function render() {
  const S = stepState(K);
  const h = K * D.meta.dt_h;
  $("clock").textContent = `${String(Math.floor(h)).padStart(2, "0")}:${String(Math.round((h % 1) * 60)).padStart(2, "0")}`;
  drawMap(S); kpis(S); drawTimeline();
  if (view === "ops") opsView(S); else if (view === "commune") communeView(S); else if (view === "backup") backupView(); else siteView(S);
}

// ---------- KPIs ----------
function kpis(S) {
  const b = D.meta.baseline_pop, c = D.v3.conn[S.k];
  $("kConn").textContent = pct(c / b); $("kConnSub").textContent = `${fmt(c)} / ${fmt(b)} người`;
  let a = 0, z = 0; for (let i = 0; i <= S.k; i++) { a += D.v3.conn[i]; z += D.b2.conn[i]; }
  const d = a / Math.max(z, 1) - 1;
  $("kVs").textContent = (d >= 0 ? "+" : "") + pct(d); $("kVs").className = d >= 0 ? "up" : "down";
  $("kVsSub").textContent = "dân-giờ cộng dồn, cùng kịch bản";
  let on = 0, rl = 0, off = 0, gr = 0;
  S.modes.forEach((m, i) => { if (m === M.FULL) gr++; else if (m === M.COV) on++; else if (m === M.RELAY) rl++; else off++; });
  $("kSites").textContent = `${on} · ${rl} · ${off}`; $("kSitesSub").textContent = `${gr} trạm đã có điện lưới / máy phát`;
  const e = S.usable.reduce((x, y) => x + y, 0) / 1000, e0 = D.v3.soc[0].reduce((x, y) => x + Math.max(y - D.meta.floor_wh, 0), 0) / 1000;
  $("kEnergy").textContent = `${fmt(e)} kWh`; $("kEnergySub").textContent = `${pct(e / e0, 0)} so với lúc mất điện`;
}

// ---------- map ----------
function hexPath(g, x, y, r) { g.beginPath(); for (let a = 0; a < 6; a++) { const t = Math.PI / 3 * a; g.lineTo(x + r * Math.cos(t), y + r * Math.sin(t)); } g.closePath(); }
function drawMap(S) {
  const g = $("map").getContext("2d"), r = imgRect();
  g.fillStyle = "#070d18"; g.fillRect(0, 0, 884, 758);
  g.globalAlpha = 0.85; g.drawImage(terrain, r.x, r.y, r.w, r.h); g.globalAlpha = 1;
  g.fillStyle = "rgba(7,13,24,0.25)"; g.fillRect(0, 0, 884, 758);
  // backhaul links
  D.sites.forEach((s, i) => {
    if (s.parent < 0) return;
    const p = D.sites[s.parent], [x1, y1] = proj(s.lon, s.lat), [x2, y2] = proj(p.lon, p.lat);
    const live = S.serving[i] && S.serving[s.parent];
    g.strokeStyle = live ? OPC[s.op] : "rgba(140,155,180,0.18)"; g.globalAlpha = live ? 0.75 : 1;
    g.lineWidth = live ? 1.4 : 0.8; g.setLineDash(live ? [] : [3, 3]);
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
  });
  g.setLineDash([]); g.globalAlpha = 1;
  // people
  const LL = D.cells.lonlat, P = D.cells.pop;
  for (let j = 0; j < P.length; j++) {
    if (!D.cells.base[j]) continue;
    const [x, y] = proj(LL[j][0], LL[j][1]), s = 1.6 + Math.min(Math.sqrt(P[j]) / 5, 3.2);
    if (S.covered[j]) { g.fillStyle = "rgba(255,194,74,0.95)"; g.shadowColor = "#ffc24a"; g.shadowBlur = 8; }
    else { g.fillStyle = "rgba(214,64,80,0.85)"; g.shadowBlur = 0; }
    g.fillRect(x - s / 2, y - s / 2, s, s);
  }
  g.shadowBlur = 0;
  // sites
  D.sites.forEach((s, i) => {
    const [x, y] = proj(s.lon, s.lat), m = S.modes[i];
    const dead = !S.powered[i] && S.usable[i] <= 1 && m === M.OFF;
    hexPath(g, x, y, s.parent < 0 ? 7.5 : 6);
    if (m === M.FULL) { g.fillStyle = "#ffffff"; }
    else if (m === M.COV) { g.fillStyle = S.serving[i] ? "#38d5ff" : "#38d5ff55"; }
    else if (m === M.RELAY) { g.fillStyle = "#7b61ff"; }
    else g.fillStyle = dead ? "#1b2333" : "#3a465c";
    if (m === M.COV && S.serving[i]) { g.shadowColor = "#38d5ff"; g.shadowBlur = 10; }
    g.fill(); g.shadowBlur = 0;
    g.lineWidth = 1.6; g.strokeStyle = OPC[s.op]; g.stroke();
    if (dead) { g.strokeStyle = "#ff5d5d99"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x - 4, y - 4); g.lineTo(x + 4, y + 4); g.moveTo(x + 4, y - 4); g.lineTo(x - 4, y + 4); g.stroke(); }
  });
  if (view === "backup") drawBackup(g);
  if (view === "site" && sel != null && sel >= 0) {
    const s = D.sites[sel], [x, y] = proj(s.lon, s.lat);
    g.strokeStyle = "#ffffff"; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 16, 0, Math.PI * 2); g.stroke();
    g.strokeStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.arc(x, y, 24, 0, Math.PI * 2); g.stroke();
    for (const j of cellsOf[sel]) { const [cx, cy] = proj(LL[j][0], LL[j][1]); g.strokeStyle = "rgba(255,255,255,0.5)"; g.lineWidth = 0.8; g.strokeRect(cx - 3, cy - 3, 6, 6); }
  }
}

// ---------- timeline ----------
function drawTimeline() {
  const g = $("timeline").getContext("2d"), W = 1876, H = 172, L = 70, R = 40, T = 22, B = 30;
  g.clearRect(0, 0, W, H);
  const n = D.meta.steps, b = D.meta.baseline_pop, X = i => L + i / (n - 1) * (W - L - R), Y = v => T + (1 - v) * (H - T - B);
  g.font = "12px system-ui"; g.fillStyle = "#56647d"; g.strokeStyle = "#16223a"; g.lineWidth = 1;
  for (const v of [0, .5, 1]) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - R, Y(v)); g.stroke(); g.fillText(`${v * 100}%`, 30, Y(v) + 4); }
  for (let hh = 0; hh <= 72; hh += 12) { const x = X(hh / D.meta.dt_h); g.fillText(`${hh} giờ`, x - 14, H - 8); }
  const line = (arr, col, upto, dash, w) => {
    g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash); g.beginPath();
    for (let i = 0; i <= upto; i++) { const x = X(i), y = Y(arr[i] / b); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.setLineDash([]);
  };
  // ghost of the full run, then bright up to now
  g.globalAlpha = 0.18; line(D.b2.conn, "#8b9ab3", n - 1, [5, 4], 1.5); line(D.v3.conn, "#38d5ff", n - 1, [], 2); g.globalAlpha = 1;
  const grad = g.createLinearGradient(0, T, 0, H - B); grad.addColorStop(0, "rgba(56,213,255,0.28)"); grad.addColorStop(1, "rgba(56,213,255,0)");
  g.fillStyle = grad; g.beginPath(); g.moveTo(X(0), Y(0));
  for (let i = 0; i <= K; i++) g.lineTo(X(i), Y(D.v3.conn[i] / b)); g.lineTo(X(K), Y(0)); g.closePath(); g.fill();
  line(D.b2.conn, "#a9b5ca", K, [5, 4], 1.8); line(D.v3.conn, "#38d5ff", K, [], 2.6);
  g.strokeStyle = "#ffffff88"; g.lineWidth = 1; g.beginPath(); g.moveTo(X(K), T - 6); g.lineTo(X(K), H - B); g.stroke();
  g.fillStyle = "#8b9ab3"; g.font = "13px system-ui"; g.fillText("Tỷ lệ dân còn liên lạc theo giờ", L, 14);
  g.font = "600 13px system-ui"; g.fillStyle = "#38d5ff"; g.fillText("━ TelcoAlive", L + 230, 14);
  g.fillStyle = "#a9b5ca"; g.fillText("- - Luân phiên bằng tay (cùng kịch bản)", L + 340, 14);
}

// ---------- views ----------
function reasonOn(S, i) {
  let only = 0, ppl = 0; for (const j of cellsOf[i]) { if (!S.covered[j]) continue; ppl += D.cells.pop[j]; if (S.coverers[j] === 1) only += D.cells.pop[j]; }
  return only > 50 ? `${fmt(only)} người chỉ còn sóng từ trạm này` : `giữ sóng cho ${fmt(ppl)} người`;
}
function descServing(S, i) { let c = 0; const st = [...kids[i]]; while (st.length) { const j = st.pop(); if (S.serving[j] && S.modes[j] !== M.RELAY) c++; st.push(...kids[j]); } return c; }
function opsView(S) {
  const prev = stepState(Math.max(0, S.k - 4));
  const rows = [];
  S.modes.forEach((m, i) => {
    const pm = prev.modes[i]; if (m === pm || m === M.FULL) return;
    const s = D.sites[i];
    if (m === M.COV) rows.push({i, c: "on", t: "BẬT 4G BĂNG THẤP", w: s.w_cov, why: reasonOn(S, i), pri: 3});
    else if (m === M.RELAY) rows.push({i, c: "relay", t: "CHỈ CHUYỂN TIẾP", w: D.meta.relay_w, why: `giữ viba cho ${descServing(S, i)} trạm phía sau, tắt vô tuyến`, pri: 2});
    else if (m === M.OFF) rows.push({i, c: "off", t: "TẮT", w: 0, why: S.usable[i] < 600 ? `ắc quy cạn (${pct(S.soc[i] / D.meta.battery_wh, 0)})` : `nghỉ để dành ắc quy · vùng đã có trạm khác phủ`, pri: 1});
  });
  rows.sort((a, b) => b.pri - a.pri);
  const byOp = {Viettel: 0, VNPT: 0, MobiFone: 0}; S.modes.forEach((m, i) => { if (m === M.COV || m === M.RELAY) byOp[D.sites[i].op]++; });
  $("panel").innerHTML =
    `<div class="hdr"><span>Lệnh điều phối trong giờ vừa qua · bộ lập lịch chạy lại mỗi 15 phút</span><span><button class="btn ghost">Xem lý do</button> <button class="btn">Duyệt lịch</button></span></div>` +
    (rows.length ? rows.slice(0, 8).map(r => { const s = D.sites[r.i]; return `<div class="row ops-row"><span class="cmd ${r.c}">${r.t}</span>` +
      `<div><div class="site-id" style="color:${OPC[s.op]}">${s.name}${s.nr ? " · có 5G (đang tắt)" : ""}</div><div class="why">${r.why}</div></div><div class="w">${r.w ? fmt(r.w) + " W" : "0 W"}</div></div>`; }).join("")
      : `<div class="row"><div class="why">Không có thay đổi: lịch hiện hành giữ nguyên.</div></div>`) +
    `<div class="note">Trạm đang phát hoặc chuyển tiếp theo mạng: <b style="color:var(--viettel)">Viettel ${byOp.Viettel}</b> · <b style="color:var(--vnpt)">VNPT ${byOp.VNPT}</b> · <b style="color:var(--mobi)">MobiFone ${byOp.MobiFone}</b>. ` +
    `Thuê bao mọi mạng roaming sang trạm đang phát (Thông tư 14/2025, Điều 9.1.g). Lớp 5G và 4G băng cao tắt qua giao diện O-RAN; kỹ sư duyệt trước khi áp lệnh.</div>`;
}
function clusterState(S, c) {
  // life of a covered cell = best effective life (own battery and its microwave chain) among sites covering it
  let conn = 0, wsum = 0; const arr = [];
  for (const j of c.cells) {
    if (!S.covered[j]) continue;
    const p = D.cells.pop[j]; conn += p; wsum += p;
    let best = 0;
    for (const i of cellSites[j]) if (S.serving[i] && S.modes[i] !== M.RELAY) best = Math.max(best, S.effLife[i]);
    arr.push([best, p]);
  }
  arr.sort((a, b) => a[0] - b[0]);
  let acc = 0, half = Infinity;
  for (const [L, p] of arr) { acc += p; if (acc >= wsum / 2) { half = L; break; } }
  return {conn, frac: conn / c.pop, hours: half};
}
function communeView(S) {
  const rows = clusters.map(c => ({c, ...clusterState(S, c)}));
  rows.forEach(r => { r.status = r.frac < 0.5 ? "bad" : r.hours < 4 ? "warn" : "ok"; });
  rows.sort((a, b) => b.c.pop - a.c.pop);  // largest settlements first, as a commune command would scan them
  const dark = rows.filter(r => r.status === "bad");
  $("panel").innerHTML =
    `<div class="hdr"><span>Cụm dân cư (≈ cấp xã) · thôn nào còn sóng, thôn nào sắp mất sóng</span><span class="tag ${dark.length ? "bad" : "ok"}">${dark.length} cụm đang mất sóng</span></div>` +
    rows.slice(0, 10).map(r => {
      const tag = r.status === "bad" ? `<span class="tag bad">Mất sóng · ${fmt(r.c.pop - r.conn)} người</span>`
        : r.status === "warn" ? `<span class="tag warn">Sắp mất sóng ~${r.hours < 1 ? "<1" : Math.round(r.hours)} giờ</span>`
        : `<span class="tag ok">Còn sóng${isFinite(r.hours) ? ` ≥ ${Math.min(Math.round(r.hours), 48)} giờ` : " (có điện)"}</span>`;
      return `<div class="row c-row"><div><b>${r.c.label}</b><div class="why">${fmt(r.c.pop)} người</div></div>` +
        `<div class="bar"><i style="width:${(r.frac * 100).toFixed(0)}%;background:${r.status === "bad" ? "var(--red)" : r.status === "warn" ? "var(--amber)" : "var(--green)"}"></i></div><div style="text-align:right">${tag}</div></div>`;
    }).join("") +
    `<div class="note">Dự báo theo lịch hiện hành và ắc quy đo được. Cụm mất sóng: đề xuất đưa điện thoại vệ tinh, hướng dẫn dân tới trạm kiên cố cấp 4 gần nhất.</div>`;
}
function siteView(S) {
  if (sel == null || sel < 0) { // default: the serving site that alone keeps the most people connected
    let best = -1, bv = -1; S.modes.forEach((m, i) => { if (m !== M.COV || !S.serving[i]) return; let only = 0; for (const j of cellsOf[i]) if (S.coverers[j] === 1) only += D.cells.pop[j]; if (only > bv) { bv = only; best = i; } });
    sel = best >= 0 ? best : 0;
  }
  const s = D.sites[sel], m = S.modes[sel], frac = Math.max(S.soc[sel] - D.meta.floor_wh, 0) / (D.meta.battery_wh - D.meta.floor_wh);
  const modeTxt = {0: "Tắt (giữ ắc quy)", 1: "Phát · chỉ 4G băng thấp", 3: "Đầy đủ · có điện lưới/máy phát", 4: "Chỉ chuyển tiếp viba"}[m];
  const tele = {monitor: "Đo thật · hệ thống giám sát nhà trạm của nhà mạng", kit: "Đo thật · bộ đo TelcoAlive (vị trí do Khối 1 chọn)", estimate: "Ước lượng · trạm chưa có giám sát"}[s.tele];
  const lifeTxt = isFinite(S.life[sel]) ? `${S.life[sel].toFixed(1).replace(".", ",")} giờ ở mức tải hiện tại` : (m === M.FULL ? "có nguồn ngoài" : "không tiêu thụ");
  let only = 0; if (S.serving[sel] && (m === M.COV || m === M.FULL)) for (const j of cellsOf[sel]) if (S.covered[j] && S.coverers[j] === 1) only += D.cells.pop[j];
  const chain = []; let j = s.parent; while (j >= 0) { chain.push(D.sites[j].name); j = D.sites[j].parent; }
  const col = frac > .5 ? "var(--green)" : frac > .2 ? "var(--amber)" : "var(--red)";
  $("panel").innerHTML =
    `<div class="card"><div style="display:flex;justify-content:space-between;align-items:flex-start"><div><h3 style="color:${OPC[s.op]}">${s.name}</h3>` +
    `<div class="sub">${s.hard ? "Trạm kiên cố cấp 4 · " : ""}${s.parent < 0 ? "Điểm cáp quang (trạm gốc)" : `Viba qua ${chain.length} chặng → ${chain[chain.length - 1]}`}</div></div>` +
    `<span class="pill ${m === M.OFF ? "off" : "on"}" style="font-size:14px">${modeTxt}</span></div>` +
    `<div class="batt"><i style="width:${(frac * 100).toFixed(0)}%;background:${col}"></i><em>Ắc quy khả dụng ${pct(frac, 0)}</em></div>` +
    `<div class="sub">${lifeTxt}</div><span class="tele ${s.tele}">${tele}</span></div>` +
    `<div class="grid2"><div class="card"><div class="sub" style="margin-bottom:6px">Lớp vô tuyến (điều khiển qua O-RAN)</div>` +
    `<div class="layer"><span>4G băng thấp (phủ sóng)</span><span class="pill ${m === M.COV || m === M.FULL ? "on" : "off"}">${m === M.COV || m === M.FULL ? "BẬT" : "TẮT"}</span></div>` +
    `<div class="layer"><span>4G băng cao (dung lượng)</span><span class="pill ${m === M.FULL ? "on" : "off"}">${m === M.FULL ? "BẬT" : "TẮT"}</span></div>` +
    `<div class="layer"><span>5G NR${s.nr ? "" : " (không có)"}</span><span class="pill ${m === M.FULL && s.nr ? "on" : "off"}">${m === M.FULL && s.nr ? "BẬT" : "TẮT"}</span></div>` +
    `<div class="layer"><span>Viba truyền dẫn</span><span class="pill ${m !== M.OFF ? "on" : "off"}">${m !== M.OFF ? "BẬT" : "TẮT"}</span></div>` +
    `<div class="note">Đầy đủ ${fmt(s.w_full)} W → chỉ phủ sóng ${fmt(s.w_cov)} W → chỉ chuyển tiếp ${fmt(D.meta.relay_w)} W</div></div>` +
    `<div class="card"><div class="sub">Phụ thuộc (Khối 1)</div><b style="font-size:30px;display:block;margin:6px 0">${fmt(s.sole)}</b><div class="sub">người chỉ có sóng từ trạm này</div>` +
    `<b style="font-size:30px;display:block;margin:14px 0 6px">${fmt(only)}</b><div class="sub">người đang được trạm này giữ sóng một mình</div>` +
    `<b style="font-size:30px;display:block;margin:14px 0 6px">${kids[sel].length}</b><div class="sub">trạm nhận viba trực tiếp từ trạm này</div></div></div>`;
}

// ---------- K5: backup planning before the storm season (results/k5, not tied to the replay clock) ----------
const CAUSE = {chain: "đứt chuỗi viba", dead: "trạm cạn ắc quy", idle: "lịch ưu tiên nơi khác"};
function hamletLabel(h) { const c = clusters.find(c => c.id === h.id); return c ? c.label : `Cụm nhỏ #${h.id}`; }
function drawBackup(g) {
  g.fillStyle = "rgba(7,13,24,0.55)"; g.fillRect(0, 0, 884, 758);
  const B = D.backup, sat = new Set(B.sat10);
  for (const h of B.hamlets) {
    const f = (h.f_c1 + h.f_c8) / 2; if (f <= 0) continue;
    const [x, y] = proj(h.lon, h.lat), r = 4 + Math.sqrt(h.pop) / 9;
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2);
    g.fillStyle = `rgba(214,64,80,${0.15 + 0.6 * f})`; g.fill();
  }
  for (const h of B.hamlets) {
    if (!sat.has(h.id)) continue;
    const [x, y] = proj(h.lon, h.lat);
    g.save(); g.translate(x, y); g.rotate(Math.PI / 4);
    g.fillStyle = "#ffd166"; g.shadowColor = "#ffd166"; g.shadowBlur = 12; g.fillRect(-6, -6, 12, 12); g.restore();
    g.shadowBlur = 0; g.fillStyle = "#ffd166"; g.font = "600 12px system-ui"; g.fillText(hamletLabel(h).replace("Cụm dân cư ", ""), x + 10, y + 4);
  }
}
function backupView() {
  const B = D.backup, c = B.cuts, by = Object.fromEntries(B.hamlets.map(h => [h.id, h]));
  const bar = (v, col) => `<div class="bar"><i style="width:${Math.max(v, 0).toFixed(0)}%;background:${col}"></i></div>`;
  const row = (t, k, col) => `<div class="row k-row"><div><b>${t}</b></div>` +
    `<div class="k-bars">${bar(c[k]["C1 backhaul"], col)}${bar(c[k]["C8 all"], col)}</div>` +
    `<div class="k-val"><b>${pct(c[k]["C1 backhaul"] / 100, 0)}</b> đứt viba<br><b>${pct(c[k]["C8 all"] / 100, 0)}</b> mọi rủi ro</div></div>`;
  $("panel").innerHTML =
    `<div class="hdr"><span>Kế hoạch dự phòng trước mùa bão (K5) · 10 đầu cuối vệ tinh</span><span class="tag warn">50 kịch bản giữ riêng</span></div>` +
    `<div class="note" style="margin-top:0">Giảm số người ở thôn mất <b>kênh cứu hộ</b> quá 24 giờ (không còn máy nào gọi được), so với chỉ lập lịch. ` +
    `Gốc: ${fmt(B.dark_ref["C1 backhaul"])} người (đứt viba) · ${fmt(B.dark_ref["C8 all"])} người (mọi rủi ro cùng lúc).</div>` +
    row("Vệ tinh · vị trí TelcoAlive chọn", "sat_planner", "var(--amber)") +
    row("Vệ tinh · 10 thôn đông dân nhất", "sat_populous", "#8b9ab3") +
    row("Vệ tinh · đặt ngẫu nhiên", "sat_random", "#56647d") +
    row("Ắc quy bổ sung · 10 trạm phủ nhiều dân nhất", "bat_people", "#56647d") +
    `<div class="hdr" style="margin-top:10px"><span>Vị trí đề xuất · nguyên nhân mất kênh chính (kịch bản phát triển)</span></div>` +
    B.sat10.slice(0, 6).map(id => { const h = by[id]; return `<div class="row c-row"><div><b style="color:#ffd166">◆ ${hamletLabel(h)}</b><div class="why">${fmt(h.pop)} người</div></div>` +
      `<div class="why">mất kênh &gt; 24 giờ ở ${h.f_c1 >= h.f_c8 ? pct(h.f_c1, 0) + " kịch bản đứt viba" : pct(h.f_c8, 0) + " kịch bản mọi rủi ro"}</div><div style="text-align:right" class="why">${CAUSE[h.cause] || ""}</div></div>`; }).join("") +
    `<div class="note">Giờ mất kênh khi đứt viba: ${pct(B.causes_c1.chain / 100, 0)} do đứt chuỗi viba, ${pct(B.causes_c1.dead / 100, 0)} do trạm cạn ắc quy. ` +
    `Ắc quy không sửa được đường viba, nên vệ tinh là dự phòng đúng chỗ. Giả định đầu cuối có nguồn riêng đủ 72 giờ.</div>`;
}

// video helpers: pick a broadcasting site with a given telemetry source; floating callout card
const picked = {};
function pickSite(kind, hour, until) {
  // a site with this telemetry source that broadcasts (coverage-only, serving) for the whole window
  const key = kind + "@" + hour;
  if (picked[key] == null) {
    const k0 = Math.round(hour / D.meta.dt_h), k1 = Math.round((until ?? hour + 1) / D.meta.dt_h);
    const S = stepState(k0);
    let best = -1, bv = -1;
    D.sites.forEach((s, i) => {
      if (s.tele !== kind) return;
      for (let k = k0; k <= k1; k++) if (D.v3.modes[k][i] !== M.COV || !D.v3.serving[k][i]) return;
      let v = 0; for (const j of cellsOf[i]) if (S.coverers[j] === 1) v += D.cells.pop[j];
      if (v > bv) { bv = v; best = i; }
    });
    picked[key] = best >= 0 ? best : D.sites.findIndex(s => s.tele === kind);
  }
  sel = picked[key];
}
function callout(html) {
  let el = document.getElementById("callout");
  if (!el) { el = document.createElement("div"); el.id = "callout"; document.body.appendChild(el); }
  el.style.display = html ? "block" : "none";
  if (html) el.innerHTML = html;
}
// fit the fixed 1920x1080 console into any window (scale 1 when captured at 1920x1080)
function fit() {
  const z = Math.min(innerWidth / 1920, innerHeight / 1080);
  const app = document.getElementById("app");
  app.style.transform = `translate(${(innerWidth - 1920 * z) / 2}px,${(innerHeight - 1080 * z) / 2}px) scale(${z})`;
}
addEventListener("resize", fit); fit();
document.getElementById("scrub").addEventListener("input", e => { clearInterval(timer); setT(parseFloat(e.target.value)); });
window.TA = {setT, setView, setSite, play, pickSite, callout, ready: load()};
