// Render mindmap JSON files to PDF via headless Chrome.
// Usage: node render.js <json dir> <pdf dir> [file.json ...]
// JSON shape: { title, subtitle, branches: [{ label, children: [{ label, children: [...] }] }] }
// A child may be a plain string as shorthand for { label }.
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const os = require("os");

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const COLORS = ["#2563eb", "#db2777", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2", "#65a30d", "#c026d3", "#475569"];

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const norm = (n) => (typeof n === "string" ? { label: n } : n);

function nodeHtml(n, depth, color) {
  n = norm(n);
  const kids = (n.children || []).map((c) => nodeHtml(c, depth + 1, color)).join("");
  return `<div class="wrap d${Math.min(depth, 3)}" style="--c:${color}">
    <div class="label">${esc(n.label)}</div>
    ${kids ? `<div class="kids">${kids}</div>` : ""}
  </div>`;
}

// Split branches into two sides with roughly equal leaf counts.
function weight(n) {
  n = norm(n);
  return n.children && n.children.length ? n.children.reduce((a, c) => a + weight(c), 0) + 0.5 : 1;
}
function split(branches) {
  const total = branches.reduce((a, b) => a + weight(b), 0);
  let acc = 0, cut = branches.length;
  for (let i = 0; i < branches.length; i++) {
    if (acc + weight(branches[i]) / 2 >= total / 2) { cut = i; break; }
    acc += weight(branches[i]);
  }
  cut = Math.max(1, Math.min(branches.length - 1, cut));
  return [branches.slice(0, cut), branches.slice(cut)];
}

function pageHtml(m) {
  const colored = m.branches.map((b, i) => ({ b, c: COLORS[i % COLORS.length] }));
  const [right, left] = split(colored.map((x) => x.b));
  const side = (arr) => arr.map((b) => nodeHtml(b, 1, colored.find((x) => x.b === b).c)).join("");
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1e293b; background: #fff; }
  #page { display: inline-block; padding: 36px 40px 28px; position: relative; }
  header { text-align: center; margin-bottom: 18px; }
  header h1 { font-size: 22px; font-weight: 700; }
  header p { font-size: 11px; color: #64748b; margin-top: 4px; }
  .map { display: flex; align-items: center; position: relative; }
  .side { display: flex; flex-direction: column; gap: 14px; }
  .left .wrap { flex-direction: row-reverse; }
  .root { flex: none; width: 210px; margin: 0 46px; padding: 18px 16px; text-align: center; font-weight: 700; font-size: 17px;
          line-height: 1.25; color: #fff; background: #0f172a; border-radius: 14px; position: relative; z-index: 1; }
  .wrap { display: flex; align-items: center; position: relative; }
  .kids { display: flex; flex-direction: column; gap: 5px; margin: 0 34px; }
  .label { position: relative; z-index: 1; line-height: 1.3; flex: none; width: max-content; }
  .d1 > .label { max-width: 190px; font-size: 14px; font-weight: 700; color: #fff; background: var(--c); padding: 8px 12px; border-radius: 10px; }
  .d2 > .label { max-width: 250px; font-size: 12px; font-weight: 600; color: #0f172a; background: color-mix(in srgb, var(--c) 13%, white);
                 border: 1.5px solid var(--c); padding: 5px 9px; border-radius: 8px; }
  .d3 > .label { max-width: 330px; font-size: 11px; color: #334155; padding: 2px 6px; border-bottom: 1.5px solid color-mix(in srgb, var(--c) 55%, white); }
  .d3 .kids { gap: 2px; }
  svg { position: absolute; left: 0; top: 0; overflow: visible; pointer-events: none; }
  footer { margin-top: 18px; font-size: 9px; color: #94a3b8; text-align: center; }
  </style></head><body><div id="page">
  <header><h1>${esc(m.title)}</h1>${m.subtitle ? `<p>${esc(m.subtitle)}</p>` : ""}</header>
  <div class="map">
    <div class="side left">${side(left)}</div>
    <div class="root">${esc(m.centre || m.title)}</div>
    <div class="side right">${side(right)}</div>
  </div>
  <footer>${esc(m.footer || "Mindmap summary of an open-access BJA Education article. Refer to the original for full detail.")}</footer>
  </div>
  <script>
  const page = document.getElementById("page"), map = page.querySelector(".map");
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg");
  map.appendChild(svg);
  const base = map.getBoundingClientRect();
  svg.setAttribute("width", base.width); svg.setAttribute("height", base.height);
  function link(a, b, color, w, isLeft) {
    const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
    const x1 = (isLeft ? ra.left : ra.right) - base.left, y1 = ra.top + ra.height / 2 - base.top;
    const isLeaf = b.parentElement.classList.contains("d3");
    const x2 = (isLeft ? rb.right : rb.left) - base.left, y2 = (isLeaf ? rb.bottom - 1 : rb.top + rb.height / 2) - base.top;
    const mx = (x1 + x2) / 2, p = document.createElementNS(NS, "path");
    p.setAttribute("d", \`M\${x1},\${y1} C\${mx},\${y1} \${mx},\${y2} \${x2},\${y2}\`);
    p.setAttribute("fill", "none"); p.setAttribute("stroke", color); p.setAttribute("stroke-width", w);
    p.setAttribute("stroke-linecap", "round"); svg.appendChild(p);
  }
  const root = map.querySelector(".root");
  for (const sideEl of map.querySelectorAll(".side")) {
    const isLeft = sideEl.classList.contains("left");
    for (const w of sideEl.children) link(root, w.querySelector(".label"), getComputedStyle(w).getPropertyValue("--c"), 3.5, isLeft);
    for (const w of sideEl.querySelectorAll(".wrap")) {
      const lab = w.querySelector(":scope > .label"), kids = w.querySelector(":scope > .kids");
      if (!kids) continue;
      const c = getComputedStyle(w).getPropertyValue("--c");
      for (const k of kids.children) link(lab, k.querySelector(":scope > .label"), c, w.classList.contains("d1") ? 2.2 : 1.4, isLeft);
    }
  }
  const r = page.getBoundingClientRect();
  const st = document.createElement("style");
  st.textContent = \`@page { size: \${Math.ceil(r.width) + 2}px \${Math.ceil(r.height) + 2}px; margin: 0; }\`;
  document.head.appendChild(st);
  </script></body></html>`;
}

function main() {
  const [jsonDir, pdfDir, ...only] = process.argv.slice(2);
  fs.mkdirSync(pdfDir, { recursive: true });
  const files = only.length ? only : fs.readdirSync(jsonDir).filter((f) => f.endsWith(".json")).sort();
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm-"));
  for (const f of files) {
    const m = JSON.parse(fs.readFileSync(path.join(jsonDir, path.basename(f)), "utf8"));
    const html = path.join(tmp, "page.html");
    fs.writeFileSync(html, pageHtml(m));
    const out = path.join(pdfDir, path.basename(f).replace(/\.json$/, ".pdf"));
    execFileSync(CHROME, ["--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=5000",
      `--user-data-dir=${path.join(tmp, "profile")}`, `--print-to-pdf=${out}`, "file://" + html], { stdio: "ignore" });
    console.log("✓", path.basename(out));
  }
  fs.rmSync(tmp, { recursive: true, force: true });
}
main();
