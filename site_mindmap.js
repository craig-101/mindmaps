// Giant mindmap view for maps.html: collapsible two-sided tree rendered as pannable/zoomable SVG.
// Source file copied to site/assets/mindmap.js by build_site.py.
(() => {
  const data = JSON.parse(document.getElementById("mmdata").textContent);
  const wrap = document.getElementById("mm"), svg = document.getElementById("mmsvg");
  const NS = "http://www.w3.org/2000/svg";
  const vp = document.createElementNS(NS, "g"); svg.appendChild(vp);
  const q = document.getElementById("q");
  const FONT = '-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif';
  const ctx = document.createElement("canvas").getContext("2d");
  const tw = (t, size, weight) => { ctx.font = `${weight} ${size}px ${FONT}`; return ctx.measureText(t).width; };
  const PAL = ["#c4562b", "#2a9d8f", "#d4962a", "#3d5a98", "#8a5cb8", "#d1495b", "#00798c", "#5f8d3e", "#a0522d"];
  const STY = { root: { h: 66, fs: 20, fw: 700 }, sec: { h: 36, fs: 15, fw: 650 }, sub: { h: 28, fs: 13, fw: 600 }, leaf: { h: 20, fs: 13, fw: 450 } };
  const SLOT = { root: 80, sec: 48, sub: 36, leaf: 24 }, GAP = { root: 80, sec: 56, sub: 44 };
  const MAXLEN = 62;

  // ---- build tree ----
  const half = Math.ceil(data.length / 2);
  const root = { type: "root", label: "Mindmaps for the FRCA", children: [] };
  data.forEach((s, i) => {
    const color = PAL[i % half % PAL.length];
    const leaf = m => ({ type: "leaf", label: m.t, url: m.u, tag: m.g, color, q: (m.t + " " + m.g).toLowerCase() });
    const sec = { type: "sec", label: s.n, color, open: false, side: i < half ? 1 : -1 };
    const named = s.s.filter(x => x.n);
    sec.children = named.length ? s.s.map(x => ({ type: "sub", label: x.n || "Other", color, open: true, children: x.m.map(leaf) }))
                                : s.s.flatMap(x => x.m.map(leaf));
    sec.count = s.s.reduce((a, x) => a + x.m.length, 0);
    root.children.push(sec);
  });
  const total = root.children.reduce((a, s) => a + s.count, 0);

  // ---- filtering ----
  let words = [];
  const matches = n => n.type === "leaf" ? words.every(w => n.q.includes(w)) : n.children.some(matches);
  const kids = n => {
    if (n.type === "leaf") return [];
    if (words.length) return n.children.filter(matches);
    return n.type === "root" || n.open ? n.children : [];
  };

  // ---- layout ----
  function size(n) {
    const st = STY[n.type];
    if (n.type === "root") n.w = Math.max(tw(n.label, 20, 700), tw(`${total} maps`, 12, 500)) + 48;
    else if (n.type === "sec") { n.badge = tw(String(n.count), 12, 700) + 14; n.w = 16 + tw(n.label, st.fs, st.fw) + 10 + n.badge + 10; }
    else if (n.type === "sub") n.w = 14 + tw(n.label, st.fs, st.fw) + 8 + tw(String(n.children.length), 12, 600) + 14;
    else { n.short = n.label.length > MAXLEN ? n.label.slice(0, MAXLEN - 1).trimEnd() + "…" : n.label; n.w = 16 + tw(n.short, st.fs, st.fw); }
  }
  function measure(n) {
    size(n); n.k = kids(n);
    const own = SLOT[n.type];
    n.hh = n.k.length ? Math.max(own, n.k.reduce((a, c) => a + measure(c), 0)) : own;
    return n.hh;
  }
  function place(n, x, top, side) {
    n.x = x; n.side = side; n.y = top + n.hh / 2;
    let sum = n.k.reduce((a, c) => a + c.hh, 0), cy = top + (n.hh - sum) / 2;
    for (const c of n.k) { place(c, x + side * (n.w + GAP[n.type]), cy, side); cy += c.hh; }
  }
  function layout() {
    measure(root);
    root.x = 0; root.y = 0;
    for (const side of [1, -1]) {
      const secs = root.k.filter(s => s.side === side);
      let top = -secs.reduce((a, s) => a + s.hh, 0) / 2;
      for (const s of secs) { place(s, side * (root.w / 2 + GAP.root), top, side); top += s.hh; }
    }
  }

  // ---- render ----
  const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
  const text = (parent, str, attrs) => { const t = el("text", attrs, parent); t.textContent = str; return t; };
  function render() {
    layout();
    vp.textContent = "";
    const links = el("g", { class: "mm-links" }, vp), nodes = el("g", {}, vp);
    (function walk(n) {
      for (const c of n.k) {
        const x1 = n.type === "root" ? c.side * n.w / 2 : n.x + n.side * n.w, x2 = c.x, mx = (x1 + x2) / 2;
        el("path", { d: `M${x1},${n.y} C${mx},${n.y} ${mx},${c.y} ${x2},${c.y}`, fill: "none", stroke: c.color,
          "stroke-width": c.type === "sec" ? 3 : c.type === "sub" ? 2 : 1.3, "stroke-opacity": c.type === "leaf" ? .55 : .8 }, links);
        walk(c);
      }
    })(root);
    (function draw(n) {
      const st = STY[n.type], left = n.type === "root" ? -n.w / 2 : n.side > 0 ? n.x : n.x - n.w;
      if (n.type === "root") {
        const g = el("g", { class: "mm-root" }, nodes);
        el("rect", { x: left, y: n.y - st.h / 2, width: n.w, height: st.h, rx: 18, fill: "#14213d" }, g);
        text(g, n.label, { x: 0, y: n.y - 4, "text-anchor": "middle", fill: "#fff", "font-size": 20, "font-weight": 700, class: "serif" });
        text(g, words.length ? `${countMatches(root)} matches` : `${total} maps · click a branch`,
          { x: 0, y: n.y + 18, "text-anchor": "middle", fill: "#fff", "fill-opacity": .7, "font-size": 12 });
      } else if (n.type === "sec") {
        const g = el("g", { class: "mm-sec", tabindex: 0, role: "button", "aria-expanded": String(!!n.k.length) }, nodes); g._n = n;
        el("rect", { x: left, y: n.y - st.h / 2, width: n.w, height: st.h, rx: st.h / 2, fill: n.color }, g);
        text(g, n.label, { x: left + 16, y: n.y + 5, fill: "#fff", "font-size": st.fs, "font-weight": st.fw });
        const bx = left + n.w - 10 - n.badge;
        el("rect", { x: bx, y: n.y - 10, width: n.badge, height: 20, rx: 10, fill: "#fff", "fill-opacity": .25 }, g);
        text(g, words.length ? countMatches(n) : n.count, { x: bx + n.badge / 2, y: n.y + 4.5, "text-anchor": "middle", fill: "#fff", "font-size": 12, "font-weight": 700 });
      } else if (n.type === "sub") {
        const g = el("g", { class: "mm-sub", tabindex: 0, role: "button", "aria-expanded": String(!!n.k.length) }, nodes); g._n = n;
        el("rect", { x: left, y: n.y - st.h / 2, width: n.w, height: st.h, rx: 8, fill: "#fff", stroke: n.color, "stroke-width": 1.6 }, g);
        const t = text(g, n.label, { x: left + 14, y: n.y + 4.5, fill: n.color, "font-size": st.fs, "font-weight": st.fw });
        const c = el("tspan", { fill: "#8a8f98", "font-weight": 600, "font-size": 12, dx: 8 }, t); c.textContent = words.length ? countMatches(n) : n.children.length;
      } else {
        const a = el("a", { href: n.url, target: "_blank", rel: "noopener", class: "mm-leaf" }, nodes);
        el("title", {}, a).textContent = n.label + (n.tag ? " — " + n.tag : "");
        const cx = n.x + n.side * 5;
        el("rect", { x: left - 4, y: n.y - 11, width: n.w + 8, height: 22, rx: 6, class: "hit" }, a);
        el("circle", { cx, cy: n.y, r: 4, fill: n.color }, a);
        text(a, n.short, { x: n.x + n.side * 16, y: n.y + 4.5, "text-anchor": n.side > 0 ? "start" : "end", "font-size": st.fs });
      }
      n.k.forEach(draw);
    })(root);
    apply();
  }
  const countMatches = n => n.type === "leaf" ? (matches(n) ? 1 : 0) : n.children.reduce((a, c) => a + countMatches(c), 0);

  // ---- pan & zoom ----
  let k = 1, tx = 0, ty = 0;
  const apply = () => vp.setAttribute("transform", `translate(${tx},${ty}) scale(${k})`);
  function fit(maxK = 1.1) {
    const b = vp.getBBox(), W = svg.clientWidth, H = svg.clientHeight;
    if (!b.width || !W) return;
    k = Math.min((W - 60) / b.width, (H - 60) / b.height, maxK);
    tx = W / 2 - (b.x + b.width / 2) * k; ty = H / 2 - (b.y + b.height / 2) * k; apply();
  }
  function zoomAt(f, cx, cy) {
    const nk = Math.min(3, Math.max(0.05, k * f));
    tx = cx - (cx - tx) * nk / k; ty = cy - (cy - ty) * nk / k; k = nk; apply();
  }
  svg.addEventListener("wheel", e => {
    e.preventDefault();
    const r = svg.getBoundingClientRect();
    if (e.ctrlKey || e.metaKey) zoomAt(Math.exp(-e.deltaY * 0.01), e.clientX - r.left, e.clientY - r.top);
    else { tx -= e.deltaX; ty -= e.deltaY; apply(); }
  }, { passive: false });
  const ptrs = new Map(); let moved = false, pinch = 0;
  const hint = wrap.querySelector(".mm-hint"), hideHint = () => hint.classList.add("gone");
  svg.addEventListener("wheel", hideHint, { once: true });
  svg.addEventListener("pointerdown", e => { hideHint(); ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = false; pinch = 0; });
  svg.addEventListener("pointermove", e => {
    const p = ptrs.get(e.pointerId); if (!p) return;
    if (ptrs.size === 2) {
      const [a, b] = [...ptrs.values()], d0 = Math.hypot(a.x - b.x, a.y - b.y);
      p.x = e.clientX; p.y = e.clientY;
      const [c, d] = [...ptrs.values()], d1 = Math.hypot(c.x - d.x, c.y - d.y), r = svg.getBoundingClientRect();
      if (d0) zoomAt(d1 / d0, (c.x + d.x) / 2 - r.left, (c.y + d.y) / 2 - r.top);
      moved = true; return;
    }
    const dx = e.clientX - p.x, dy = e.clientY - p.y;
    if (!moved && Math.abs(dx) + Math.abs(dy) < 5) return;
    if (!moved) { moved = true; svg.setPointerCapture(e.pointerId); wrap.classList.add("dragging"); }
    tx += dx; ty += dy; p.x = e.clientX; p.y = e.clientY; apply();
  });
  const up = e => { ptrs.delete(e.pointerId); if (!ptrs.size) wrap.classList.remove("dragging"); };
  svg.addEventListener("pointerup", up); svg.addEventListener("pointercancel", up);
  svg.addEventListener("click", e => {
    if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; return; }
    const g = e.target.closest(".mm-sec,.mm-sub"); if (g) toggle(g._n);
  }, true);
  svg.addEventListener("keydown", e => {
    const g = e.target.closest && e.target.closest(".mm-sec,.mm-sub");
    if (g && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); toggle(g._n); }
  });

  function toggle(n) {
    if (words.length) return;
    const oldY = n.y;
    n.open = !n.open;
    if (n.type === "sec" && n.open) n.children.forEach(c => { if (c.type === "sub") c.open = true; });
    render();
    ty += (oldY - n.y) * k;   // keep the clicked node where it was
    if (n.open) {             // then slide sideways so the opened branch is on screen
      let lo = Infinity, hi = -Infinity;
      (function ext(m) { const l = m.side > 0 ? m.x : m.x - m.w; lo = Math.min(lo, l); hi = Math.max(hi, l + m.w); m.k.forEach(ext); })(n);
      const W = svg.clientWidth, pad = 24, nodeIn = (n.side > 0 ? n.x : n.x) * k + tx;
      if (n.side > 0 && hi * k + tx > W - pad) tx += Math.max((W - pad) - (hi * k + tx), pad - nodeIn);
      if (n.side < 0 && lo * k + tx < pad) tx += Math.min(pad - (lo * k + tx), (W - pad) - nodeIn);
    }
    apply();
  }
  const setAll = open => { root.children.forEach(s => { s.open = open; s.children.forEach(c => { if (c.type === "sub") c.open = true; }); }); render(); fit(); };

  // ---- controls & view switching ----
  wrap.querySelector("[data-act=in]").onclick = () => zoomAt(1.25, svg.clientWidth / 2, svg.clientHeight / 2);
  wrap.querySelector("[data-act=out]").onclick = () => zoomAt(0.8, svg.clientWidth / 2, svg.clientHeight / 2);
  wrap.querySelector("[data-act=fit]").onclick = () => fit();
  wrap.querySelector("[data-act=expand]").onclick = () => setAll(true);
  wrap.querySelector("[data-act=collapse]").onclick = () => setAll(false);

  let shown = false, timer;
  function refresh(refit) {
    words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    render(); if (refit) fit();
  }
  q.addEventListener("input", () => { if (!document.body.classList.contains("mapview")) return; clearTimeout(timer); timer = setTimeout(() => refresh(true), 150); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && document.body.classList.contains("mapview")) setTimeout(() => refresh(true), 0); });

  function setView(v) {
    const map = v === "map";
    document.body.classList.toggle("mapview", map);
    document.querySelectorAll(".seg button").forEach(b => b.classList.toggle("on", b.dataset.view === v));
    document.querySelectorAll(".seg button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.view === v)));
    try { localStorage.setItem("frca-view", v); } catch (_) {}
    const u = new URL(location.href); if (map) u.searchParams.set("view", "mindmap"); else u.searchParams.delete("view");
    history.replaceState(null, "", u);
    if (map) { wrap.style.top = document.querySelector(".topbar").offsetHeight + "px"; refresh(!shown); shown = true; }
    else q.dispatchEvent(new Event("input"));
  }
  document.querySelectorAll(".seg button").forEach(b => b.onclick = () => setView(b.dataset.view));
  addEventListener("resize", () => { if (document.body.classList.contains("mapview")) wrap.style.top = document.querySelector(".topbar").offsetHeight + "px"; });
  const want = new URLSearchParams(location.search).get("view");
  let saved = null; try { saved = localStorage.getItem("frca-view"); } catch (_) {}
  if (want === "mindmap" || (!want && saved === "map")) setView("map");
})();
