#!/usr/bin/env python3
"""Build the 'Mindmaps for the FRCA' static website into ./site

Usage:  python3 build_site.py
Inputs: mindmaps_json/*.json, mindmaps_pdf/*.pdf, site_sections.json (PMC id -> [section, subsection])
Output: site/index.html (landing), site/maps.html (master index), site/assets/*, site/maps/*.pdf
Re-run after adding mindmaps; anything not in site_sections.json is listed under "Other".
"""
import hashlib, html, json, os, re, shutil, zipfile

KOFI_URL = "https://ko-fi.com/M1W32BNCA0"
SITE_TITLE = "Mindmaps for the FRCA"

ROOT = os.path.dirname(os.path.abspath(__file__))
JSON_DIR, PDF_DIR, OUT = (os.path.join(ROOT, d) for d in ("mindmaps_json", "mindmaps_pdf", "site"))

# Sections follow the RCoA syllabus: basic sciences first, then the clinical domains and specialty units.
SECTIONS = [
    ("PHY", "Physiology & Anatomy", "Applied basic sciences: respiratory, cardiovascular, acid–base, muscle and more.", {}),
    ("PH", "Pharmacology", "Drug actions, pharmacokinetics and key anaesthetic drug groups.", {}),
    ("EQ", "Physics, Clinical Measurement & Equipment", "Physics, electrical safety, monitoring, vascular access and imaging.", {}),
    ("ST", "Statistics & Research Methods", "Inference, study design, Bayesian thinking and qualitative methods.", {}),
    ("PO", "Perioperative Medicine", "Assessment, optimisation and managing comorbidity around surgery.",
     {"A": "Assessment, risk & optimisation", "C": "Comorbidities & medical conditions", "B": "Blood, iron & coagulation"}),
    ("AW", "Airway Management", "Assessment, techniques, difficult and emergency airway, extubation.", {}),
    ("GA", "General Anaesthesia & Complications", "Awareness, allergy, hyperthermia, PONV, hypothermia and other complications.", {}),
    ("RA", "Regional Anaesthesia", "Principles, safety and specific neuraxial, truncal and limb blocks.",
     {"P": "Principles, safety & outcomes", "N": "Neuraxial", "T": "Truncal & abdominal wall blocks",
      "L": "Head, neck & limb blocks", "C": "Paediatric regional anaesthesia"}),
    ("PN", "Pain Medicine", "Acute, chronic and interventional pain management and pain science.",
     {"A": "Acute & perioperative pain", "C": "Chronic pain conditions & management",
      "I": "Interventional & neuromodulation", "M": "Mechanisms & pain science"}),
    ("OB", "Obstetric Anaesthesia", "Labour analgesia, operative delivery, emergencies and maternal medicine.",
     {"L": "Labour analgesia & operative obstetrics", "E": "Obstetric emergencies & haemorrhage",
      "M": "Maternal medicine & critical care", "Q": "Quality, safety & patient experience"}),
    ("PA", "Paediatric Anaesthesia", "Neonates to adolescents: airway, cardiac, surgical and critical care.",
     {"N": "Neonates & infants", "A": "Airway & respiratory", "C": "Cardiac", "S": "Surgery & specialties",
      "P": "Perioperative care", "D": "Conditions & syndromes", "R": "Critical care & resuscitation"}),
    ("CT", "Cardiothoracic Anaesthesia", "Cardiac surgery, bypass, structural interventions and thoracic surgery.",
     {"C": "Cardiac", "T": "Thoracic"}),
    ("NE", "Neuroanaesthesia & Neurocritical Care", "Neurosurgery, neuroradiology, brain monitoring and imaging.", {}),
    ("SP", "Surgical Specialties & Remote Sites", "Anaesthesia for specific surgical specialties and outside theatre.",
     {"G": "General, abdominal & HPB", "O": "Orthopaedics", "H": "Head & neck, ENT & eyes", "V": "Vascular",
      "U": "Urology, gynaecology & surgical oncology", "P": "Plastics, breast & burns", "T": "Transplantation",
      "R": "Remote sites & sedation"}),
    ("IC", "Intensive Care Medicine", "Organ support, sepsis, ventilation, ultrasound and end-of-life care.",
     {"R": "Respiratory failure & ventilation", "S": "Shock, sepsis & infection", "Y": "Organ systems & therapies",
      "U": "Ultrasound & echocardiography", "D": "Decision-making, scoring & organ donation"}),
    ("RS", "Resuscitation, Trauma & Transfer", "Resuscitation guidelines, major trauma, prehospital care and transfer.", {}),
    ("GL", "Global Health & Environmental Medicine", "Tropical medicine, low-resource settings, altitude, diving and sustainability.", {}),
    ("NA", "National Audits & Reports", "RCoA National Audit Projects and the latest MBRRACE-UK maternal deaths report.",
     {"N": "National Audit Projects (NAPs)", "M": "MBRRACE-UK maternal reports"}),
    ("PR", "Professional Practice", "Safety and quality, human factors, education, ethics and law.",
     {"S": "Safety, quality & human factors", "E": "Education & training", "L": "Ethics, law & wellbeing"}),
]

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img" aria-label="Mindmaps for the FRCA logo">
<g fill="none" stroke-width="3" stroke-linecap="round">
<path d="M34 50 Q28 36 26 34" stroke="#c4562b"/><path d="M31 60 H18" stroke="#2a9d8f"/><path d="M34 70 Q28 84 26 86" stroke="#e0a43a"/>
<path d="M86 50 Q92 36 94 34" stroke="#2a9d8f"/><path d="M89 60 H102" stroke="#e0a43a"/><path d="M86 70 Q92 84 94 86" stroke="#c4562b"/>
</g>
<g stroke-width="2.5"><rect x="12" y="27" width="20" height="13" rx="4" fill="#fff" stroke="#c4562b"/>
<rect x="4" y="53.5" width="20" height="13" rx="4" fill="#fff" stroke="#2a9d8f"/>
<rect x="12" y="80" width="20" height="13" rx="4" fill="#fff" stroke="#e0a43a"/>
<rect x="88" y="27" width="20" height="13" rx="4" fill="#fff" stroke="#2a9d8f"/>
<rect x="96" y="53.5" width="20" height="13" rx="4" fill="#fff" stroke="#e0a43a"/>
<rect x="88" y="80" width="20" height="13" rx="4" fill="#fff" stroke="#c4562b"/></g>
<circle cx="60" cy="60" r="29" fill="#14213d"/>
<path d="M39 69 H46 L49.5 52.5 Q50.5 50.5 52.5 50.4 L66 48.8 Q68.3 48.6 68.8 51 L71 69 H81" fill="none" stroke="#fff" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>
</svg>"""

KOFI_CUP = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M4 5h13a1 1 0 0 1 1 1v1h1.5A3.5 3.5 0 0 1 23 10.5v.5a4 4 0 0 1-4 4h-1.1A6 6 0 0 1 12 19H9a6 6 0 0 1-6-6V6a1 1 0 0 1 1-1Zm14 4v4h1a2 2 0 0 0 2-2v-.5A1.5 1.5 0 0 0 19.5 9H18Zm-7.6.6c-.9-.9-2.4-.9-3.2 0-.9.9-.9 2.3 0 3.2l3.3 3.2 3.3-3.2c.9-.9.9-2.3 0-3.2-.9-.9-2.3-.9-3.2 0l-.1.1-.1-.1Z"/></svg>'

CSS = r"""
:root{--ink:#14213d;--muted:#5b6472;--paper:#f7f4ef;--card:#fff;--line:#e6e0d6;--accent:#c4562b;--teal:#2a9d8f;--gold:#e0a43a;--kofi:#ff5e5b;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:84px}
body{margin:0;font-family:var(--sans);color:var(--ink);background:var(--paper);line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:inherit}
.btn{display:inline-flex;align-items:center;gap:.55rem;padding:.85rem 1.6rem;border-radius:999px;font-weight:600;font-size:1.05rem;text-decoration:none;transition:transform .15s,box-shadow .15s,background .15s}
.btn:hover{transform:translateY(-2px)}
.btn:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid var(--teal);outline-offset:3px}
.btn.primary{background:var(--ink);color:#fff;box-shadow:0 8px 24px rgba(20,33,61,.25)}
.btn.primary:hover{background:#1f3158;box-shadow:0 12px 28px rgba(20,33,61,.3)}
.btn.kofi{background:var(--kofi);color:#fff;box-shadow:0 8px 24px rgba(255,94,91,.25)}
.btn.kofi:hover{background:#ff4744}
.btn.small{padding:.45rem .95rem;font-size:.9rem;box-shadow:none}
/* landing */
.landing{min-height:100vh;display:flex;flex-direction:column;
background:radial-gradient(circle at 15% 20%,rgba(42,157,143,.10),transparent 40%),radial-gradient(circle at 85% 80%,rgba(196,86,43,.10),transparent 42%),
radial-gradient(rgba(20,33,61,.07) 1px,transparent 1px) 0 0/22px 22px,var(--paper)}
.hero{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:3rem 1.5rem 2rem;max-width:760px;margin:0 auto}
.hero .logo{width:150px;height:150px;filter:drop-shadow(0 10px 20px rgba(20,33,61,.15));animation:float 6s ease-in-out infinite}
@keyframes float{50%{transform:translateY(-6px)}}
@media (prefers-reduced-motion:reduce){.hero .logo{animation:none}.btn:hover{transform:none}}
.hero h1{font-family:var(--serif);font-size:clamp(2.4rem,7vw,4.2rem);line-height:1.05;margin:1.4rem 0 .4rem;letter-spacing:-.5px}
.hero h1 em{font-style:italic;font-weight:400;color:var(--accent);font-size:.62em;display:block;margin:.25rem 0}
.lede{font-size:1.2rem;color:var(--muted);max-width:560px;margin:.8rem auto 2rem}
.actions{display:flex;gap:1rem;flex-wrap:wrap;justify-content:center}
.stats{list-style:none;display:flex;gap:2.2rem;justify-content:center;flex-wrap:wrap;padding:0;margin:2.6rem 0 0;color:var(--muted);font-size:.95rem}
.stats b{display:block;font-family:var(--serif);font-size:1.7rem;color:var(--ink)}
.fineprint{text-align:center;font-size:.82rem;color:var(--muted);padding:1.2rem 1.5rem 1.6rem;max-width:760px;margin:0 auto}
/* master page */
.topbar{position:sticky;top:0;z-index:10;background:rgba(247,244,239,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.topbar .in{max-width:1320px;margin:0 auto;display:flex;align-items:center;gap:1rem;padding:.7rem 1.25rem}
.brand{display:flex;align-items:center;gap:.6rem;text-decoration:none;font-family:var(--serif);font-weight:700;font-size:1.15rem;white-space:nowrap}
.brand img{width:40px;height:40px}
.search{flex:1;min-width:0;max-width:520px;margin-left:auto;position:relative}
.search input{width:100%;padding:.65rem 1rem .65rem 2.4rem;border:1px solid var(--line);border-radius:999px;font:inherit;background:#fff}
.search svg{position:absolute;left:.85rem;top:50%;transform:translateY(-50%);color:var(--muted)}
.layout{max-width:1320px;margin:0 auto;display:grid;grid-template-columns:270px 1fr;gap:2rem;padding:1.5rem 1.25rem 4rem}
.layout>*{min-width:0}
.toc{position:sticky;top:84px;align-self:start;max-height:calc(100vh - 100px);overflow:auto;font-size:.92rem}
.toc h2{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:.2rem 0 .6rem}
.toc ol{list-style:none;padding:0;margin:0}
.toc a{display:flex;justify-content:space-between;gap:.5rem;padding:.38rem .6rem;border-radius:8px;text-decoration:none}
.toc a:hover,.toc a.active{background:#fff;box-shadow:0 1px 3px rgba(20,33,61,.08)}
.toc .n{color:var(--muted);font-variant-numeric:tabular-nums}
.intro{margin:0 0 1.5rem;color:var(--muted)}
.intro h1{font-family:var(--serif);color:var(--ink);font-size:2rem;margin:0 0 .3rem}
section.sec{margin-bottom:2.6rem}
.sec>header{display:flex;align-items:baseline;gap:.75rem;border-bottom:2px solid var(--ink);padding-bottom:.4rem;margin-bottom:.4rem}
.sec h2{font-family:var(--serif);font-size:1.6rem;margin:0}
.sec h2 .num{color:var(--accent);font-size:.8em;margin-right:.35rem}
.sec .count{margin-left:auto;color:var(--muted);font-size:.9rem;white-space:nowrap}
.sec .desc{color:var(--muted);margin:.2rem 0 1rem;font-size:.95rem}
.sub h3{font-size:.8rem;text-transform:uppercase;letter-spacing:.07em;color:var(--teal);margin:1.2rem 0 .6rem}
.grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:.75rem}
.card{position:relative;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:10px;padding:.8rem .9rem .7rem;transition:box-shadow .15s,transform .15s}
.card:nth-child(3n+2){border-left-color:var(--accent)}.card:nth-child(3n){border-left-color:var(--gold)}
.card:hover{box-shadow:0 8px 20px rgba(20,33,61,.1);transform:translateY(-2px)}
.card a.map{text-decoration:none;font-weight:650;line-height:1.3;display:block}
.card a.map::after{content:"";position:absolute;inset:0}
.card .tag{display:block;color:var(--muted);font-size:.86rem;margin-top:.3rem;line-height:1.35}
.card .meta{display:flex;justify-content:space-between;align-items:center;margin-top:.55rem;font-size:.78rem;color:var(--muted)}
.card .src{position:relative;z-index:1;color:var(--muted);text-decoration:none;border-bottom:1px dotted}
.card .src:hover{color:var(--accent)}
.hidden{display:none!important}
#empty{padding:3rem 1rem;text-align:center;color:var(--muted)}
footer.site{border-top:1px solid var(--line);color:var(--muted);font-size:.82rem;text-align:center;padding:1.5rem}
@media (max-width:860px){.layout{grid-template-columns:1fr}.toc{position:static;max-height:none}
.toc ol{display:flex;gap:.4rem;overflow-x:auto;padding-bottom:.4rem}.toc li{flex:0 0 auto}.toc a{background:#fff;border:1px solid var(--line)}
.toc .n{display:none}.brand span{display:none}.topbar .kofi span{display:none}.topbar .in{gap:.6rem;padding:.6rem .9rem}.layout{padding:1rem .9rem 3rem}.search input{font-size:16px}}
.seg{display:inline-flex;background:#fff;border:1px solid var(--line);border-radius:999px;padding:3px;flex:0 0 auto}
.seg button{border:0;background:none;padding:.42rem .95rem;border-radius:999px;font:inherit;font-size:.9rem;font-weight:600;color:var(--muted);cursor:pointer}
.seg button.on{background:var(--ink);color:#fff}
#mm{display:none;position:fixed;left:0;right:0;bottom:0;top:62px;background:radial-gradient(rgba(20,33,61,.07) 1px,transparent 1px) 0 0/22px 22px,var(--paper)}
body.mapview #mm{display:block}body.mapview .layout,body.mapview footer.site{display:none}
#mmsvg{width:100%;height:100%;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none;font-family:var(--sans)}
#mm.dragging #mmsvg{cursor:grabbing}#mmsvg .serif{font-family:var(--serif)}
.mm-sec,.mm-sub{cursor:pointer}.mm-sec:hover rect:first-child{filter:brightness(1.1)}.mm-sub:hover rect{fill:#faf7f2}
.mm-leaf text{fill:var(--ink)}.mm-leaf .hit{fill:transparent}.mm-leaf:hover .hit{fill:#fff}.mm-leaf:hover text{fill:var(--accent);text-decoration:underline}
.mm-sec:focus,.mm-sub:focus{outline:none}.mm-sec:focus-visible rect:first-child,.mm-sub:focus-visible rect{stroke:var(--ink);stroke-width:3}
.mm-ctrl{position:absolute;right:16px;bottom:16px;display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.mm-ctrl button{border:1px solid var(--line);background:#fff;border-radius:10px;padding:.45rem .75rem;font:inherit;font-size:.88rem;font-weight:600;color:var(--ink);cursor:pointer;box-shadow:0 2px 6px rgba(20,33,61,.08)}
.mm-ctrl button:hover{border-color:var(--ink)}
.mm-hint{position:absolute;left:16px;bottom:16px;font-size:.82rem;color:var(--muted);background:rgba(247,244,239,.85);padding:.3rem .6rem;border-radius:8px}
.mm-hint{transition:opacity .4s}.mm-hint.gone{opacity:0;pointer-events:none}
.dl{display:inline-flex;align-items:center;gap:.35rem;font-size:.82rem;font-weight:600;color:var(--teal);text-decoration:none;border:1px solid currentColor;border-radius:999px;padding:.22rem .7rem;white-space:nowrap;align-self:center}
.dl:hover{background:var(--teal);color:#fff}
.notice{margin:1.4rem 0 0;display:grid;gap:.6rem;text-align:left;max-width:640px;font-size:.93rem}
.notice p{margin:0;display:flex;gap:.7rem;align-items:flex-start;padding:.8rem 1rem;border-radius:12px;background:#fff;border:1px solid var(--line)}
.notice svg{flex:0 0 auto;margin-top:.1rem}.notice a{font-weight:600;color:var(--ink)}
.notice .warn{border-left:4px solid var(--gold)}.notice .warn svg{color:var(--gold)}
.notice .read{border-left:4px solid var(--teal)}.notice .read svg{color:var(--teal)}
.hero .notice{margin-top:2.4rem}
a.mail{white-space:nowrap;color:inherit;font-weight:600}a.mail svg{display:inline-block;vertical-align:-.2em;margin:0 .3em 0 .1em}
.notice a.mail svg{margin-top:0}
.mission{margin:2.4rem auto 0;max-width:640px;text-align:left;background:#fff;border:1px solid var(--line);border-radius:16px;padding:1.3rem 1.5rem}
.mission h2{font-family:var(--serif);font-size:1.35rem;margin:0 0 .6rem}.mission p{margin:0 0 .7rem;line-height:1.6}.mission p:last-child{margin:0}.mission a{color:var(--ink);font-weight:600}
.alt{margin:1.2rem 0 0;color:var(--muted)}.alt a{color:var(--ink);font-weight:600}
@media (max-width:860px){.mm-hint{display:none}.seg button{padding:.38rem .6rem;font-size:.82rem}.sec>header{flex-wrap:wrap}}
"""

JS = r"""
const q=document.getElementById('q'),cards=[...document.querySelectorAll('.card')],empty=document.getElementById('empty');
function filter(){const t=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let total=0;
 cards.forEach(c=>{const ok=t.every(w=>c.dataset.q.includes(w));c.classList.toggle('hidden',!ok)});
 document.querySelectorAll('.sub').forEach(s=>s.classList.toggle('hidden',!s.querySelector('.card:not(.hidden)')));
 document.querySelectorAll('section.sec').forEach(s=>{const n=s.querySelectorAll('.card:not(.hidden)').length;total+=n;
  s.classList.toggle('hidden',!n);s.querySelector('.count').textContent=n+(n===1?' map':' maps');
  const l=document.querySelector('.toc a[href="#'+s.id+'"]');if(l){l.parentElement.classList.toggle('hidden',!n);l.querySelector('.n').textContent=n}});
 empty.classList.toggle('hidden',total>0)}
q.addEventListener('input',filter);
document.addEventListener('keydown',e=>{if(e.key==='/'&&document.activeElement!==q){e.preventDefault();q.focus()}if(e.key==='Escape'){q.value='';filter()}});
const links=[...document.querySelectorAll('.toc a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){links.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id))}}),{rootMargin:'-90px 0px -70% 0px'});
document.querySelectorAll('section.sec').forEach(s=>io.observe(s));
"""

REPORT_EMAIL = "c_johnstone@hotmail.co.uk"
BJAED_URL = "https://www.bjaed.org"
DISCLAIMER = ("An independent revision resource. Not affiliated with or endorsed by the Royal College of Anaesthetists "
              "or BJA Education. The content has not been verified and may contain errors. Each mindmap summarises a "
              "published article or national report; always check the original source and current guidance before applying "
              "anything in clinical practice.")
MAIL_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Zm1 2.4V17h16V7.4l-8 5.3-8-5.3ZM5.6 7 12 11.3 18.4 7H5.6Z"/></svg>'
MAILTO = (f'<a class="mail" href="mailto:{REPORT_EMAIL}?subject=Mindmaps%20for%20the%20FRCA%20-%20issue">'
          f'{MAIL_ICON}{REPORT_EMAIL}</a>')
FOOTER = f'{html.escape(DISCLAIMER)} Report issues to {MAILTO}.'
WARN_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 2 1 21h22L12 2Zm0 4.2L19.5 19h-15L12 6.2ZM11 10v5h2v-5h-2Zm0 6v2h2v-2h-2Z"/></svg>'
BOOK_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v16H6.5a.5.5 0 0 0 0 1H20v3H6.5A2.5 2.5 0 0 1 4 19.5v-15ZM6.5 4a.5.5 0 0 0-.5.5v12.55c.16-.03.33-.05.5-.05H18V4H6.5Z"/></svg>'
WARN_P = (f'<p class="warn">{WARN_ICON}<span><strong>Not verified.</strong> These mindmaps have not been '
          f'checked or peer reviewed and may contain errors. Spotted a problem? Email '
          f'{MAILTO}.</span></p>')
READ_P = (f'<p class="read">{BOOK_ICON}<span><strong>Read the originals.</strong> Most mindmaps are drawn from BJA Education '
          f'articles. <a href="{BJAED_URL}" target="_blank" rel="noopener">Join BJA Education</a> for the full articles, '
          f'MCQs and CPD, and support the authors who wrote them.</span></p>')
NOTICE = f'<div class="notice">{WARN_P}{READ_P}</div>'

MISSION = (f'<section class="mission" aria-labelledby="mission-h"><h2 id="mission-h">About this project</h2>'
           f'<p>The original Mindmaps for the FRCA site has been decommissioned. In its place, this new site has been rebuilt '
           f'with the help of AI. The original content has been refactored into a consistent one-page format, and hundreds of '
           f'new mindmaps have been added from BJA Education articles, the National Audit Projects and MBRRACE-UK.</p>'
           f'<p>The aim is unchanged: to make the breadth of the FRCA syllabus quicker to understand and revise, and to keep it '
           f'free for every trainee. Building and updating the mindmaps with AI eats a lot of tokens, though, so if you find '
           f'the site useful, I would be very grateful for any donation via <a href="{KOFI_URL}" target="_blank" rel="noopener">Ko-fi</a>.</p>'
           f'<p>AI has made this scale possible, but it also means I have not been able to verify every mindmap for accuracy. '
           f'Please use them as a revision aid and a route into the original sources, not as a definitive reference. If you '
           f'spot an error, email {MAILTO} and I will put it right.</p></section>')

e = lambda s: html.escape(str(s), quote=True)


def slug(title, pmc):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:70].rstrip("-")
    return f"{s}-{pmc.lower()}"


def head(title, desc):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css"></head>"""


def load_maps():
    sections = json.load(open(os.path.join(ROOT, "site_sections.json")))
    maps = []
    for f in sorted(os.listdir(JSON_DIR)):
        if not f.endswith(".json"):
            continue
        m = re.search(r"\((PMC\d+|[A-Z][A-Z0-9-]+)\)\.json$", f)
        pdf = os.path.join(PDF_DIR, f[:-5] + ".pdf")
        if not m or not os.path.exists(pdf):
            print("skip (no id or PDF):", f)
            continue
        d = json.load(open(os.path.join(JSON_DIR, f)))
        pmc = m.group(1)
        sec = sections.get(pmc, ["OT"])
        maps.append(dict(pmc=pmc, title=d["title"], tagline=d.get("tagline", ""), doi=d.get("doi", ""), url=d.get("url", ""),
                         source=d.get("source", "BJA Education"), citation=d.get("citation", ""), year=f[:4], pdf=pdf, slug=slug(d["title"], pmc),
                         sec=sec[0], sub=sec[1] if len(sec) > 1 else ""))
    return maps


def copy_pdfs(maps):
    dest = os.path.join(OUT, "maps")
    os.makedirs(dest, exist_ok=True)
    keep = set()
    for m in maps:
        target = os.path.join(dest, m["slug"] + ".pdf")
        keep.add(os.path.basename(target))
        if not os.path.exists(target) or os.path.getmtime(target) < os.path.getmtime(m["pdf"]):
            shutil.copy2(m["pdf"], target)
    for f in os.listdir(dest):  # remove stale copies
        if f not in keep:
            os.remove(os.path.join(dest, f))


def card(m):
    q = e(f"{m['title']} {m['tagline']} {m['year']}".lower())
    link = f'https://doi.org/{m["doi"]}' if m["doi"] else m["url"]
    src = (f'<a class="src" href="{e(link)}" target="_blank" rel="noopener" '
           f'title="{e(m["citation"])}">Source ↗</a>') if link else ""
    return (f'<li class="card" data-q="{q}"><a class="map" href="maps/{m["slug"]}.pdf" target="_blank" rel="noopener">'
            f'{e(m["title"])}</a><span class="tag">{e(m["tagline"])}</span>'
            f'<div class="meta"><span>{e(m["source"])} · {m["year"]}</span>{src}</div></li>')


def sort_key(m):
    return re.sub(r"^(the|a|an)\s+|[‘’'\"]", "", m["title"].lower())


DL_ICON = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M11 3h2v9.6l3.3-3.3 1.4 1.4L12 16.4 6.3 10.7l1.4-1.4 3.3 3.3V3ZM4 18h16v2H4z"/></svg>'


def fname(t):
    return re.sub(r'[\\/:*?"<>|]+', "-", t).strip()[:120]


def make_zip(name, entries):
    """entries: [(arcname, source_path)]. Rebuilt only when contents change. Returns (href, bytes)."""
    d = os.path.join(OUT, "downloads")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name)
    sig = hashlib.sha1(json.dumps([(a, os.path.getsize(p), int(os.path.getmtime(p))) for a, p in entries]).encode()).hexdigest()
    man_path = os.path.join(d, ".manifest.json")
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    if man.get(name) != sig or not os.path.exists(path):
        with zipfile.ZipFile(path + ".tmp", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for a, p in entries:
                z.write(p, a)
        os.replace(path + ".tmp", path)
        man[name] = sig
        json.dump(man, open(man_path, "w"), indent=0)
    return "downloads/" + name, os.path.getsize(path)


def mb(n):
    return f"{n / 1e6:.1f} MB" if n < 1e7 else f"{n / 1e6:.0f} MB"


def build_maps_page(maps):
    secs = list(SECTIONS)
    known = {s[0] for s in secs}
    if any(m["sec"] not in known for m in maps):
        secs.append(("OT", "Other", "Recently added mindmaps not yet assigned to a section.", {}))
        for m in maps:
            if m["sec"] not in known:
                m["sec"], m["sub"] = "OT", ""
    toc, body, mmdata, zips = [], [], [], set()
    for i, (code, name, desc, subs) in enumerate(secs, 1):
        items = sorted([m for m in maps if m["sec"] == code], key=sort_key)
        if not items:
            continue
        sid = "s-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        toc.append(f'<li><a href="#{sid}"><span>{e(name)}</span><span class="n">{len(items)}</span></a></li>')
        groups = []
        if subs:
            for sc, sname in subs.items():
                g = [m for m in items if m["sub"] == sc]
                if g:
                    groups.append((sname, g))
            rest = [m for m in items if m["sub"] not in subs]
            if rest:
                groups.append(("Other", rest))
        else:
            groups.append(("", items))
        folder = f"{i:02d} {fname(name)}"
        entries = [(f"{folder}/{fname(gn) + '/' if gn else ''}{fname(m['title'])} ({m['year']}).pdf", m["pdf"])
                   for gn, g in groups for m in g]
        zhref, zsize = make_zip(f"frca-mindmaps-{sid[2:]}.zip", entries)
        zips.add(os.path.basename(zhref))
        mmdata.append({"n": name, "s": [{"n": gn, "m": [{"t": m["title"], "u": f"maps/{m['slug']}.pdf", "g": m["tagline"]}
                                                       for m in g]} for gn, g in groups]})
        inner = "".join(
            f'<div class="sub">{f"<h3>{e(gn)}</h3>" if gn else ""}<ul class="grid">{"".join(card(m) for m in g)}</ul></div>'
            for gn, g in groups)
        body.append(f'<section class="sec" id="{sid}"><header><h2><span class="num">{i:02d}</span>{e(name)}</h2>'
                    f'<span class="count">{len(items)} maps</span><a class="dl" href="{zhref}" download title="Download all {len(items)} PDFs in this section">{DL_ICON}ZIP · {mb(zsize)}</a></header><p class="desc">{e(desc)}</p>{inner}</section>')
    for f in os.listdir(os.path.join(OUT, "downloads")):  # remove zips for sections that no longer exist
        if f.endswith(".zip") and f not in zips:
            os.remove(os.path.join(OUT, "downloads", f))
    mmjson = json.dumps(mmdata, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    search_icon = ('<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" '
                   'd="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg>')
    page = head(f"All mindmaps · {SITE_TITLE}", f"{len(maps)} one-page mindmaps for FRCA revision, organised by the RCoA syllabus.") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="seg" role="group" aria-label="View"><button data-view="list" class="on" aria-pressed="true">List</button><button data-view="map" aria-pressed="false">Mindmap</button></div>
<label class="search">{search_icon}<input id="q" type="search" aria-label="Search mindmaps" placeholder="Search {len(maps)} mindmaps… (press /)" autocomplete="off"></label>
<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a>
</div></div>
<div class="layout"><nav class="toc" aria-label="Sections"><h2>Syllabus sections</h2><ol>{"".join(toc)}</ol></nav>
<main><div class="intro"><h1>All mindmaps</h1><p>{len(maps)} one-page summaries of BJA Education articles and national reports, grouped by RCoA syllabus area. Click a title to open the A4 PDF, or download a whole section as a ZIP.</p><div class="notice">{READ_P}</div></div>
{"".join(body)}<p id="empty" class="hidden">No mindmaps match your search.</p></main></div>
<footer class="site">{FOOTER}</footer>
<div id="mm"><svg id="mmsvg" role="application" aria-label="Mindmap of all mindmaps"></svg>
<div class="mm-hint">Click a branch to expand · drag to pan · pinch or ⌘/Ctrl + scroll to zoom</div>
<div class="mm-ctrl"><button data-act="expand">Expand all</button><button data-act="collapse">Collapse all</button><button data-act="fit">Fit</button><button data-act="out" aria-label="Zoom out">−</button><button data-act="in" aria-label="Zoom in">+</button></div></div>
<script type="application/json" id="mmdata">{mmjson}</script>
<script>{JS}</script><script src="assets/mindmap.js"></script></body></html>"""
    return page, sum(1 for s in secs if any(m["sec"] == s[0] for m in maps))


def build_landing(n_maps, n_secs, years):
    return head(SITE_TITLE, f"{n_maps} one-page visual summaries of BJA Education articles and national reports for FRCA revision, organised by the RCoA syllabus.") + f"""
<body class="landing"><main class="hero">
<img class="logo" src="assets/logo.svg" alt="{SITE_TITLE} logo">
<h1>Mindmaps <em>for the</em> FRCA</h1>
<p class="lede">One-page visual summaries of BJA Education articles, NAPs and MBRRACE, arranged by the RCoA syllabus. Built for revision on the go.</p>
<div class="actions"><a class="btn primary" href="maps.html">Enter <span aria-hidden="true">→</span></a>
<a class="btn kofi" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}Support on Ko-fi</a></div>
<p class="alt">or <a href="maps.html?view=mindmap">explore everything as one giant mindmap →</a></p>
<ul class="stats"><li><b>{n_maps}</b>mindmaps</li><li><b>{n_secs}</b>syllabus sections</li><li><b>{years}</b>publications</li></ul>
{MISSION}
<div class="notice">{READ_P}</div></main><p class="fineprint">{FOOTER}</p></body></html>"""


def main():
    maps = load_maps()
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    open(os.path.join(OUT, "assets", "logo.svg"), "w").write(LOGO_SVG)
    open(os.path.join(OUT, "assets", "style.css"), "w").write(CSS.strip() + "\n")
    shutil.copy(os.path.join(ROOT, "site_mindmap.js"), os.path.join(OUT, "assets", "mindmap.js"))
    copy_pdfs(maps)
    page, n_secs = build_maps_page(maps)
    open(os.path.join(OUT, "maps.html"), "w").write(page)
    yrs = sorted({m["year"] for m in maps})
    open(os.path.join(OUT, "index.html"), "w").write(build_landing(len(maps), n_secs, f"{yrs[0]}–{yrs[-1]}"))
    other = [m["title"] for m in maps if m["sec"] == "OT"]
    print(f"Built {len(maps)} maps in {n_secs} sections -> {OUT}")
    if other:
        print("Unassigned (shown under 'Other'):", *other, sep="\n  ")


if __name__ == "__main__":
    main()
