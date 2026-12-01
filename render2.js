// Render "summary card" mindmaps (title + two panels of boxes around a central node) to A4 landscape PDF.
// Usage: node render2.js <json dir> <pdf dir> [file.json ...]
// JSON shape:
// { title, tagline, citation, doi, centre: [boldLine, normalLine],
//   leftHeading, rightHeading, left: [{h, items: []}], right: [{h, items: []}],
//   keyPoints: [], tips: [] }
const fs = require("fs");
const path = require("path");
const os = require("os");
const { execFileSync } = require("child_process");

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const W = 1300, H = 919; // design size; scaled to A4 landscape when printed

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const list = (items) => `<ul>${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>`;
const card = (s) => `<div class="card"><h3>${esc(s.h)}</h3>${list(s.items)}</div>`;

function pageHtml(m) {
  const [c1, c2] = Array.isArray(m.centre) ? m.centre : [m.centre || m.title, ""];
  const doi = m.doi ? ` <a href="https://doi.org/${esc(m.doi)}">https://doi.org/${esc(m.doi)}</a>` : m.url ? ` <a href="${esc(m.url)}">${esc(m.url)}</a>` : "";
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  @page { size: 297mm 210mm; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 297mm; height: 210mm; overflow: hidden; }
  body { font-family: "DejaVu Sans", Verdana, "Helvetica Neue", Arial, sans-serif; color: #222; background: #fff; }
  #page { width: ${W}px; height: ${H}px; padding: 38px 38px 30px; position: relative; transform-origin: 0 0;
          --fs: 11.5px; display: flex; flex-direction: column; }
  header h1 { font-size: 38px; font-weight: 700; line-height: 1.15; letter-spacing: -0.2px; }
  header .tag { font-size: 20px; color: #c4562b; margin-top: 8px; }
  header .cite { font-size: 11px; color: #555; margin-top: 10px; }
  header .cite a { color: #1a56b0; }
  .grid { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 262px 1fr; column-gap: 38px; margin-top: 22px; position: relative; }
  .col { display: flex; flex-direction: column; min-height: 0; }
  .col > h2 { font-size: 14px; font-weight: 700; color: #555; margin: 0 0 7px 3px; }
  .panel { flex: 1 0 auto; background: #f4f4f3; border: 1px solid #ccc; border-radius: 12px; padding: 20px 18px;
           display: flex; flex-direction: column; justify-content: flex-start; gap: 16px; }
  .card { background: #fff; border: 1px solid #999; border-radius: 8px; padding: 10px 10px 9px; position: relative; z-index: 1; }
  h3 { font-size: calc(var(--fs) + 2px); font-weight: 700; margin-bottom: 5px; }
  ul { list-style: none; }
  li { font-size: var(--fs); line-height: 1.3; padding-left: 11px; position: relative; }
  li::before { content: "•"; position: absolute; left: 0; font-size: 0.8em; top: 0.08em; }
  .mid { display: flex; flex-direction: column; justify-content: center; align-items: stretch; gap: 52px; padding-top: 22px; }
  .kp { background: #fdf3b0; border: 1px solid #b9a64f; }
  .tips { background: #f9d9e0; border: 1px solid #c29aa4; }
  .centre { background: #fce0cc; border: 2px solid #c4562b; border-radius: 14px; padding: 18px 12px; text-align: center; position: relative; z-index: 1; }
  .centre b { display: block; font-size: 21px; line-height: 1.2; }
  .centre span { display: block; font-size: 21px; line-height: 1.2; font-weight: 400; }
  svg { position: absolute; left: 0; top: 0; overflow: visible; pointer-events: none; }
  </style></head><body><div id="page">
  <header><h1>${esc(m.title)}</h1>${m.tagline ? `<div class="tag">${esc(m.tagline)}</div>` : ""}
  <div class="cite">${esc(m.citation || "")}${doi}</div></header>
  <div class="grid">
    <div class="col left"><h2>${esc(m.leftHeading || "")}</h2><div class="panel">${m.left.map(card).join("")}</div></div>
    <div class="mid">
      ${m.keyPoints && m.keyPoints.length ? `<div class="card kp"><h3>Key points</h3>${list(m.keyPoints)}</div>` : ""}
      <div class="centre"><b>${esc(c1)}</b>${c2 ? `<span>${esc(c2)}</span>` : ""}</div>
      ${m.tips && m.tips.length ? `<div class="card tips"><h3>Practical tips &amp; caveats</h3>${list(m.tips)}</div>` : ""}
    </div>
    <div class="col right"><h2>${esc(m.rightHeading || "")}</h2><div class="panel">${m.right.map(card).join("")}</div></div>
  </div></div>
  <script>
  const page = document.getElementById("page"), grid = page.querySelector(".grid");
  // Shrink body text until everything fits on the page.
  let fs = 11.5;
  const bottom = () => Math.max(...[...page.querySelectorAll(".card, .panel, .centre")].map((e) => e.getBoundingClientRect().bottom))
                       - page.getBoundingClientRect().top;
  const over = () => bottom() > ${H} - 28;
  while (over() && fs > 8) { fs -= 0.25; page.style.setProperty("--fs", fs + "px"); }
  // Last resort: scale the whole page down so nothing runs off the bottom.
  const extra = over() ? (${H} - 28) / bottom() : 1;
  document.body.dataset.fit = fs + "|" + extra.toFixed(3);
  // Connectors: card -> bus -> centre node, and centre -> key points / tips.
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg");
  grid.appendChild(svg);
  const g = grid.getBoundingClientRect(), R = (el) => el.getBoundingClientRect();
  const line = (pts) => { const p = document.createElementNS(NS, "polyline");
    p.setAttribute("points", pts.map(([x, y]) => (x - g.left) + "," + (y - g.top)).join(" "));
    p.setAttribute("fill", "none"); p.setAttribute("stroke", "#c4562b"); p.setAttribute("stroke-width", "1.6"); svg.appendChild(p); };
  const c = R(page.querySelector(".centre")), cy = c.top + c.height / 2;
  for (const side of ["left", "right"]) {
    const cards = [...page.querySelectorAll("." + side + " .card")].map(R);
    if (!cards.length) continue;
    const edge = side === "left" ? cards[0].right : cards[0].left;
    const panelEdge = R(page.querySelector("." + side + " .panel"))[side === "left" ? "right" : "left"];
    const cx = side === "left" ? c.left : c.right, bx = side === "left" ? panelEdge + 10 : panelEdge - 10;
    const ys = cards.map((r) => r.top + r.height / 2);
    for (const y of ys) line([[edge, y], [bx, y]]);
    line([[bx, Math.min(cy, ...ys)], [bx, Math.max(cy, ...ys)]]);
    line([[bx, cy], [cx, cy]]);
  }
  const mx = c.left + c.width / 2, kp = page.querySelector(".kp"), tp = page.querySelector(".tips");
  if (kp) line([[mx, R(kp).bottom], [mx, c.top]]);
  if (tp) line([[mx, c.bottom], [mx, R(tp).top]]);
  page.style.transform = "scale(" + (extra * document.body.getBoundingClientRect().width / ${W}) + ")";
  </script></body></html>`;
}

function main() {
  const [jsonDir, pdfDir, ...only] = process.argv.slice(2);
  fs.mkdirSync(pdfDir, { recursive: true });
  const files = only.length ? only : fs.readdirSync(jsonDir).filter((f) => f.endsWith(".json")).sort();
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm2-"));
  for (const f of files) {
    const m = JSON.parse(fs.readFileSync(path.join(jsonDir, path.basename(f)), "utf8"));
    const html = path.join(tmp, "page.html");
    fs.writeFileSync(html, pageHtml(m));
    const out = path.join(pdfDir, path.basename(f).replace(/\.json$/, ".pdf"));
    execFileSync(CHROME, ["--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=5000",
      `--user-data-dir=${path.join(tmp, "profile")}`, `--print-to-pdf=${out}`, "file://" + html], { stdio: "ignore" });
    const dom = execFileSync(CHROME, ["--headless=new", "--disable-gpu", "--virtual-time-budget=5000",
      `--user-data-dir=${path.join(tmp, "profile")}`, "--dump-dom", "file://" + html], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
    const [fsz, sc] = ((dom.match(/data-fit="([^"]+)"/) || [])[1] || "?|?").split("|");
    console.log("✓", path.basename(out), `(text ${fsz}px${sc !== "1.000" ? ", page scaled " + sc : ""})`);
  }
  fs.rmSync(tmp, { recursive: true, force: true });
}
main();
