#!/usr/bin/env python3
"""Build the 'Mindmaps for the FRCA' static website into ./site

Usage:  python3 build_site.py
Inputs: mindmaps_json/*.json, mindmaps_pdf/*.pdf, site_sections.json (PMC id -> [section, subsection])
Output: site/index.html (landing), site/maps.html (master index), site/assets/*, site/maps/*.pdf
Re-run after adding mindmaps; anything not in site_sections.json is listed under "Other".
"""
import hashlib, html, json, os, re, shutil, zipfile
from urllib.parse import quote

KOFI_URL = "https://ko-fi.com/M1W32BNCA0"
SITE_TITLE = "Mindmaps for the FRCA"
SITE_URL = "https://mindmaps-for-the-frca.onrender.com"
GOATCOUNTER = "https://frcamindmaps.goatcounter.com/count"
# Page views plus click events (PDF/ZIP downloads, sources, Ko-fi, issue reports). No cookies.
GC_HEAD = (f'<script data-goatcounter="{GOATCOUNTER}" async src="https://gc.zgo.at/count.js"></script>'
           """<script>function gcEvent(p,t){try{window.goatcounter&&goatcounter.count&&goatcounter.count({path:p,title:t||p,event:true})}catch(e){}}
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a');if(!a)return;const h=a.getAttribute('href')||'',f=h.split('/').pop();
if(/\\.pdf$/.test(h))gcEvent('pdf/'+f.replace(/\\.pdf$/,''),'PDF download');
else if(/\\.zip$/.test(h))gcEvent('zip/'+f.replace(/\\.zip$/,''),'Section ZIP download');
else if(h.indexOf('ko-fi.com')>-1)gcEvent('kofi','Ko-fi click');
else if(h.indexOf('mailto:')===0){const cd=a.closest('.card');gcEvent('report/'+(cd?cd.dataset.s:(location.pathname.split('/').pop().replace(/\\.html$/,'')||'home')),'Report an issue')}
else if(/doi\\.org|npeu\\.ox\\.ac\\.uk/.test(h))gcEvent('source/'+h.replace(/^https?:\\/\\//,'').slice(0,80),'Original source');
else if(a.closest('.lk'))gcEvent('link/'+a.hostname.replace(/^www\\./,''),'Useful link')
else if(h.indexOf('bjaed.org')>-1)gcEvent('bjaed','BJA Education link')},true)</script>""")

ROOT = os.path.dirname(os.path.abspath(__file__))
JSON_DIR, PDF_DIR, OUT = (os.path.join(ROOT, d) for d in ("mindmaps_json", "mindmaps_pdf", "site"))

# Sections follow the RCoA syllabus: basic sciences first, then the clinical domains and specialty units.
SECTIONS = [
    ("PRI", "Primary FRCA Core Topics", "Syllabus-based summaries of the Primary FRCA basic sciences: physiology, pharmacology, physics, anatomy and statistics.",
     {"P": "Physiology", "D": "Pharmacology", "M": "Physics, clinical measurement & equipment", "A": "Anatomy", "S": "Statistics & evidence"}),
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
<circle cx="60" cy="60" r="29" fill="#14213d" stroke="#ffffff" stroke-opacity=".55" stroke-width="2"/>
<path d="M39 69 H46 L49.5 52.5 Q50.5 50.5 52.5 50.4 L66 48.8 Q68.3 48.6 68.8 51 L71 69 H81" fill="none" stroke="#fff" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>
</svg>"""
HERO_LOGO = (LOGO_SVG.replace('<svg ','<svg class="logo" ',1)
  .replace('<g fill="none"','<g class="br" fill="none"',1)
  .replace('<g stroke-width="2.5">','<g class="bx" stroke-width="2.5">',1)
  .replace('<path d="M39 69','<path class="capno" pathLength="1" d="M39 69',1))
HERO_LOGO = HERO_LOGO.replace('<path d=','<path pathLength="1" d=')  # branch paths


KOFI_CUP = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M4 5h13a1 1 0 0 1 1 1v1h1.5A3.5 3.5 0 0 1 23 10.5v.5a4 4 0 0 1-4 4h-1.1A6 6 0 0 1 12 19H9a6 6 0 0 1-6-6V6a1 1 0 0 1 1-1Zm14 4v4h1a2 2 0 0 0 2-2v-.5A1.5 1.5 0 0 0 19.5 9H18Zm-7.6.6c-.9-.9-2.4-.9-3.2 0-.9.9-.9 2.3 0 3.2l3.3 3.2 3.3-3.2c.9-.9.9-2.3 0-3.2-.9-.9-2.3-.9-3.2 0l-.1.1-.1-.1Z"/></svg>'

CSS = r"""
:root{--ink:#14213d;--muted:#5b6472;--paper:#f7f4ef;--card:#fff;--line:#e6e0d6;--accent:#c4562b;--teal:#2a9d8f;--gold:#e0a43a;--kofi:#ff5e5b;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
--soft:#faf7f2;--tipbg:#fffaf0;--donebg:#f3faf8;--doneink:#3b5a55;--track:#e9e3d8;--ring:#c9c2b6;--glass:rgba(247,244,239,.92);--dot:rgba(20,33,61,.07);
--pri-bg:#14213d;--pri-fg:#fff;--pri-hover:#1f3158;--root:#14213d;color-scheme:light}
:root[data-theme="dark"]{--ink:#e6eaf2;--muted:#9ba5b6;--paper:#0e1420;--card:#172033;--line:#28324a;--accent:#ee8a5f;--teal:#45c2b3;--gold:#eab65c;
--soft:#1e2940;--tipbg:#231f16;--donebg:#12302d;--doneink:#a9d9cf;--track:#28324a;--ring:#4a5670;--glass:rgba(14,20,32,.9);--dot:rgba(255,255,255,.05);
--pri-bg:#e6eaf2;--pri-fg:#0e1420;--pri-hover:#ffffff;--root:#2a3a60;color-scheme:dark}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--ink:#e6eaf2;--muted:#9ba5b6;--paper:#0e1420;--card:#172033;--line:#28324a;--accent:#ee8a5f;--teal:#45c2b3;--gold:#eab65c;
--soft:#1e2940;--tipbg:#231f16;--donebg:#12302d;--doneink:#a9d9cf;--track:#28324a;--ring:#4a5670;--glass:rgba(14,20,32,.9);--dot:rgba(255,255,255,.05);
--pri-bg:#e6eaf2;--pri-fg:#0e1420;--pri-hover:#ffffff;--root:#2a3a60;color-scheme:dark}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:124px}
body{margin:0;font-family:var(--sans);color:var(--ink);background:var(--paper);line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:inherit}
.btn{display:inline-flex;align-items:center;gap:.55rem;padding:.85rem 1.6rem;border-radius:999px;font-weight:600;font-size:1.05rem;text-decoration:none;transition:transform .15s,box-shadow .15s,background .15s}
.btn:hover{transform:translateY(-2px)}
.btn:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid var(--teal);outline-offset:3px}
.btn.primary{background:var(--pri-bg);color:var(--pri-fg);box-shadow:0 8px 24px rgba(20,33,61,.25)}
.btn.primary:hover{background:var(--pri-hover);box-shadow:0 12px 28px rgba(20,33,61,.3)}
.btn.kofi{background:var(--kofi);color:#fff;box-shadow:0 8px 24px rgba(255,94,91,.25)}
.btn.kofi:hover{background:#ff4744}
.btn.small{padding:.45rem .95rem;font-size:.9rem;box-shadow:none}
/* landing */
.landing{min-height:100vh;display:flex;flex-direction:column;
background:radial-gradient(circle at 15% 20%,rgba(42,157,143,.10),transparent 40%),radial-gradient(circle at 85% 80%,rgba(196,86,43,.10),transparent 42%),
radial-gradient(var(--dot) 1px,transparent 1px) 0 0/22px 22px,var(--paper)}
.hero{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:3rem 1.5rem 2rem;max-width:760px;margin:0 auto}
.hero .logo{width:150px;height:150px;filter:drop-shadow(0 10px 20px rgba(20,33,61,.15));overflow:visible}
@media (prefers-reduced-motion:no-preference){
.hero .logo .br path{stroke-dasharray:1;stroke-dashoffset:1;animation:lgdraw .7s ease-out .2s forwards}
.hero .logo .bx rect{opacity:0;transform-box:fill-box;transform-origin:center;transform:scale(.4);animation:lgpop .4s ease-out forwards}
.hero .logo .bx rect:nth-child(1){animation-delay:.8s}.hero .logo .bx rect:nth-child(2){animation-delay:.9s}.hero .logo .bx rect:nth-child(3){animation-delay:1s}
.hero .logo .bx rect:nth-child(4){animation-delay:.85s}.hero .logo .bx rect:nth-child(5){animation-delay:.95s}.hero .logo .bx rect:nth-child(6){animation-delay:1.05s}
.hero .logo .capno{stroke-dasharray:1;stroke-dashoffset:1;animation:lgcapno 4s linear 1.2s infinite backwards}
}
@keyframes lgdraw{to{stroke-dashoffset:0}}@keyframes lgpop{to{opacity:1;transform:scale(1)}}
@keyframes lgcapno{0%{stroke-dashoffset:1;opacity:1}60%{stroke-dashoffset:0}90%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}
@media (prefers-reduced-motion:reduce){.btn:hover{transform:none}}
.hero h1{font-family:var(--serif);font-size:clamp(2.4rem,7vw,4.2rem);line-height:1.05;margin:1.4rem 0 .4rem;letter-spacing:-.5px}
.hero h1 em{font-style:italic;font-weight:400;color:var(--accent);font-size:.62em;display:block;margin:.25rem 0}
.lede{font-size:1.2rem;color:var(--muted);max-width:560px;margin:.8rem auto 2rem}
.actions{display:flex;gap:1rem;flex-wrap:wrap;justify-content:center}
.stats{list-style:none;display:flex;gap:2.2rem;justify-content:center;flex-wrap:wrap;padding:0;margin:2.6rem 0 0;color:var(--muted);font-size:.95rem}
.stats b{display:block;font-family:var(--serif);font-size:1.7rem;color:var(--ink)}
.fineprint{text-align:center;font-size:.82rem;color:var(--muted);padding:1.2rem 1.5rem 1.6rem;max-width:760px;margin:0 auto}
/* master page */
.topbar{position:sticky;top:0;z-index:10;background:var(--glass);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.topbar .in{max-width:1320px;margin:0 auto;display:flex;align-items:center;gap:1rem;padding:.7rem 1.25rem}
.brand{display:flex;align-items:center;gap:.6rem;text-decoration:none;font-family:var(--serif);font-weight:700;font-size:1.15rem;white-space:nowrap}
.brand img{width:40px;height:40px}
.search{flex:1;min-width:0;max-width:520px;margin-left:auto;position:relative}
.search input{width:100%;padding:.65rem 1rem .65rem 2.4rem;border:1px solid var(--line);border-radius:999px;font:inherit;background:var(--card)}
.search svg{position:absolute;left:.85rem;top:50%;transform:translateY(-50%);color:var(--muted)}
.layout{max-width:1320px;margin:0 auto;display:grid;grid-template-columns:270px 1fr;gap:2rem;padding:1.5rem 1.25rem 4rem}
.layout>*{min-width:0}
.toc{position:sticky;top:122px;align-self:start;max-height:calc(100vh - 140px);overflow:auto;scrollbar-gutter:stable;padding-right:.5rem;font-size:.92rem}
.toc h2{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:.2rem 0 .6rem}
.toc ol{list-style:none;padding:0;margin:0}
.toc a{display:flex;justify-content:space-between;align-items:center;gap:.5rem;padding:.38rem .6rem;border-radius:8px;text-decoration:none}
.toc a:hover,.toc a.active{background:var(--card);box-shadow:0 1px 3px rgba(20,33,61,.08)}
.toc .n{color:var(--muted);font-variant-numeric:tabular-nums;flex:0 0 auto;min-width:1.6em;text-align:right}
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
.card{position:relative;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:10px;padding:.8rem .9rem .7rem;transition:box-shadow .15s,transform .15s;display:flex;flex-direction:column}
.card:nth-child(3n+2){border-left-color:var(--accent)}.card:nth-child(3n){border-left-color:var(--gold)}
.card:hover{box-shadow:0 8px 20px rgba(20,33,61,.1);transform:translateY(-2px)}
.card a.map{padding-right:1.9rem;text-decoration:none;font-weight:650;line-height:1.3;display:block}
.card a.map::after{content:"";position:absolute;inset:0}
.card .tag{display:block;color:var(--muted);font-size:.86rem;margin-top:.3rem;line-height:1.35}
.card .meta{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.35rem .7rem;margin-top:auto;padding-top:.55rem;font-size:.78rem;line-height:1;color:var(--muted)}
.card .meta .links{margin-left:auto}
.card .meta>span:first-child{white-space:nowrap}.card .links a{white-space:nowrap}
.card .links{position:relative;z-index:1;display:flex;align-items:center;gap:.8rem;height:18px}
.card .links a{color:var(--muted);text-decoration:underline dotted;text-underline-offset:3px}.card .links a:hover{color:var(--accent)}
.card .links a.rep{text-decoration:none;display:inline-flex;padding:0}.card .links a.rep svg{width:15px;height:15px}
.card .rv{position:absolute;top:.65rem;right:.65rem;z-index:1;display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;border:1.5px solid var(--ring);background:var(--card);color:transparent;cursor:pointer;padding:0}
.card .rv:hover{border-color:var(--teal);color:var(--teal)}.card .rv:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.card.done .rv{background:var(--teal);border-color:var(--teal);color:#fff}
.card a.map{padding-right:3.6rem}.card .st{position:absolute;top:.65rem;right:2.35rem;z-index:1;display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border:0;background:none;color:var(--ring);cursor:pointer;padding:0}
.card .st svg{width:20px;height:20px}.card .st:hover{color:var(--gold)}.card .st:focus-visible{outline:3px solid var(--teal);outline-offset:2px;border-radius:50%}
.card .st[aria-pressed="true"],.fstar[aria-pressed="true"],.acts .stb[aria-pressed="true"]{color:var(--gold)}.card .st[aria-pressed="true"] path,.fstar[aria-pressed="true"] path,.acts .stb[aria-pressed="true"] path{fill:currentColor}
.acts button.rvb.stb[aria-pressed="true"]{background:var(--card);border-color:var(--gold);color:var(--ink)}.acts button.rvb.stb[aria-pressed="true"] svg{color:var(--gold)}
.card .links a.nt{text-decoration:none;font-weight:650;color:var(--accent)}
.mynote{margin:1.4rem 0 .4rem;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;padding:.9rem 1.1rem}
.mynote h2{font-family:var(--serif);font-size:1.2rem;margin:0 0 .2rem}.mynote .nh{margin:0 0 .6rem;color:var(--muted);font-size:.86rem}
.mynote textarea{width:100%;box-sizing:border-box;font:inherit;font-size:.95rem;line-height:1.5;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:.6rem .7rem;resize:vertical;min-height:72px}
.mynote textarea:focus{outline:2px solid var(--teal);outline-offset:1px}.mynote .nst{margin:.3rem 0 0;font-size:.8rem;color:var(--muted);min-height:1em}.mynote .nprint{display:none}
@media print{.mynote.empty{display:none}.mynote .nh,.mynote textarea,.mynote .nst{display:none}.mynote .nprint{display:block;white-space:pre-wrap}}
.card .pk{display:inline-flex;align-items:center;gap:.3rem;cursor:pointer;color:var(--muted);white-space:nowrap}
.card .pk input{width:15px;height:15px;margin:0;border-radius:3px;accent-color:var(--accent);cursor:pointer}
.card .pk:hover{color:var(--accent)}.card.pick{outline:2px dashed var(--accent);outline-offset:2px}.card.pick .pk{color:var(--accent);font-weight:600}
.card.done{background:var(--donebg)}.card.done a.map{color:var(--doneink)}
.sec .rvn{color:var(--teal);font-size:.85rem;font-weight:600;white-space:nowrap;margin-left:auto}.sec .rvn:not([hidden])+.count{margin-left:0}
.prog{margin:1rem 0 0;max-width:640px}.prog .pt{display:flex;align-items:center;gap:.4rem;font-size:.93rem;color:var(--muted)}.prog b{color:var(--teal);font-size:1.05rem}
.prog label{margin-left:auto;display:flex;align-items:center;gap:.4rem;cursor:pointer;color:var(--ink);font-weight:600;font-size:.9rem}
.prog input{width:17px;height:17px;accent-color:var(--teal)}
.prog .pt{flex-wrap:wrap}.prog label.yf{font-weight:600}.prog .yf+label{margin-left:.9rem}.prog select{font:inherit;font-size:.88rem;font-weight:500;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.2rem .4rem;cursor:pointer}
.prog .bar{height:8px;border-radius:99px;background:var(--track);margin-top:.45rem;overflow:hidden}.prog .bar i{display:block;height:100%;width:0;background:var(--teal);border-radius:99px;transition:width .3s}
.acts button.rvb{display:inline-flex;align-items:center;gap:.4rem;padding:.5rem 1rem;border-radius:999px;border:1px solid var(--line);background:var(--card);font:inherit;font-weight:600;font-size:.92rem;color:var(--ink);cursor:pointer}
.acts button.rvb:hover{border-color:var(--teal)}.acts button.rvb[aria-pressed="true"]{background:var(--teal);border-color:var(--teal);color:#fff}
.hidden,[hidden]{display:none!important}
/* single map page */
.topbar .nav{margin-left:auto;display:flex;align-items:center;gap:.8rem}.topbar .nav>a.all{font-weight:600;text-decoration:none;font-size:.95rem}
.page{max-width:1100px;margin:0 auto;padding:1.4rem 1.25rem 3rem}
.crumbs{font-size:.86rem;color:var(--muted);margin:0 0 .8rem}.crumbs a{color:var(--muted)}
.page h1{font-family:var(--serif);font-size:clamp(1.7rem,4.5vw,2.5rem);line-height:1.15;margin:0 0 .4rem}
.page .tagline{font-size:1.12rem;color:var(--muted);margin:0 0 .5rem}
.page .bymeta{font-size:.88rem;color:var(--muted);margin:0 0 1.1rem}
.acts{display:flex;flex-wrap:wrap;gap:.6rem;margin:0 0 1.6rem}
.acts a{display:inline-flex;align-items:center;gap:.4rem;padding:.5rem 1rem;border-radius:999px;border:1px solid var(--line);background:var(--card);text-decoration:none;font-weight:600;font-size:.92rem}
.acts a:hover{border-color:var(--ink)}.acts a.pri{background:var(--pri-bg);color:var(--pri-fg);border-color:var(--pri-bg)}
.acts svg{width:15px;height:15px}
.hub{display:flex;justify-content:center;margin:0 0 1.2rem}
.hub div{background:var(--pri-bg);color:var(--pri-fg);border-radius:999px;padding:.7rem 1.6rem;text-align:center;font-family:var(--serif);font-weight:700;font-size:1.2rem;line-height:1.2}
.hub small{display:block;font-family:var(--sans);font-weight:500;font-size:.85rem;opacity:.85}
.halves{display:grid;grid-template-columns:1fr 1fr;gap:1.4rem}
.half h2{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;margin:0 0 .6rem;color:var(--teal)}
.half.r h2{color:var(--accent)}
.br{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:10px;padding:.7rem .9rem .6rem;margin-bottom:.7rem}
.half.r .br{border-left-color:var(--accent)}
.br h3{font-size:1rem;margin:0 0 .3rem}.br ul{margin:0;padding-left:1.1rem}.br li{margin:.15rem 0;line-height:1.4}
.boxes{display:grid;grid-template-columns:1.4fr 1fr;gap:1.4rem;margin-top:1rem}
.box{border-radius:12px;padding:1rem 1.2rem;background:var(--card);border:1px solid var(--line)}
.box h2{font-family:var(--serif);font-size:1.2rem;margin:0 0 .5rem}.box ol,.box ul{margin:0;padding-left:1.2rem}.box li{margin:.3rem 0;line-height:1.45}
.box.kp{border-top:4px solid var(--ink)}.box.tp{border-top:4px solid var(--gold);background:var(--tipbg)}
.cite{font-size:.86rem;color:var(--muted);margin:1.4rem 0 0}
.rel{margin-top:2rem}.rel h2{font-family:var(--serif);font-size:1.25rem;margin:0 0 .7rem}
.rel ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:.6rem}
.rel a{display:block;height:100%;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:.65rem .8rem;text-decoration:none;transition:box-shadow .15s,border-color .15s}
.rel a:hover{border-color:var(--teal);box-shadow:0 6px 16px rgba(20,33,61,.08)}.rel b{display:block;font-weight:650;line-height:1.3;font-size:.93rem}
.rdg a{cursor:zoom-in}
#dgp{position:fixed;z-index:50;left:0;top:0;width:min(640px,calc(100vw - 32px));height:min(480px,60vh);box-sizing:border-box;background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 18px 44px rgba(8,12,20,.28);padding:.6rem;pointer-events:none;opacity:0;visibility:hidden;transition:opacity .15s,visibility 0s .15s}
#dgp.on{opacity:1;visibility:visible;transition:opacity .15s}
#dgp img{display:block;width:100%;height:100%;object-fit:contain}
.rdg img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain;background:#fff;border-radius:6px;margin-bottom:.5rem}
.rel small{display:block;color:var(--teal);font-size:.78rem;margin-top:.3rem;text-transform:uppercase;letter-spacing:.05em}
.page.wide{max-width:1320px}
.intro a{color:var(--ink);font-weight:600}
.dtools{display:flex;flex-wrap:wrap;align-items:center;gap:.8rem;margin:0 0 1.2rem;position:sticky;top:103px;z-index:5;background:var(--glass);backdrop-filter:blur(8px);padding:.6rem 0}
.dtools .search{flex:1 1 220px;max-width:340px;margin-left:0}
.chips{display:flex;flex-wrap:wrap;gap:.4rem}
.chips button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.4rem .85rem;font:inherit;font-size:.88rem;font-weight:600;cursor:pointer}
.chips button span{color:var(--muted);font-weight:500;margin-left:.15rem}
.chips button[aria-pressed="true"]{background:var(--pri-bg);color:var(--pri-fg);border-color:var(--pri-bg)}.chips button[aria-pressed="true"] span{color:inherit;opacity:.75}
.dcount{color:var(--muted);font-size:.88rem;margin-left:auto}
.dgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:1rem}
.dg{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;transition:box-shadow .15s,transform .15s}
.dg:hover{box-shadow:0 8px 20px rgba(20,33,61,.12);transform:translateY(-2px)}
.dg a{display:block;background:#fff;aspect-ratio:4/3;padding:.6rem;cursor:zoom-in;overflow:hidden}
.dg{position:relative}.dg .pick{position:absolute;top:.45rem;left:.45rem;z-index:2;width:30px;height:30px;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.92);border:1px solid var(--line);border-radius:8px;cursor:pointer}
.dg .pick input{width:18px;height:18px;margin:0;cursor:pointer;accent-color:var(--teal)}
.dg.sel{outline:3px solid var(--teal);outline-offset:-1px}
#selbar{position:fixed;left:50%;bottom:1rem;transform:translateX(-50%);z-index:50;display:flex;flex-wrap:wrap;align-items:center;gap:.5rem;background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:0 10px 30px rgba(20,33,61,.22);padding:.6rem .8rem;width:max-content;max-width:calc(100vw - 1.5rem)}
#selbar[hidden]{display:none}#selbar b{margin-right:.3rem}
#selbar button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.4rem .85rem;font:inherit;font-size:.88rem;font-weight:600;cursor:pointer}
#selbar button.pri{background:var(--pri-bg);color:var(--pri-fg);border-color:var(--pri-bg)}#selbar button:disabled{opacity:.6;cursor:progress}
.dg img{display:block;width:100%;height:100%;object-fit:contain}
@media (max-width:560px){.dgrid{grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem}.dg a{padding:.35rem}.dg figcaption{font-size:.8rem;padding:.45rem .55rem .55rem}.dg figcaption small{font-size:.66rem}}
.dg figcaption{padding:.6rem .8rem .7rem;font-weight:600;font-size:.9rem;line-height:1.35;border-top:1px solid var(--line)}
.dg figcaption small{display:block;color:var(--teal);font-weight:600;font-size:.74rem;text-transform:uppercase;letter-spacing:.05em;margin-top:.25rem}
#lb{border:0;padding:0;background:transparent;max-width:100vw;max-height:100vh;width:100vw;height:100vh}
#lb::backdrop{background:rgba(8,12,20,.88)}
#lb figure{margin:0;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:3.5rem 4.5rem 3.5rem}
#lb img{max-width:100%;max-height:calc(100vh - 9rem);background:#fff;border-radius:8px;padding:.8rem;object-fit:contain}
#lb figcaption{color:#fff;font-weight:600;margin-top:.8rem;text-align:center}
#lb button{position:fixed;border:0;background:rgba(255,255,255,.14);color:#fff;border-radius:50%;width:48px;height:48px;font-size:1.8rem;line-height:1;cursor:pointer}
#lb button:hover{background:rgba(255,255,255,.28)}#lb button:focus-visible{outline:3px solid var(--teal)}
#lb .x{top:1rem;right:1rem}#lb .pv{left:1rem;top:50%;transform:translateY(-50%)}#lb .nx{right:1rem;top:50%;transform:translateY(-50%)}
#lb a.full{position:fixed;bottom:1rem;left:50%;transform:translateX(-50%);color:#cfd6e4;font-size:.88rem}
@media (max-width:760px){#lb figure{padding:3.5rem .6rem 4rem}#lb .pv,#lb .nx{top:auto;bottom:.8rem;transform:none}.dtools{top:56px}.dcount{width:100%;margin-left:0}}
.ljump{display:flex;flex-wrap:wrap;gap:.4rem}
.ljump a{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:.35rem .8rem;font-size:.86rem;font-weight:600;text-decoration:none;white-space:nowrap}
.ljump a:hover{border-color:var(--ink)}.ljump span{color:var(--muted);font-weight:500;margin-left:.1rem}
.lsec{margin:0 0 2rem;scroll-margin-top:190px}.lsec h2{font-family:var(--serif);font-size:1.5rem;margin:0 0 .7rem;padding-bottom:.35rem;border-bottom:2px solid var(--ink)}
.lgrid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:.7rem}
.lk a{display:block;height:100%;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:10px;padding:.7rem .9rem;text-decoration:none;transition:box-shadow .15s,transform .15s}
.lk:nth-child(3n+2) a{border-left-color:var(--accent)}.lk:nth-child(3n) a{border-left-color:var(--gold)}
.lk a:hover{box-shadow:0 8px 20px rgba(20,33,61,.1);transform:translateY(-2px)}
.lk b{display:block;font-weight:650;line-height:1.3}.lk b span{color:var(--muted);font-weight:500;font-size:.85em}
.lk .d{display:block;color:var(--muted);font-size:.87rem;margin-top:.25rem;line-height:1.4}
.lk small{display:block;color:var(--teal);font-size:.78rem;margin-top:.4rem}
@media (max-width:760px){.ljump{flex-wrap:nowrap;overflow-x:auto;padding-bottom:.3rem;width:100%}.lsec{scroll-margin-top:240px}}
.pn{display:flex;justify-content:space-between;gap:1rem;margin-top:2rem;padding-top:1rem;border-top:1px solid var(--line);font-size:.92rem}
.pn a{text-decoration:none;max-width:48%}.pn a:hover b{text-decoration:underline}.pn small{display:block;color:var(--muted)}.pn .nx{text-align:right;margin-left:auto}
@media (max-width:760px){.halves,.boxes{grid-template-columns:1fr}.topbar .nav>a.all span{display:none}}
@media print{.topbar,.acts,.pn,.rel,footer.site,.crumbs{display:none}.br,.box{break-inside:avoid}}
#empty{padding:3rem 1rem;text-align:center;color:var(--muted)}
footer.site{border-top:1px solid var(--line);color:var(--muted);font-size:.82rem;text-align:center;padding:1.5rem}
@media (max-width:860px){.layout{grid-template-columns:1fr}.toc{position:static;max-height:none}
.toc ol{display:flex;gap:.4rem;overflow-x:auto;padding-bottom:.4rem}.toc li{flex:0 0 auto}.toc a{background:var(--card);border:1px solid var(--line)}
.toc .n{display:none}.brand span{display:none}.topbar .kofi span{display:none}.topbar .in{gap:.6rem;padding:.6rem .9rem}.layout{padding:1rem .9rem 3rem}.search input{font-size:16px}}
.seg{display:inline-flex;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:3px;flex:0 0 auto}
.seg button{border:0;background:none;padding:.42rem .95rem;border-radius:999px;font:inherit;font-size:.9rem;font-weight:600;color:var(--muted);cursor:pointer}
.seg button.on{background:var(--pri-bg);color:var(--pri-fg)}
#mm{display:none;position:fixed;left:0;right:0;bottom:0;top:103px;background:radial-gradient(var(--dot) 1px,transparent 1px) 0 0/22px 22px,var(--paper)}
body.mapview #mm{display:block}body.mapview .layout,body.mapview footer.site{display:none}
#mmsvg{width:100%;height:100%;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none;font-family:var(--sans)}
#mm.dragging #mmsvg{cursor:grabbing}#mmsvg .serif{font-family:var(--serif)}
.mm-sec,.mm-sub{cursor:pointer}.mm-sec:hover rect:first-child{filter:brightness(1.1)}.mm-sub:hover rect{fill:var(--soft)}
.mm-leaf text{fill:var(--ink)}.mm-leaf .hit{fill:transparent}.mm-leaf:hover .hit{fill:var(--card)}.mm-leaf:hover text{fill:var(--accent);text-decoration:underline}
.mm-sec:focus,.mm-sub:focus{outline:none}.mm-sec:focus-visible rect:first-child,.mm-sub:focus-visible rect{stroke:var(--ink);stroke-width:3}
.mm-ctrl{position:absolute;right:16px;bottom:16px;display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.mm-ctrl button{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:.45rem .75rem;font:inherit;font-size:.88rem;font-weight:600;color:var(--ink);cursor:pointer;box-shadow:0 2px 6px rgba(20,33,61,.08)}
.mm-ctrl button:hover{border-color:var(--ink)}
.mm-hint{position:absolute;left:16px;bottom:16px;font-size:.82rem;color:var(--muted);background:var(--glass);padding:.3rem .6rem;border-radius:8px}
.mm-hint{transition:opacity .4s}.mm-hint.gone{opacity:0;pointer-events:none}
.dl{display:inline-flex;align-items:center;gap:.35rem;font-size:.82rem;font-weight:600;color:var(--teal);text-decoration:none;border:1px solid currentColor;border-radius:999px;padding:.22rem .7rem;white-space:nowrap;align-self:center}
.dl:hover{background:var(--teal);color:#fff}
.caveat{margin:1.4rem 0 0;max-width:640px;text-align:left;font-size:.93rem;background:#fdecea;border:1px solid #f3c1bb;border-left:5px solid #d9776c;color:#5c1f1a;border-radius:12px;padding:.9rem 1.1rem}
.caveat h2{display:flex;gap:.55rem;align-items:center;margin:0 0 .45rem;font-size:1rem;font-family:inherit;color:#8a2c22}
.caveat p{margin:.4rem 0 0;line-height:1.5}.caveat a{color:#8a2c22;font-weight:600}
:root[data-theme="dark"] .caveat{background:#3a1f1f;border-color:#6e3530;border-left-color:#d9776c;color:#f5d9d5}
:root[data-theme="dark"] .caveat h2,:root[data-theme="dark"] .caveat a{color:#f4b0a8}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .caveat{background:#3a1f1f;border-color:#6e3530;border-left-color:#d9776c;color:#f5d9d5}
:root:not([data-theme="light"]) .caveat h2,:root:not([data-theme="light"]) .caveat a{color:#f4b0a8}}
.cmon{margin:0 0 1.6rem}.cmon h2{font-family:var(--serif);font-size:1.4rem;margin:0 0 .7rem;padding-bottom:.35rem;border-bottom:2px solid var(--ink)}
.cf a.cc{display:flex;gap:.9rem;height:100%;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:.7rem .9rem;text-decoration:none;transition:box-shadow .15s,transform .15s}
.cf a.cc:hover{box-shadow:0 8px 20px rgba(20,33,61,.1);transform:translateY(-2px)}
.cf .dt{flex:0 0 auto;min-width:4.2rem;text-align:center;font-weight:700;line-height:1.15;color:var(--accent)}.cf .dt small{display:block;font-weight:500;color:var(--muted);font-size:.75rem;margin-top:.2rem}
.cf b{display:block;font-weight:650;line-height:1.3}.cf .o{display:block;color:var(--muted);font-size:.87rem;margin-top:.15rem}
.cf .pl{display:block;font-size:.84rem;margin-top:.3rem}.cf .rg{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.03em;text-transform:uppercase;color:var(--teal);margin-top:.35rem}
.tba{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:.5rem}
.tba li{background:var(--card);border:1px dashed var(--line);border-radius:10px;padding:.55rem .8rem;font-size:.9rem}.tba li span{display:block;color:var(--muted);font-size:.82rem}
.cnone{padding:1rem;border:1px dashed var(--line);border-radius:10px;color:var(--muted)}
.notice{margin:1.4rem 0 0;display:grid;gap:.6rem;text-align:left;max-width:640px;font-size:.93rem}
.notice p{margin:0;display:flex;gap:.7rem;align-items:flex-start;padding:.8rem 1rem;border-radius:12px;background:var(--card);border:1px solid var(--line)}
.notice svg{flex:0 0 auto;margin-top:.1rem}.notice a{font-weight:600;color:var(--ink)}
.notice .warn{border-left:4px solid var(--gold)}.notice .warn svg{color:var(--gold)}
.notice .read{border-left:4px solid var(--teal)}.notice .read svg{color:var(--teal)}
.hero .notice{margin-top:2.4rem}
a.mail{white-space:nowrap;color:inherit;font-weight:600}a.mail svg{display:inline-block;vertical-align:-.2em;margin:0 .3em 0 .1em}
.notice a.mail svg{margin-top:0}
.mission{margin:2.4rem auto 0;max-width:640px;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1.3rem 1.5rem}
.mission .sig{font-family:var(--serif);font-style:italic;font-size:1.1rem;text-align:right;padding-top:.5rem}
.mission h2{font-family:var(--serif);font-size:1.35rem;margin:0 0 .6rem}.mission p{margin:0 0 .7rem;line-height:1.6}.mission p:last-child{margin:0}.mission a{color:var(--ink);font-weight:600}
.tools{list-style:none;margin:2.2rem auto 0;padding:0;max-width:700px;display:grid;grid-template-columns:repeat(3,1fr);gap:.7rem;text-align:left}.tools a{display:flex;flex-direction:column;gap:.3rem;height:100%;box-sizing:border-box;padding:.85rem .9rem;background:var(--card);border:1px solid var(--line);border-radius:14px;color:var(--ink);text-decoration:none;transition:background-color .15s,color .15s,border-color .15s,transform .15s}.tools svg{width:22px;height:22px;color:var(--accent);transition:color .15s}.tools b{font-size:.95rem;line-height:1.25}.tools span{font-size:.8rem;line-height:1.35;color:var(--muted);transition:color .15s}.tools a:hover,.tools a:focus-visible{background:var(--pri-bg);color:var(--pri-fg);border-color:transparent;transform:translateY(-2px)}.tools a:hover svg,.tools a:hover span,.tools a:focus-visible svg,.tools a:focus-visible span{color:inherit}.tools a:hover span,.tools a:focus-visible span{opacity:.8}@media (max-width:700px){.tools{grid-template-columns:repeat(2,1fr)}}
@media (max-width:860px){.mm-hint{display:none}.seg button{padding:.38rem .6rem;font-size:.82rem}.sec>header{flex-wrap:wrap}}

/* dark-mode details */
.mm-root>rect{fill:var(--root)}.mm-sub>rect{fill:var(--card)}
.theme{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;flex:0 0 auto;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;padding:0}
.theme:hover{border-color:var(--ink)}.theme:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.theme .sun{display:none}:root[data-theme="dark"] .theme .sun{display:block}:root[data-theme="dark"] .theme .moon{display:none}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .theme .sun{display:block}:root:not([data-theme="light"]) .theme .moon{display:none}}
.landing .theme{position:absolute;top:1rem;right:1rem}
@media print{:root,:root[data-theme="dark"]{--ink:#14213d;--muted:#5b6472;--paper:#fff;--card:#fff;--line:#e6e0d6;--tipbg:#fffaf0;--pri-bg:#14213d;--pri-fg:#fff;--teal:#2a9d8f;--accent:#c4562b;--gold:#e0a43a}}
"""

JS = r"""
const q=document.getElementById('q'),cards=[...document.querySelectorAll('.card')],empty=document.getElementById('empty');
cards.forEach(c=>c._q=c.dataset.q);let idx=null;
let idxReady=false,gcT;
function loadIdx(){if(idx)return;idx=fetch('assets/search.json').then(r=>r.json()).then(d=>{idxReady=true;cards.forEach(c=>c._q=c.dataset.q+' '+(d[c.dataset.s]||''));if(q.value.trim())filter()}).catch(()=>{idx=null})}
q.addEventListener('focus',loadIdx);
const RK='frca-revised-v1',hideRev=document.getElementById('hideRev');
function getRev(){try{return new Set(JSON.parse(localStorage.getItem(RK)||'[]'))}catch(e){return new Set()}}
let rev=getRev();
function saveRev(){try{localStorage.setItem(RK,JSON.stringify([...rev]))}catch(e){}}
function paintRev(){cards.forEach(c=>{const d=rev.has(c.dataset.s);c.classList.toggle('done',d);const b=c.querySelector('.rv');b.setAttribute('aria-pressed',d);b.title=d?'Revised – click to undo':'Mark as revised'});
 const n=cards.filter(c=>rev.has(c.dataset.s)).length,pg=document.querySelector('.prog');pg.hidden=false;
 document.getElementById('pgn').textContent=n;document.getElementById('pgb').style.width=(100*n/cards.length)+'%';
 document.querySelectorAll('section.sec').forEach(s=>{const cs=[...s.querySelectorAll('.card')],k=cs.filter(c=>rev.has(c.dataset.s)).length,r=s.querySelector('.rvn');
  r.hidden=!k;r.textContent='✓ '+k+'/'+cs.length+' revised'});
 hideRev.checked=localStorage.getItem(RK+'-hide')==='1'}
document.addEventListener('click',e=>{const b=e.target.closest('.rv');if(!b)return;e.preventDefault();const s=b.closest('.card').dataset.s;
 rev.has(s)?rev.delete(s):rev.add(s);saveRev();paintRev();if(hideRev.checked)filter()});
hideRev.addEventListener('change',()=>{try{localStorage.setItem(RK+'-hide',hideRev.checked?'1':'0')}catch(e){}filter()});
window.addEventListener('storage',e=>{if(e.key===RK){rev=getRev();paintRev();filter()}});
window.addEventListener('pageshow',()=>{rev=getRev();paintRev();paintStar();filter()});
const onlyStar=document.getElementById('onlyStar');let stars=new Set(),NT={};
function paintStar(){stars=frcaStar.get('maps');NT=frcaNotes.all();cards.forEach(c=>{const on=stars.has(c.dataset.s),b=c.querySelector('.st');c.classList.toggle('starred',on);b.setAttribute('aria-pressed',on);b.title=on?'Starred: click to unstar':'Star this map';
 const n=NT[c.dataset.s];c.querySelector('.nt').hidden=!(n&&n.t)});const k=cards.filter(c=>stars.has(c.dataset.s)).length;document.getElementById('nstar').textContent=k?'('+k+')':''}
document.addEventListener('click',e=>{const b=e.target.closest('.card .st');if(!b)return;e.preventDefault();frcaStar.toggle('maps',b.closest('.card').dataset.s)});
addEventListener('frca-star',()=>{paintStar();if(onlyStar.checked)filter()});
addEventListener('storage',e=>{if(e.key==='frca-notes-v1'){paintStar();filter()}});
if(new URLSearchParams(location.search).get('starred'))onlyStar.checked=true;
onlyStar.addEventListener('change',()=>{const u=new URL(location.href);onlyStar.checked?u.searchParams.set('starred','1'):u.searchParams.delete('starred');history.replaceState(history.state,'',u);filter()});
const yr=document.getElementById('yr'),yOk=(c,v)=>!v||(v[0]==='s'?+c.dataset.y>=+v.slice(1):v[0]==='b'?+c.dataset.y<+v.slice(1):c.dataset.y===v.slice(1));
{const y0=new URLSearchParams(location.search).get('y');if(y0&&[...yr.options].some(o=>o.value===y0))yr.value=y0}
addEventListener('frca-exam',()=>filter());
yr.addEventListener('change',()=>{const u=new URL(location.href);yr.value?u.searchParams.set('y',yr.value):u.searchParams.delete('y');history.replaceState(history.state,'',u);filter()});
function filter(){loadIdx();const t=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let total=0;const hr=hideRev.checked,yv=yr.value;
 const os=onlyStar.checked;cards.forEach(c=>{const nq=NT[c.dataset.s]?' '+NT[c.dataset.s].t.toLowerCase():'';const ok=t.every(w=>(c._q+nq).includes(w))&&!(hr&&rev.has(c.dataset.s))&&!(os&&!stars.has(c.dataset.s))&&yOk(c,yv)&&frcaExam.ok(c._c||(c._c=c.closest('section.sec').dataset.c));c.classList.toggle('hidden',!ok)});
 document.querySelectorAll('.sub').forEach(s=>s.classList.toggle('hidden',!s.querySelector('.card:not(.hidden)')));
 document.querySelectorAll('section.sec').forEach(s=>{const n=s.querySelectorAll('.card:not(.hidden)').length;total+=n;
  s.classList.toggle('hidden',!n);s.querySelector('.count').textContent=n+(n===1?' map':' maps');
  const l=document.querySelector('.toc a[href="#'+s.id+'"]');if(l){l.parentElement.classList.toggle('hidden',!n);l.querySelector('.n').textContent=n}});
 empty.classList.toggle('hidden',total>0);clearTimeout(gcT);
 if(t.length&&!total&&idxReady){const term=q.value.trim().toLowerCase().slice(0,60);gcT=setTimeout(()=>gcEvent('search-none/'+term,'Search with no results'),2000)}empty.textContent=hr&&!t.length&&!yv?'Everything here is revised. Untick “Hide revised” to see them again.':yv&&!t.length?'No mindmaps match this year filter.':'No mindmaps match your search'+(yv?' and year filter.':'.')+(frcaExam.get()!=='mixed'&&!total?' (Showing '+frcaExam.get()+' sections only: choose Mixed to see everything.)':'');
 if(os&&!total&&!t.length)empty.textContent=stars.size?'None of your starred mindmaps match these filters.':'No starred mindmaps yet. Tap the star on any map to keep it here.'}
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
              "published article, national report or core syllabus topic; always check the original source and current guidance before applying "
              "anything in clinical practice.")
MAIL_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Zm1 2.4V17h16V7.4l-8 5.3-8-5.3ZM5.6 7 12 11.3 18.4 7H5.6Z"/></svg>'
MAILTO = (f'<a class="mail" href="mailto:{REPORT_EMAIL}?subject=Mindmaps%20for%20the%20FRCA%20-%20issue">'
          f'{MAIL_ICON}{REPORT_EMAIL}</a>')
FOOTER = (f'{html.escape(DISCLAIMER)} Report issues to {MAILTO}. Anonymous visit counts via '
          f'<a href="https://www.goatcounter.com" target="_blank" rel="noopener">GoatCounter</a>; no cookies.')
WARN_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 2 1 21h22L12 2Zm0 4.2L19.5 19h-15L12 6.2ZM11 10v5h2v-5h-2Zm0 6v2h2v-2h-2Z"/></svg>'
BOOK_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v16H6.5a.5.5 0 0 0 0 1H20v3H6.5A2.5 2.5 0 0 1 4 19.5v-15ZM6.5 4a.5.5 0 0 0-.5.5v12.55c.16-.03.33-.05.5-.05H18V4H6.5Z"/></svg>'
WARN_P = (f'<p class="warn">{WARN_ICON}<span><strong>Not verified.</strong> These mindmaps have not been '
          f'checked or peer reviewed and may contain errors. Spotted a problem? Email '
          f'{MAILTO}.</span></p>')
READ_P = (f'<p class="read">{BOOK_ICON}<span><strong>Read the originals.</strong> Most mindmaps are drawn from BJA Education '
          f'articles. <a href="{BJAED_URL}" target="_blank" rel="noopener">Join BJA Education</a> for the full articles, '
          f'MCQs and CPD, and support the authors who wrote them.</span></p>')
NOTICE = f'<div class="notice">{WARN_P}{READ_P}</div>'
CAVEAT = (f'<section class="caveat" role="note" aria-labelledby="cav-h"><h2 id="cav-h">{WARN_ICON}Some content reflects older practice</h2>'
          f'<p>Many mindmaps come from older articles, some dating back to 2001. The core principles are usually still sound, '
          f'so they remain useful for revision, but doses, guidelines and techniques may have changed since. Known changes are '
          f'flagged in each map&rsquo;s last tip (e.g. <em>&ldquo;2003 review: &hellip;&rdquo;</em>), though not all will have been caught.</p>'
          f'<p>Use the year on each map as a guide, and always check current national guidance and local policy before applying '
          f'anything clinically.</p></section>')

MISSION = (f'<section class="mission" aria-labelledby="mission-h"><h2 id="mission-h">About this project</h2>'
           f'<p>The original Mindmaps for the FRCA site has been decommissioned. In its place, this new site brings the original '
           f'content together in a consistent one-page format, and adds hundreds of new mindmaps from BJA Education articles, '
           f'the National Audit Projects and MBRRACE-UK.</p>'
           f'<p>The aim is unchanged: to make the breadth of the FRCA syllabus quicker to understand and revise, and to keep it '
           f'free for every trainee.</p>'
           f'<p>A confession: like most anaesthetists, I run on coffee. If you find the site useful, a '
           f'<a href="{KOFI_URL}" target="_blank" rel="noopener">Ko-fi</a> keeps me topped up ☕. Failing that, if you hate mindmaps '
           f'or would rather, please do consider giving to <a href="https://www.lifebox.org/" target="_blank" rel="noopener">Lifebox</a>, '
           f'the charity making anaesthesia and surgery safer worldwide.</p>'
           f'<p>AI has made this scale possible, but it also means I have not been able to verify every mindmap for accuracy. '
           f'Please use them as a revision aid and a route into the original sources, not as a definitive reference. If you '
           f'spot an error, email {MAILTO} and I will put it right.</p>'
           f'<p class="sig">— Dr Craig Johnstone</p></section>')

e = lambda s: html.escape(str(s), quote=True)


def slug(title, pmc):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:70].rstrip("-")
    return f"{s}-{pmc.lower()}"


PRIMARY_SECS = ["PRI", "PHY", "PH", "EQ", "ST"]  # exam mode "Primary"; "Final" is every other section
EXAM_JS = ("<script>(()=>{const K='frca-exam',P=" + json.dumps(PRIMARY_SECS) + ";"
           "const get=()=>{try{const v=localStorage.getItem(K);return v==='primary'||v==='final'?v:'mixed'}catch(e){return'mixed'}};"
           "const paint=()=>{const m=get();document.querySelectorAll('.exseg button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.x===m))};"
           "window.frcaExam={get,ok:c=>{const m=get();return m==='mixed'||!c||(m==='primary')===P.includes(c)},"
           "set:v=>{try{localStorage.setItem(K,v)}catch(e){}paint();dispatchEvent(new Event('frca-exam'))}};"
           "document.addEventListener('click',e=>{const b=e.target.closest('.exseg button');if(b)frcaExam.set(b.dataset.x)});"
           "addEventListener('storage',e=>{if(e.key===K){paint();dispatchEvent(new Event('frca-exam'))}});"
           "document.addEventListener('DOMContentLoaded',()=>{paint();const a=document.querySelector('.sitenav [aria-current]');if(a){const c=a.parentElement,p=a.previousElementSibling;if(a.offsetLeft+a.offsetWidth>c.offsetLeft+c.clientWidth-32)c.scrollLeft=(p?p.offsetLeft+p.offsetWidth*.45:a.offsetLeft)-c.offsetLeft}});"
           "window.frcaSit={get:()=>{try{const v=JSON.parse(localStorage.getItem('frca-sitting')||'null');return v&&v.date?v:null}catch(e){return null}},"
           "set:v=>{try{v?localStorage.setItem('frca-sitting',JSON.stringify(v)):localStorage.removeItem('frca-sitting')}catch(e){}dispatchEvent(new Event('frca-sit'))},"
           "days:()=>{const v=frcaSit.get();if(!v)return null;const t=new Date();t.setHours(0,0,0,0);return Math.round((new Date(v.date+'T00:00:00')-t)/864e5)},"
           "plan:(unseen,d)=>{const pd=d>21?d-7:Math.max(1,d);return{pd,per:Math.ceil(Math.max(0,unseen)/pd)}},"
           "fmt:v=>new Date(v.date+'T00:00:00').toLocaleDateString(undefined,{weekday:'short',day:'numeric',month:'short',year:'numeric'})};"
           "addEventListener('storage',e=>{if(e.key==='frca-sitting'||e.key==='frca-daily')dispatchEvent(new Event('frca-sit'))});"
           "const DK='frca-daily',td=()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5),seen=new Set();"
           "const ld=()=>{try{return JSON.parse(localStorage.getItem(DK)||'{}')||{}}catch(e){return{}}};"
           "window.frcaDay={today:()=>ld()[td()]||[0,0],"
           "tally:(id,old)=>{if(seen.has(id))return;seen.add(id);const D=ld(),t=td(),c=D[t]||[0,0];c[old?1:0]++;D[t]=c;"
           "for(const k in D)if(+k<t-120)delete D[k];try{localStorage.setItem(DK,JSON.stringify(D))}catch(e){}},"
           "streak:()=>{const D=ld();let t=td(),n=0;if(!D[t])t--;while(D[t]&&D[t][0]+D[t][1]>0){n++;t--}return n},"
           "load:(per,pd)=>{const off=[1,4,11,27,62,152];let k=0;off.forEach(o=>{if(o<=pd)k++});"
           "const rev=Math.round(per*k*1.1);return{rev,min:Math.round((per*25+rev*8)/60)}}};"
           "window.frcaStar={get:t=>{try{return new Set(JSON.parse(localStorage.getItem('frca-star-'+t)||'[]'))}catch(e){return new Set()}},"
           "toggle:(t,id)=>{const s=frcaStar.get(t),on=!s.has(id);on?s.add(id):s.delete(id);try{localStorage.setItem('frca-star-'+t,JSON.stringify([...s]))}catch(e){}dispatchEvent(new Event('frca-star'));return on}};"
           "window.frcaNotes={all:()=>{try{return JSON.parse(localStorage.getItem('frca-notes-v1')||'{}')||{}}catch(e){return{}}},"
           "set:(k,t)=>{const N=frcaNotes.all();t.trim()?N[k]={t,at:Date.now()}:delete N[k];try{localStorage.setItem('frca-notes-v1',JSON.stringify(N))}catch(e){}}};"
           "addEventListener('storage',e=>{if(e.key&&e.key.startsWith('frca-star-'))dispatchEvent(new Event('frca-star'))})})()</script>")
EXAM_SEG = ('<div class="exseg" role="group" aria-label="Which exam are you revising for?"><span>Revising for</span>'
            '<button type="button" data-x="primary" aria-pressed="false">Primary</button>'
            '<button type="button" data-x="final" aria-pressed="false">Final</button>'
            '<button type="button" data-x="mixed" aria-pressed="true">Mixed</button></div>')


SITE_NAV = [("index.html", "Home"), ("guide.html", "How to use"), ("maps.html", "Mindmaps"), ("flashcards.html", "Flashcards"), ("questions.html", "Practice test"),
            ("progress.html", "My revision"), ("notes.html", "My notes"), ("diagrams.html", "Diagrams"), ("downloads/frca-equations.pdf", "Equations (PDF)"),
            ("exams.html", "Exam dates"), ("conferences.html", "Conferences"), ("links.html", "Useful links")]


def site_nav(cur, base=""):
    """Second row of the top bar on inner pages: links to every main page, the current one marked."""
    return ('<nav class="sitenav" aria-label="Site"><div class="in2">' + "".join(
        f'<a href="{base}{h}"{" aria-current=\"page\"" if h == cur else ""}{" download" if h.endswith(".pdf") else ""}>{t}</a>'
        for h, t in SITE_NAV) + "</div></nav>")


def head(title, desc, base="", path="", extra=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{SITE_URL}/{path}"><link rel="canonical" href="{SITE_URL}/{path}">
<script>try{{const t=localStorage.getItem("frca-theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<meta name="theme-color" content="#f7f4ef" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0e1420" media="(prefers-color-scheme: dark)">
{GC_HEAD}
<link rel="icon" href="{base}assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="{base}assets/style.css">
<link rel="manifest" href="{base}manifest.webmanifest"><link rel="apple-touch-icon" href="{base}assets/icon-180.png">
<meta name="apple-mobile-web-app-title" content="FRCA Mindmaps"><meta name="mobile-web-app-capable" content="yes">
<script>if("serviceWorker"in navigator)addEventListener("load",()=>navigator.serviceWorker.register("{base}sw.js").catch(()=>{{}}))</script>{EXAM_JS}{extra}</head>"""


def report_href(m):
    subj = f"{SITE_TITLE} - issue: {m['title']}"
    body = f"Mindmap: {SITE_URL}/m/{m['slug']}.html\n\nWhat looks wrong (and the correct version, with a source if possible):\n\n"
    return f"mailto:{REPORT_EMAIL}?subject={quote(subj)}&body={quote(body)}"


def words(d):
    """Unique lower-case words from every text field of a mindmap, for full-text search."""
    parts = [d.get("title", ""), d.get("tagline", ""), d.get("source", ""), *d.get("centre", []),
             d.get("leftHeading", ""), d.get("rightHeading", ""), *d.get("keyPoints", []), *d.get("tips", [])]
    for b in d.get("left", []) + d.get("right", []):
        parts += [b.get("h", ""), *b.get("items", [])]
    seen = dict.fromkeys(w for w in re.findall(r"[a-z0-9][a-z0-9+·.%/-]*[a-z0-9%]|[a-z0-9]", " ".join(parts).lower()))
    return " ".join(seen)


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
                         source=d.get("source", "BJA Education"), citation=d.get("citation", ""), year=f[:4], file=f, pdf=pdf, slug=slug(d["title"], pmc),
                         sec=sec[0], sub=sec[1] if len(sec) > 1 else "", data=d, words=words(d)))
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


def src_link(m):
    return f'https://doi.org/{m["doi"]}' if m["doi"] else m["url"]


def year_opts(maps):
    """Options for the year filter on the mindmaps index: recent ranges, older guidance, then each year with its count."""
    cnt = {}
    for m in maps:
        cnt[int(m["year"])] = cnt.get(int(m["year"]), 0) + 1
    ys, top = sorted(cnt, reverse=True), max(cnt)
    since = lambda y: sum(n for k, n in cnt.items() if k >= y)
    o = ['<option value="">Any year</option>',
         f'<option value="s{top - 1}">{top - 1}–{top} ({since(top - 1)})</option>',
         f'<option value="s{top - 2}">{top - 2}–{top} ({since(top - 2)})</option>',
         f'<option value="s{top - 4}">{top - 4}–{top} ({since(top - 4)})</option>',
         f'<option value="b{OLD_BEFORE}">Before {OLD_BEFORE} ({sum(n for k, n in cnt.items() if k < OLD_BEFORE)})</option>',
         '<optgroup label="Single year">']
    return "".join(o) + "".join(f'<option value="y{y}">{y} ({cnt[y]})</option>' for y in ys) + "</optgroup>"


def card(m):
    q = e(f"{m['title']} {m['tagline']} {m['year']}".lower())
    link = src_link(m)
    src = (f'<a href="{e(link)}" target="_blank" rel="noopener" title="{e(m["citation"])}">Source ↗</a>') if link else ""
    return (f'<li class="card" data-q="{q}" data-s="{m["slug"]}" data-y="{m["year"]}">'
            f'<button class="rv" type="button" aria-pressed="false" title="Mark as revised" aria-label="Mark {e(m["title"])} as revised">{CHECK_ICON}</button>'
            f'<button class="st" type="button" aria-pressed="false" title="Star this map" aria-label="Star {e(m["title"])}">{STAR_ICON}</button>'
            f'<a class="map" href="m/{m["slug"]}.html">'
            f'{e(m["title"])}</a> <span class="tag">{e(m["tagline"])}</span> '
            f'<div class="meta"><span>{e(m["source"])} · {m["year"]}</span><span class="links">'
            f'<a class="nt" href="m/{m["slug"]}.html#notes" hidden title="You have notes on this map">Notes</a>'
            f'<label class="pk" title="Select for download"><input type="checkbox" aria-label="Select {e(m["title"])} for download"><span>Select</span></label>'
            f'<a href="maps/{m["slug"]}.pdf" target="_blank" rel="noopener" title="Open the A4 PDF">PDF</a>{src}'
            f'<a class="rep" href="{e(report_href(m))}" title="Report an issue with this map" aria-label="Report an issue with {e(m["title"])}">{MAIL_ICON}</a>'
            f'</span></div></li>')


def sort_key(m):
    return re.sub(r"^(the|a|an)\s+|[‘’'\"]", "", m["title"].lower())


QUIZ_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M4 4h12a2 2 0 0 1 2 2v1h1a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2v-1H5a2 2 0 0 1-2-2V5a1 1 0 0 1 1-1Zm4 13v1h11V9h-1v6a2 2 0 0 1-2 2H8ZM5 6v9h11V6H5Zm5.5 1.5c1.4 0 2.5.9 2.5 2.1 0 .9-.5 1.4-1.1 1.8-.4.3-.6.5-.6.9V13h-1.6v-.9c0-.9.5-1.4 1-1.7.4-.3.7-.5.7-.8 0-.4-.4-.7-.9-.7s-.9.3-1 .8L8 9.3c.2-1.1 1.2-1.8 2.5-1.8Zm-.8 6.2h1.6v1.5H9.7v-1.5Z"/></svg>'
CHECK_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M9.5 16.2 5.3 12l-1.4 1.4 5.6 5.6L20.1 8.4 18.7 7z"/></svg>'
RV_KEY = "frca-revised-v1"
STAR_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 3.3l2.6 5.5 6 .8-4.4 4.1 1.1 6L12 16.8l-5.3 2.9 1.1-6-4.4-4.1 6-.8z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>'
THEME_BTN = ('<button class="theme" type="button" aria-label="Switch to dark mode" title="Switch theme">'
             '<svg class="moon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M20.7 14.4A8.5 8.5 0 0 1 9.6 3.3a8.5 8.5 0 1 0 11.1 11.1Z"/></svg>'
             '<svg class="sun" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></g></svg></button>')
THEME_JS = """<script>(()=>{const b=document.querySelector('.theme'),r=document.documentElement,mq=matchMedia('(prefers-color-scheme: dark)');
const cur=()=>r.dataset.theme||(mq.matches?'dark':'light');const lab=()=>b.setAttribute('aria-label',cur()==='dark'?'Switch to light mode':'Switch to dark mode');
b.addEventListener('click',()=>{const t=cur()==='dark'?'light':'dark';r.dataset.theme=t;try{localStorage.setItem('frca-theme',t)}catch(e){}lab()});
mq.addEventListener('change',lab);addEventListener('storage',e=>{if(e.key==='frca-theme'){if(e.newValue)r.dataset.theme=e.newValue;lab()}});lab()})()</script>"""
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
        mmdata.append({"n": name, "s": [{"n": gn, "m": [{"t": m["title"], "u": f"m/{m['slug']}.html", "g": m["tagline"]}
                                                       for m in g]} for gn, g in groups]})
        inner = "".join(
            f'<div class="sub">{f"<h3>{e(gn)}</h3>" if gn else ""}<ul class="grid">{"".join(card(m) for m in g)}</ul></div>'
            for gn, g in groups)
        body.append(f'<section class="sec" id="{sid}" data-c="{code}"><header><h2><span class="num">{i:02d}</span>{e(name)}</h2>'
                    f'<span class="rvn" hidden></span><span class="count">{len(items)} maps</span><a class="dl" href="{zhref}" download title="Download all {len(items)} PDFs in this section">{DL_ICON}ZIP · {mb(zsize)}</a></header><p class="desc">{e(desc)}</p>{inner}</section>')
    for f in os.listdir(os.path.join(OUT, "downloads")):  # remove zips for sections that no longer exist
        if f.endswith(".zip") and f not in zips:
            os.remove(os.path.join(OUT, "downloads", f))
    mmjson = json.dumps(mmdata, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    search_icon = ('<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" '
                   'd="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg>')
    page = head(f"All mindmaps · {SITE_TITLE}", f"{len(maps)} one-page mindmaps for FRCA revision, organised by the RCoA syllabus.", "", "maps.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="seg" role="group" aria-label="View"><button data-view="list" class="on" aria-pressed="true">List</button><button data-view="map" aria-pressed="false">Mindmap</button></div>
<label class="search">{search_icon}<input id="q" type="search" aria-label="Search mindmaps" placeholder="Search {len(maps)} mindmaps…" autocomplete="off"></label>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a>
</div>{site_nav("maps.html", "")}</div>
<div class="layout"><nav class="toc" aria-label="Sections"><h2>Syllabus sections</h2><ol>{"".join(toc)}</ol></nav>
<main><div class="intro"><h1>All mindmaps</h1><p>{len(maps)} one-page summaries of BJA Education articles, national reports and core Primary FRCA topics, grouped by RCoA syllabus area. Click a title to open it, use PDF for the printable A4 version, or download a whole section as a ZIP. To build your own pack, tick <b>Select</b> on the maps you want and download them as one PDF. Search looks inside every map, not just the titles.</p>
<nav class="qlinks" aria-label="More revision tools"><a class="hot" href="flashcards.html">{QUIZ_ICON}Flashcards &amp; viva practice</a><a class="hot" href="questions.html">{QUIZ_ICON}Practice test (SBA)</a><a href="progress.html">My revision</a><a href="diagrams.html">Must-know diagrams</a><a href="downloads/frca-equations.pdf" download>Key equations (PDF)</a><a href="exams.html">FRCA exam dates</a><a href="conferences.html">Conferences</a><a href="links.html">Useful links</a></nav>
<div class="prog" hidden><div class="pt"><b id="pgn">0</b> of {len(maps)} revised · <a href="progress.html">My revision →</a></div><div class="bar"><i id="pgb"></i></div><div class="pfil">{EXAM_SEG}<label class="yf">Published <select id="yr" aria-label="Filter by year published">{year_opts(maps)}</select></label><label><input type="checkbox" id="hideRev"> Hide revised</label><label><input type="checkbox" id="onlyStar"> Starred only <small id="nstar"></small></label></div></div>
<div class="notice">{READ_P}</div></div>
{"".join(body)}<p id="empty" class="hidden">No mindmaps match your search.</p></main></div>
<footer class="site">{FOOTER}</footer>
<div id="mm"><svg id="mmsvg" role="application" aria-label="Mindmap of all mindmaps"></svg>
<div class="mm-hint">Click a branch to expand · drag to pan · pinch or ⌘/Ctrl + scroll to zoom</div>
<div class="mm-ctrl"><button data-act="expand">Expand all</button><button data-act="collapse">Collapse all</button><button data-act="fit">Fit</button><button data-act="out" aria-label="Zoom out">−</button><button data-act="in" aria-label="Zoom in">+</button></div></div>
<script type="application/json" id="mmdata">{mmjson}</script>
<div id="selbar" hidden role="region" aria-label="Selected mindmaps"><b id="seln">0 selected</b>
<button type="button" id="selall">Select all shown</button><button type="button" id="selclr">Clear</button>
<button type="button" class="pri" id="selone">Download as one PDF</button><button type="button" id="selzip">Download ZIP</button></div>
<script>{JS}</script><script>{ZIP_JS}</script><script>{MAPSEL_JS}</script>{THEME_JS}<script src="assets/mindmap.js"></script></body></html>"""
    return page, sum(1 for s in secs if any(m["sec"] == s[0] for m in maps))


STOP = set("""the and for with from into that this are was were has have had its their them they than then there these those which
what when where who why how not but can may also more most less very such use used using uses via per after before during over under
between within without about across other others all any each both one two three first second new old high low common commonly often
including include includes associated management review part based role risk patients patient care clinical anaesthesia anaesthetic
anaesthetists practice key points tips exam should must will would could being been does done""".split())


def terms(d):
    """Weighted bag of terms for relatedness: title counts most, then headings, then bullet text."""
    bag = {}
    def add(text, w):
        for t in re.findall(r"[a-z][a-z0-9-]{2,}", text.lower()):
            t = t.strip("-")
            if len(t) > 4 and t.endswith("s") and not t.endswith("ss"):
                t = t[:-1]
            if len(t) > 2 and t not in STOP:
                bag[t] = bag.get(t, 0) + w
    add(d.get("title", ""), 4)
    add(d.get("tagline", ""), 2)
    add(" ".join(d.get("centre", [])), 2)
    for b in d.get("left", []) + d.get("right", []):
        add(b.get("h", ""), 1.5)
        add(" ".join(b.get("items", [])), 1)
    add(" ".join(d.get("keyPoints", []) + d.get("tips", [])), 1)
    return bag


def related(maps, k=5):
    """Top-k most similar maps for each map (TF-IDF cosine). Returns {slug: [map, ...]}."""
    import math
    bags = [terms(m["data"]) for m in maps]
    df = {}
    for b in bags:
        for t in b:
            df[t] = df.get(t, 0) + 1
    n = len(maps)
    vecs = []
    for b in bags:
        v = {t: (1 + math.log(w)) * math.log(n / df[t]) for t, w in b.items() if df[t] > 1 and df[t] < n * 0.25}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        vecs.append({t: x / norm for t, x in v.items()})
    inv = {}
    for i, v in enumerate(vecs):
        for t in v:
            inv.setdefault(t, []).append(i)
    out = {}
    for i, v in enumerate(vecs):
        sc = {}
        for t, x in v.items():
            for j in inv[t]:
                if j != i:
                    sc[j] = sc.get(j, 0) + x * vecs[j][t]
        best = sorted(sc.items(), key=lambda p: -p[1])[:k]
        out[maps[i]["slug"]] = [maps[j] for j, s in best if s > 0.05]
    return out


def related_diagrams(maps, items, k=4):
    """Diagrams whose titles best match each map's content (TF-IDF over the maps). Returns {slug: [(id, title), ...]}."""
    import math
    bags = [terms(m["data"]) for m in maps]
    df = {}
    for b in bags:
        for t in b:
            df[t] = df.get(t, 0) + 1
    n = len(maps)

    def vec(b):
        v = {t: (1 + math.log(w)) * math.log(n / df[t]) for t, w in b.items() if t in df and df[t] < n * 0.25}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {t: x / norm for t, x in v.items()}
    generic = {"acid", "synthesi", "curve", "normal", "structure", "classification", "mechanism", "phase", "change"}
    dvecs = [vec(terms({"title": t})) for _i, t, _c in items]
    out = {}
    for m, b in zip(maps, bags):
        v = vec(b)
        # need two shared terms, at least one specific, so generic words ("acid synthesis") can't make a match
        sc = sorted(((sum(x * d.get(t, 0) for t, x in v.items()), j) for j, d in enumerate(dvecs)
                     if sum(1 for t in d if t in v) >= 2 and any(t in v for t in d if t not in generic)), reverse=True)[:k]
        best = sc[0][0] if sc else 0
        out[m["slug"]] = [(items[j][0], items[j][1]) for s, j in sc if s >= 0.1 and s >= 0.4 * best]
    return out


def ordered(maps):
    """Maps in the same order as the master page (section, sub-section, title)."""
    sidx = {c: i for i, (c, *_rest) in enumerate(SECTIONS)}
    subs = {c: list(sb) for c, _n, _d, sb in SECTIONS}
    def k(m):
        sl = subs.get(m["sec"], [])
        return (sidx.get(m["sec"], 99), sl.index(m["sub"]) if m["sub"] in sl else 99, sort_key(m))
    return sorted(maps, key=k)


def br_anchor(h):
    return "b-" + re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")


def map_anchor(m, ctx):
    """'#b-…' for a card's branch heading on its mindmap page ('#key-points' for key points), or '' if there is none."""
    if not ctx:
        return ""
    if ctx == "Key points":
        return "#key-points"
    d = m["data"]
    return "#" + br_anchor(ctx) if ctx in {b.get("h", "") for b in d.get("left", []) + d.get("right", [])} else ""


def branch(b, seen=None):
    a = br_anchor(b["h"])
    ida = f' id="{a}"' if seen is None or a not in seen else ""
    if seen is not None:
        seen.add(a)
    return f'<div class="br"{ida}><h3>{e(b["h"])}</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in b["items"])}</ul></div>'


def build_map_pages(maps):
    dest = os.path.join(OUT, "m")
    os.makedirs(dest, exist_ok=True)
    secinfo = {c: (n, sb, "s-" + re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")) for c, n, _d, sb in SECTIONS}
    secinfo["OT"] = ("Other", {}, "s-other")
    seq, keep = ordered(maps), set()
    rel = related(seq)
    rdg = related_diagrams(seq, json.load(open(os.path.join(ROOT, "site_diagrams.json"))))
    for i, m in enumerate(seq):
        d = m["data"]
        sname, subs, sid = secinfo.get(m["sec"], secinfo["OT"])
        crumb = f'<a href="../maps.html">All mindmaps</a> › <a href="../maps.html#{sid}">{e(sname)}</a>'
        if subs.get(m["sub"]):
            crumb += f' › {e(subs[m["sub"]])}'
        link = src_link(m)
        prev = seq[i - 1] if i > 0 and seq[i - 1]["sec"] == m["sec"] else None
        nxt = seq[i + 1] if i + 1 < len(seq) and seq[i + 1]["sec"] == m["sec"] else None
        pn = ""
        if prev or nxt:
            pn = '<nav class="pn" aria-label="More in this section">'
            if prev:
                pn += f'<a href="{prev["slug"]}.html"><small>← Previous</small> <b>{e(prev["title"])}</b></a>'
            if nxt:
                pn += f'<a class="nx" href="{nxt["slug"]}.html"><small>Next →</small> <b>{e(nxt["title"])}</b></a>'
            pn += "</nav>"
        rl = ""
        if rel.get(m["slug"]):
            rl = ('<section class="rel"><h2>Related mindmaps</h2><ul>' + "".join(
                f'<li><a href="{r["slug"]}.html"><b>{e(r["title"])}</b> <small>{e(secinfo.get(r["sec"], secinfo["OT"])[0])}</small></a></li>'
                for r in rel[m["slug"]]) + "</ul></section>")
        if rdg.get(m["slug"]):
            rl = ('<section class="rel rdg"><h2>Related diagrams</h2><ul>' + "".join(
                f'<li><a href="../diagrams/{i}.png" data-t="{e(t)}"><img src="../diagrams/{i}.png" alt="" loading="lazy" decoding="async">'
                f'<b>{e(t)}</b></a></li>' for i, t in rdg[m["slug"]]) + "</ul></section>" + DG_VIEWER) + rl
        centre = d.get("centre", [m["title"], ""])
        fc_href = f'../flashcards.html?sec={m["sec"]}&amp;map={quote(m["pmc"])}&amp;t={quote(m["title"])}'
        _cs = map_cards(m)
        _nv = sum(1 for c in _cs if c[1] == "vv")
        _nb = sum(1 for c in _cs if c[1] == "sb")
        _nq = len(_cs) - _nv - _nb
        _parts = [f'{_nq} flashcard{"s" if _nq != 1 else ""}'] + ([f'{_nb} exam question{"s" if _nb != 1 else ""}'] if _nb else []) + ([f'{_nv} viva scenario{"s" if _nv != 1 else ""}'] if _nv else [])
        fc_note = (", ".join(_parts[:-1]) + " and " + _parts[-1] if len(_parts) > 1 else _parts[0]) + " from this mindmap, with spaced repetition"
        _seen = set()
        page = head(f"{m['title']} · {SITE_TITLE}", f"{m['title']}: {m['tagline']}. One-page FRCA revision mindmap.",
                    "../", f"m/{m['slug']}.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="../index.html"><img src="../assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="../maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("maps.html", "../")}</div>
<main class="page"><p class="crumbs">{crumb}</p>
<h1>{e(m["title"])}</h1><p class="tagline">{e(m["tagline"])}</p>
<p class="bymeta">{e(m["source"])} · {m["year"]}</p>
<div class="acts"><a class="pri" href="../maps/{m["slug"]}.pdf" target="_blank" rel="noopener">{DL_ICON}A4 PDF</a>
{f'<a href="{e(link)}" target="_blank" rel="noopener">Original source ↗</a>' if link else ""}
<a href="{fc_href}">{QUIZ_ICON}Test me on this topic</a>
<a href="{e(report_href(m))}">{MAIL_ICON}Report an issue</a>
<button class="rvb" type="button" aria-pressed="false">{CHECK_ICON}<span>Mark as revised</span></button>
<button class="rvb stb" type="button" aria-pressed="false">{STAR_ICON}<span>Star</span></button></div>
<div class="hub"><div>{e(centre[0])}{f"<small>{e(centre[1])}</small>" if len(centre) > 1 and centre[1] else ""}</div></div>
<div class="halves"><section class="half l"><h2>{e(d.get("leftHeading", ""))}</h2>{"".join(branch(b, _seen) for b in d.get("left", []))}</section>
<section class="half r"><h2>{e(d.get("rightHeading", ""))}</h2>{"".join(branch(b, _seen) for b in d.get("right", []))}</section></div>
<div class="boxes"><section class="box kp" id="key-points"><h2>Key points</h2><ol>{"".join(f"<li>{e(x)}</li>" for x in d.get("keyPoints", []))}</ol></section>
<section class="box tp"><h2>Exam tips</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in d.get("tips", []))}</ul></section></div>
<section class="mynote empty" id="notes" data-s="{m["slug"]}"><h2>My notes</h2><p class="nh">Your own notes on this topic: mnemonics, local practice, things you keep forgetting. Saved in this browser only, and included in your backups. <a href="../notes.html">All my notes →</a></p>
<textarea id="ntx" rows="3" aria-label="My notes on {e(m["title"])}" placeholder="Add your notes…"></textarea><div class="nprint"></div><p class="nst" id="nst" aria-live="polite"></p></section>
<a class="testme" href="{fc_href}">{QUIZ_ICON}<span><b>Test me on this topic</b><small>{fc_note}</small></span><span class="go" aria-hidden="true">→</span></a>
<p class="cite">{e(m["citation"])}{f' <a href="{e(link)}" target="_blank" rel="noopener">{e(link)}</a>' if link else ""}</p>
{rl}{pn}</main>
<footer class="site">{FOOTER}</footer>
<script>(()=>{{const K="{RV_KEY}",S="{m["slug"]}",b=document.querySelector(".rvb"),t=b.querySelector("span");
const get=()=>{{try{{return new Set(JSON.parse(localStorage.getItem(K)||"[]"))}}catch(e){{return new Set()}}}};
const paint=()=>{{const d=get().has(S);b.setAttribute("aria-pressed",d);t.textContent=d?"Revised":"Mark as revised"}};
b.addEventListener("click",()=>{{const r=get();r.has(S)?r.delete(S):r.add(S);try{{localStorage.setItem(K,JSON.stringify([...r]))}}catch(e){{}}paint()}});
paint();addEventListener("pageshow",paint)}})()</script><script>{MAPNOTE_JS}</script>{THEME_JS}</body></html>"""
        fn = m["slug"] + ".html"
        keep.add(fn)
        open(os.path.join(dest, fn), "w").write(page)
    for f in os.listdir(dest):
        if f not in keep:
            os.remove(os.path.join(dest, f))
    urls = ["", "guide.html", "maps.html", "diagrams.html", "links.html", "conferences.html", "exams.html", "flashcards.html", "questions.html"] + [f"m/{m['slug']}.html" for m in seq]
    open(os.path.join(OUT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")


MAPNOTE_JS = r"""(()=>{const sec=document.getElementById('notes'),S=sec.dataset.s,tx=document.getElementById('ntx'),st=document.getElementById('nst'),pr=sec.querySelector('.nprint'),sb=document.querySelector('.stb');
const grow=()=>{tx.style.height='auto';tx.style.height=Math.max(tx.scrollHeight+2,72)+'px'};
const when=t=>{const d=new Date(t),n=new Date();return d.toDateString()===n.toDateString()?'today at '+d.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}):d.toLocaleDateString()};
function load(){const n=frcaNotes.all()[S];if(document.activeElement!==tx)tx.value=n?n.t:'';pr.textContent=tx.value;sec.classList.toggle('empty',!tx.value.trim());st.textContent=n?'Saved '+when(n.at):'';grow()}
let tm;tx.addEventListener('input',()=>{grow();st.textContent='Saving…';clearTimeout(tm);tm=setTimeout(()=>{frcaNotes.set(S,tx.value);pr.textContent=tx.value;sec.classList.toggle('empty',!tx.value.trim());st.textContent=tx.value.trim()?'Saved':'Note cleared'},400)});
tx.addEventListener('blur',()=>{if(tm){clearTimeout(tm);tm=0;frcaNotes.set(S,tx.value);load()}});
const ps=()=>{const on=frcaStar.get('maps').has(S);sb.setAttribute('aria-pressed',on);sb.querySelector('span').textContent=on?'Starred':'Star'};
sb.addEventListener('click',()=>frcaStar.toggle('maps',S));addEventListener('frca-star',ps);
addEventListener('storage',e=>{if(e.key==='frca-notes-v1')load()});addEventListener('pageshow',()=>{load();ps()});load();ps()})()"""

DG_VIEWER = """<div id="dgp" aria-hidden="true"><img alt=""></div>
<dialog id="lb" aria-label="Diagram viewer"><button class="x" type="button" aria-label="Close">×</button>
<figure><img alt=""><figcaption></figcaption></figure></dialog>
<script>(()=>{const r=document.querySelector('.rdg'),lb=document.getElementById('lb'),li=lb.querySelector('img'),lc=lb.querySelector('figcaption'),
pv=document.getElementById('dgp'),pi=pv.querySelector('img'),hov=matchMedia('(hover:hover) and (pointer:fine)').matches;
let t=0;
function place(){const b=r.querySelector('ul').getBoundingClientRect(),w=pv.offsetWidth,h=pv.offsetHeight,
x=Math.max(16,Math.min(b.left+b.width/2-w/2,innerWidth-w-16)),y=b.top-h-12>=8?b.top-h-12:Math.min(b.bottom+12,innerHeight-h-8);
pv.style.left=x+'px';pv.style.top=Math.max(8,y)+'px'}
function hide(){clearTimeout(t);t=setTimeout(()=>pv.classList.remove('on'),120)}
r.querySelectorAll('a').forEach(a=>{
a.addEventListener('click',e=>{e.preventDefault();clearTimeout(t);pv.classList.remove('on');li.src=a.getAttribute('href');li.alt=a.dataset.t;lc.textContent=a.dataset.t;lb.showModal()});
if(hov){a.addEventListener('mouseenter',()=>{clearTimeout(t);const u=a.getAttribute('href');if(pi.getAttribute('src')!==u)pi.src=u;
if(!pv.classList.contains('on')){place();pv.classList.add('on')}});a.addEventListener('mouseleave',hide)}});
addEventListener('scroll',()=>{clearTimeout(t);pv.classList.remove('on')},{passive:true});
lb.querySelector('.x').addEventListener('click',()=>lb.close());lb.addEventListener('click',e=>{if(e.target===lb)lb.close()})})()</script>"""

MAPSEL_JS = r"""
(()=>{const SK='frca-dl-sel',cards=[...document.querySelectorAll('.card')],bar=document.getElementById('selbar'),seln=document.getElementById('seln');
let sel=new Set();try{sel=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}
const chosen=()=>cards.filter(c=>sel.has(c.dataset.s));
function sync(){cards.forEach(c=>{const on=sel.has(c.dataset.s);c.querySelector('.pk input').checked=on;c.classList.toggle('pick',on)});
 const n=chosen().length;bar.hidden=!n;seln.textContent=n+(n===1?' map selected':' maps selected');try{localStorage.setItem(SK,JSON.stringify([...sel]))}catch(_){}}
cards.forEach(c=>c.querySelector('.pk input').addEventListener('change',ev=>{ev.target.checked?sel.add(c.dataset.s):sel.delete(c.dataset.s);sync()}));
document.getElementById('selall').addEventListener('click',()=>{cards.filter(c=>!c.classList.contains('hidden')&&c.offsetParent!==null).forEach(c=>sel.add(c.dataset.s));sync()});
document.getElementById('selclr').addEventListener('click',()=>{sel.clear();sync()});
async function grab(b,c){const out=[];let k=0;for(const x of c){b.textContent='Fetching '+(++k)+' of '+c.length+'…';
 const r=await fetch('maps/'+x.dataset.s+'.pdf');if(!r.ok)throw new Error('could not fetch '+x.dataset.s);out.push({s:x.dataset.s,data:new Uint8Array(await r.arrayBuffer())})}return out}
function save(blob,name){const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),5000)}
function run(id,fn){document.getElementById(id).addEventListener('click',async ev=>{const b=ev.currentTarget,c=chosen();if(!c.length)return;const lab=b.textContent;
 bar.querySelectorAll('button').forEach(x=>x.disabled=true);try{await fn(b,c)}catch(err){alert('Sorry, the download failed: '+err.message)}
 finally{bar.querySelectorAll('button').forEach(x=>x.disabled=false);b.textContent=lab}})}
run('selzip',async(b,c)=>{const f=await grab(b,c);b.textContent='Zipping…';
 save(frcaZip(f.map((x,i)=>({name:String(i+1).padStart(3,'0')+'-'+x.s+'.pdf',data:x.data}))),'frca-mindmaps-'+c.length+'.zip');if(window.gcEvent)gcEvent('maps/zip-selected','Selected maps ZIP')});
let libP=null;const lib=()=>libP||(libP=new Promise((ok,no)=>{const s=document.createElement('script');s.src='assets/pdf-lib.min.js';s.onload=()=>ok(window.PDFLib);s.onerror=()=>{libP=null;no(new Error('could not load the PDF tool'))};document.head.appendChild(s)}));
run('selone',async(b,c)=>{b.textContent='Loading…';const L=await lib(),f=await grab(b,c),doc=await L.PDFDocument.create();let k=0;
 for(const x of f){b.textContent='Combining '+(++k)+' of '+f.length+'…';const d=await L.PDFDocument.load(x.data,{ignoreEncryption:true});
  (await doc.copyPages(d,d.getPageIndices())).forEach(p=>doc.addPage(p))}
 doc.setTitle('Mindmaps for the FRCA: '+c.length+' maps');b.textContent='Saving…';
 save(new Blob([await doc.save()],{type:'application/pdf'}),'frca-mindmaps-'+c.length+'.pdf');if(window.gcEvent)gcEvent('maps/pdf-selected','Selected maps combined PDF')});
sync();window.addEventListener('pageshow',()=>{try{sel=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}sync()})})();
"""


ZIP_JS = r"""
const CRC=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
function crc32(b){let c=0xFFFFFFFF;for(let i=0;i<b.length;i++)c=CRC[(c^b[i])&255]^(c>>>8);return(c^0xFFFFFFFF)>>>0}
function frcaZip(files){const enc=new TextEncoder(),parts=[],cen=[];let off=0;
 for(const f of files){const nm=enc.encode(f.name),d=f.data,c=crc32(d),h=new DataView(new ArrayBuffer(30));
  h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(8,0,true);h.setUint32(14,c,true);h.setUint32(18,d.length,true);h.setUint32(22,d.length,true);h.setUint16(26,nm.length,true);
  parts.push(h,nm,d);const g=new DataView(new ArrayBuffer(46));g.setUint32(0,0x02014b50,true);g.setUint16(4,20,true);g.setUint16(6,20,true);g.setUint32(16,c,true);
  g.setUint32(20,d.length,true);g.setUint32(24,d.length,true);g.setUint16(28,nm.length,true);g.setUint32(42,off,true);cen.push(g,nm);off+=30+nm.length+d.length}
 let cl=0;cen.forEach(x=>cl+=x.byteLength);const z=new DataView(new ArrayBuffer(22));z.setUint32(0,0x06054b50,true);z.setUint16(8,files.length,true);z.setUint16(10,files.length,true);
 z.setUint32(12,cl,true);z.setUint32(16,off,true);return new Blob([...parts,...cen,z],{type:'application/zip'})}
"""

DIAG_JS = r"""
(()=>{const figs=[...document.querySelectorAll('.dg')],q=document.getElementById('dq'),chips=[...document.querySelectorAll('.chips button')],cnt=document.getElementById('dcount');
let cat='All';
function filt(){const t=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let n=0;
 figs.forEach(f=>{const ok=(cat==='All'||f.dataset.c===cat)&&t.every(w=>f.dataset.q.includes(w));f.hidden=!ok;n+=ok});cnt.textContent=n+(n===1?' diagram':' diagrams')}
chips.forEach(b=>b.addEventListener('click',()=>{cat=b.dataset.c;chips.forEach(x=>x.setAttribute('aria-pressed',x===b));filt()}));
q.addEventListener('input',filt);
const lb=document.getElementById('lb'),li=lb.querySelector('img'),lc=lb.querySelector('figcaption'),lo=lb.querySelector('a.full');let cur=-1;
function vis(){return figs.filter(f=>!f.hidden)}
function show(f){const v=vis();cur=v.indexOf(f);const a=f.querySelector('a');li.src=a.getAttribute('href');li.alt=f.dataset.t;
 lc.textContent=f.dataset.t+' · '+f.dataset.c;lo.href=a.getAttribute('href');if(!lb.open)lb.showModal();if(window.gcEvent)gcEvent('diagram/'+f.dataset.id,'Diagram opened')}
function step(d){const v=vis();if(!v.length)return;show(v[(cur+d+v.length)%v.length])}
figs.forEach(f=>f.querySelector('a').addEventListener('click',e=>{e.preventDefault();show(f)}));
lb.querySelector('.x').addEventListener('click',()=>lb.close());lb.querySelector('.pv').addEventListener('click',()=>step(-1));lb.querySelector('.nx').addEventListener('click',()=>step(1));
lb.addEventListener('click',e=>{if(e.target===lb)lb.close()});
lb.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')step(-1);if(e.key==='ArrowRight')step(1)});
let sx=null;lb.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});lb.addEventListener('touchend',e=>{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>50)step(dx<0?1:-1);sx=null});
const SK='dgSel',bar=document.getElementById('selbar'),seln=document.getElementById('seln');
let sel=new Set();try{sel=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}
function chosen(){return figs.filter(f=>sel.has(f.dataset.id))}
function sync(){figs.forEach(f=>{const on=sel.has(f.dataset.id);f.querySelector('.pick input').checked=on;f.classList.toggle('sel',on)});
 const n=chosen().length;bar.hidden=!n;seln.textContent=n+' selected';try{localStorage.setItem(SK,JSON.stringify([...sel]))}catch(_){}}
figs.forEach(f=>f.querySelector('.pick input').addEventListener('change',ev=>{ev.target.checked?sel.add(f.dataset.id):sel.delete(f.dataset.id);sync()}));
document.getElementById('selall').addEventListener('click',()=>{vis().forEach(f=>sel.add(f.dataset.id));sync()});
document.getElementById('selclr').addEventListener('click',()=>{sel.clear();sync()});
document.getElementById('selzip').addEventListener('click',async ev=>{const b=ev.currentTarget,c=chosen();if(!c.length)return;b.disabled=true;const lab=b.textContent;
 try{const files=[];let k=0;for(const f of c){b.textContent='Fetching '+(++k)+'/'+c.length+'…';const r=await fetch('diagrams/'+f.dataset.id+'.png');files.push({name:String(k).padStart(2,'0')+'-'+f.dataset.id+'.png',data:new Uint8Array(await r.arrayBuffer())})}
  const u=URL.createObjectURL(frcaZip(files)),a=document.createElement('a');a.href=u;a.download='frca-diagrams-'+c.length+'.zip';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);
  if(window.gcEvent)gcEvent('diagrams/zip','Selected diagrams ZIP')}catch(err){alert('Sorry, the download failed: '+err.message)}finally{b.disabled=false;b.textContent=lab}});
document.getElementById('selpdf').addEventListener('click',()=>{const c=chosen();if(!c.length)return;const w=window.open('','_blank');if(!w){alert('Please allow pop-ups to print the selected diagrams.');return}
 const base=location.href.replace(/[^/]*$/,''),esc=s=>s.replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));
 w.document.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>FRCA diagrams ('+c.length+')</title><style>@page{size:A4;margin:12mm}body{margin:0;font-family:system-ui,sans-serif}.p{height:270mm;display:flex;flex-direction:column;align-items:center;justify-content:center;break-after:page}.p:last-child{break-after:auto}img{max-width:100%;max-height:255mm;object-fit:contain}p{font-size:10pt;color:#555;margin:4mm 0 0}.hint{padding:1rem;text-align:center;color:#555}@media print{.hint{display:none}}</style></head><body><div class="hint">Use your browser\'s print dialog and choose “Save as PDF”.</div>'
  +c.map(f=>'<div class="p"><img src="'+base+'diagrams/'+f.dataset.id+'.png" alt=""><p>'+esc(f.dataset.t)+'</p></div>').join('')+'</body></html>');
 w.document.close();const imgs=[...w.document.images];let left=imgs.length;const go=()=>{if(--left<=0)setTimeout(()=>w.print(),200)};
 imgs.forEach(i=>i.complete?go():(i.onload=i.onerror=go));if(window.gcEvent)gcEvent('diagrams/print','Selected diagrams print')});
sync();
filt();
const h=decodeURIComponent(location.hash.slice(1)),hf=h&&document.getElementById(h);if(hf&&hf.classList.contains('dg')){hf.scrollIntoView({block:'center'});show(hf)}})();
"""


def build_diagrams_page():
    items = json.load(open(os.path.join(ROOT, "site_diagrams.json")))
    src = os.path.join(ROOT, "diagrams")
    dest = os.path.join(OUT, "diagrams")
    os.makedirs(dest, exist_ok=True)
    keep = set()
    for i, _t, _c in items:
        keep.add(i + ".png")
        a, b = os.path.join(src, i + ".png"), os.path.join(dest, i + ".png")
        if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a):
            shutil.copy2(a, b)
    for f in os.listdir(dest):
        if f not in keep:
            os.remove(os.path.join(dest, f))
    pdf_src = os.path.join(src, "must-know-diagrams.pdf")
    pdf_dst = os.path.join(OUT, "downloads", "must-know-diagrams.pdf")
    if not os.path.exists(pdf_dst) or os.path.getmtime(pdf_dst) < os.path.getmtime(pdf_src):
        shutil.copy2(pdf_src, pdf_dst)
    eq_src = os.path.join(ROOT, "equations", "frca-equations.pdf")
    eq_dst = os.path.join(OUT, "downloads", "frca-equations.pdf")
    if not os.path.exists(eq_dst) or os.path.getmtime(eq_dst) < os.path.getmtime(eq_src):
        shutil.copy2(eq_src, eq_dst)
    cats = ["All"] + sorted({c for _i, _t, c in items})
    chips = "".join(f'<button type="button" data-c="{e(c)}" aria-pressed="{str(c == "All").lower()}">{e(c)}'
                    f'{"" if c == "All" else f" <span>{sum(1 for x in items if x[2] == c)}</span>"}</button>' for c in cats)
    figs = "".join(
        f'<figure class="dg" id="d-{i}" data-id="{i}" data-c="{e(c)}" data-t="{e(t)}" data-q="{e((t + " " + c).lower())}">'
        f'<label class="pick" title="Select for download"><input type="checkbox" aria-label="Select {e(t)}"></label>'
        f'<a href="diagrams/{i}.png"><img src="diagrams/{i}.png" alt="{e(t)}" loading="lazy" decoding="async"></a>'
        f'<figcaption>{e(t)} <small>{e(c)}</small></figcaption></figure>'
        for i, t, c in sorted(items, key=lambda x: (x[2], x[1].lower())))
    search_icon = ('<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" '
                   'd="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg>')
    pdf_mb = mb(os.path.getsize(pdf_dst))
    eq_mb = mb(os.path.getsize(eq_dst))
    return head(f"Must-know diagrams · {SITE_TITLE}",
                f"{len(items)} must-know FRCA diagrams and graphs: anatomy, physiology, pharmacology, physics and clinical measurement.",
                "", "diagrams.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("diagrams.html", "")}</div>
<main class="page wide"><div class="intro"><h1>Must-know diagrams</h1>
<p>{len(items)} diagrams and graphs that come up again and again in the FRCA: anatomy, physiology, pharmacology, physics and clinical measurement. Rescued from the original Mindmaps for the FRCA site. Tap a diagram to enlarge it; use the arrow keys or swipe to move through them. Tick the box on any diagrams you want, then download just those as a ZIP or a PDF.</p>
<div class="acts"><a class="pri" href="downloads/must-know-diagrams.pdf" download>{DL_ICON}Download all as PDF · {pdf_mb}</a>
<a href="downloads/frca-equations.pdf" download>{DL_ICON}Key FRCA equations (PDF) · {eq_mb}</a>
<a href="flashcards.html">Practise as flashcards</a></div></div>
<div class="dtools"><div class="chips" role="group" aria-label="Filter by subject">{chips}</div>
<label class="search">{search_icon}<input id="dq" type="search" aria-label="Search diagrams" placeholder="Search diagrams…" autocomplete="off"></label>
<span id="dcount" class="dcount" aria-live="polite"></span></div>
<div class="dgrid">{figs}</div></main>
<div id="selbar" hidden role="region" aria-label="Selected diagrams"><b id="seln">0 selected</b>
<button type="button" id="selall">Select all shown</button><button type="button" id="selclr">Clear</button>
<button type="button" class="pri" id="selzip">Download ZIP</button><button type="button" id="selpdf">Print / save as PDF</button></div>
<dialog id="lb" aria-label="Diagram viewer"><button class="x" type="button" aria-label="Close">×</button>
<button class="pv" type="button" aria-label="Previous diagram">‹</button><button class="nx" type="button" aria-label="Next diagram">›</button>
<figure><img alt=""><figcaption></figcaption></figure><a class="full" href="#" target="_blank" rel="noopener">Open full size ↗</a></dialog>
<footer class="site">{FOOTER}</footer><script>{ZIP_JS}</script><script>{DIAG_JS}</script>{THEME_JS}</body></html>"""


LINK_ORDER = ["Colleges & official bodies", "Emergencies", "National audits & reports", "Journals", "Exam prep & learning",
              "FOAMed, blogs & podcasts", "Podcasts", "Specialist societies", "Regional & ultrasound", "Clinical tools & references",
              "Global health", "Wellbeing & careers"]
LINKS_JS = r"""
(()=>{const q=document.getElementById('lq'),cards=[...document.querySelectorAll('.lk')],secs=[...document.querySelectorAll('.lsec')],cnt=document.getElementById('lcount');
function f(){const t=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let n=0;
 cards.forEach(c=>{const ok=t.every(w=>c.dataset.q.includes(w));c.hidden=!ok;n+=ok});
 secs.forEach(s=>{s.hidden=!s.querySelector('.lk:not([hidden])')});cnt.textContent=n+(n===1?' site':' sites')}
q.addEventListener('input',f);f()})();
"""


def build_links_page():
    import csv
    from urllib.parse import urlparse
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "link_candidates.csv")))
            if not r["Link check (2 Dec 2026)"].startswith("Check")]
    cats = [c for c in LINK_ORDER if any(r["Category"] == c for r in rows)]
    cats += sorted({r["Category"] for r in rows} - set(cats))
    chips, body = [], []
    for c in cats:
        items = sorted([r for r in rows if r["Category"] == c], key=lambda r: r["Site"].lower())
        sid = "l-" + re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
        chips.append(f'<a href="#{sid}">{e(c)} <span>{len(items)}</span></a>')
        cards = "".join(
            f'<li class="lk" data-q="{e((r["Site"] + " " + r["What it is"] + " " + c + " " + urlparse(r["URL"]).netloc).lower())}">'
            f'<a href="{e(r["URL"])}" target="_blank" rel="noopener"><b>{e(r["Site"])} <span aria-hidden="true">↗</span></b> '
            f'<span class="d">{e(r["What it is"])}</span> <small>{e(urlparse(r["URL"]).netloc.removeprefix("www."))}</small></a></li>'
            for r in items)
        body.append(f'<section class="lsec" id="{sid}"><h2>{e(c)}</h2><ul class="lgrid">{cards}</ul></section>')
    search_icon = ('<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" '
                   'd="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg>')
    return head(f"Useful links · {SITE_TITLE}",
                f"{len(rows)} hand-picked websites for FRCA revision and anaesthesia: colleges, guidelines, journals, exam prep and FOAMed.",
                "", "links.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("links.html", "")}</div>
<main class="page wide"><div class="intro"><h1>Useful links</h1>
<p>{len(rows)} websites worth knowing for the FRCA and beyond: colleges and guidelines, national audits, journals, exam preparation, FOAMed, specialist societies and clinical tools. All open in a new tab. Inclusion is not an endorsement, and some sites need a login or subscription. Know a good one that is missing, or found a broken link? Email {MAILTO}. Looking for meetings? See <a href="conferences.html">upcoming conferences (UK, Europe and international)</a>.</p></div>
<div class="dtools"><nav class="ljump" aria-label="Jump to category">{"".join(chips)}</nav>
<label class="search">{search_icon}<input id="lq" type="search" aria-label="Search links" placeholder="Search links…" autocomplete="off"></label>
<span id="lcount" class="dcount" aria-live="polite"></span></div>
{"".join(body)}</main>
<footer class="site">{FOOTER}</footer><script>{LINKS_JS}</script>{THEME_JS}</body></html>""", len(rows)


CONF_JS = r"""
(()=>{const t=new Date();t.setHours(0,0,0,0);
document.querySelectorAll('.cf').forEach(c=>{if(new Date(c.dataset.end+'T23:59:59')<t)c.remove()});
document.querySelectorAll('.cmon').forEach(m=>{if(!m.querySelector('.cf'))m.remove()});
const n=document.querySelectorAll('.cf').length,c=document.getElementById('ccount');if(c)c.textContent=n+(n===1?' upcoming meeting':' upcoming meetings');
if(!n)document.getElementById('cnone').hidden=false})();
"""


def build_conferences_page():
    import datetime as dt
    data = json.load(open(os.path.join(ROOT, "conferences.json")))
    today = dt.date.today()
    evs = sorted((ev for ev in data["events"] if dt.date.fromisoformat(ev["end"]) >= today), key=lambda ev: ev["start"])

    def when(a, b):
        a, b = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
        if a == b:
            return f"{a.day}", f"{a:%b %Y}"
        if a.month == b.month:
            return f"{a.day}–{b.day}", f"{a:%b %Y}"
        return f"{a.day} {a:%b}–{b.day} {b:%b}", f"{b:%Y}"

    icsfiles = conference_ics(data, evs)
    months, order = {}, []
    for ev in evs:
        k = dt.date.fromisoformat(ev["start"]).strftime("%B %Y")
        if k not in months:
            months[k] = []; order.append(k)
        d1, d2 = when(ev["start"], ev["end"])
        months[k].append(
            f'<li class="cf" data-end="{ev["end"]}"><a class="cc" href="{e(ev["url"])}" target="_blank" rel="noopener">'
            f'<span class="dt">{e(d1)}<small>{e(d2)}</small></span><span><b>{e(ev["name"])} <span aria-hidden="true">↗</span></b>'
            f'<span class="o">{e(ev["org"])}</span><span class="pl">{e(ev["place"])}</span>'
            f'<span class="rg">{e(ev["region"])}</span></span></a>'
            f'<a class="ics" href="cal/{ev["ics"]}" download aria-label="Add {e(ev["name"])} to calendar">{CAL_ICON}Add to calendar</a></li>')
    body = "".join(f'<section class="cmon"><h2>{e(k)}</h2><ul class="lgrid">{"".join(months[k])}</ul></section>' for k in order)
    tba = "".join(f'<li><a href="{e(t["url"])}" target="_blank" rel="noopener">{e(t["name"])}</a><span>{e(t["when"])}</span></li>'
                  for t in data["tba"])
    return head(f"Upcoming conferences · {SITE_TITLE}",
                "Upcoming UK, European and major international anaesthesia, intensive care, pain and resuscitation conferences.",
                "", "conferences.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="links.html" aria-label="Useful links">← <span>Useful links</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("conferences.html", "")}</div>
<main class="page wide"><div class="intro"><h1>Upcoming conferences</h1>
<p>Major UK and European meetings in anaesthesia, intensive care, pain and resuscitation, run by the colleges and societies on the <a href="links.html">useful links</a> page, plus the biggest international congresses (marked <em>International</em>). Meetings drop off this list automatically once they have finished. <span id="ccount"></span></p>
<p><small>Dates last checked {e(data["checked"])}. Always confirm dates, venue and registration on the organiser's website before booking. Know of a meeting that is missing? Email {MAILTO}.</small></p>
<p class="allics"><a class="ics" href="cal/conferences-all.ics" download>{CAL_ICON}Add all {len(evs)} to calendar</a></p></div>
{body}<p id="cnone" class="cnone" hidden>No upcoming meetings are listed right now. Check back soon.</p>
<section class="lsec"><h2>Dates not yet announced</h2><p>These regular meetings had not published their next dates when this list was last checked.</p><ul class="tba">{tba}</ul></section>
</main>
<footer class="site">{FOOTER}</footer><script>{CONF_JS}</script>{THEME_JS}</body></html>""", icsfiles


CAL_ICON = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M7 2h2v2h6V2h2v2h3a1 1 0 0 1 1 1v15a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h3V2Zm12 8H5v9h14v-9ZM5 6v2h14V6H5Zm6 5h2v2.5h2.5v2H13V18h-2v-2.5H8.5v-2H11V11Z"/></svg>'


def _ics_esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _ics_fold(line):
    """Fold a content line at 75 octets (RFC 5545), never splitting a UTF-8 character."""
    b, out, limit = line.encode(), [], 75
    while len(b) > limit:
        cut = limit
        while cut and (b[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(b[:cut])
        b, limit = b[cut:], 74
    out.append(b)
    return b"\r\n ".join(out).decode()


def ics_events(events, stamp):
    """events: dicts with uid, summary, start, end (ISO dates, inclusive) and optional location, url, desc."""
    import datetime as dt
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{SITE_TITLE}//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    for ev in events:
        s = dt.date.fromisoformat(ev["start"])
        f = dt.date.fromisoformat(ev["end"]) + dt.timedelta(days=1)
        lines += ["BEGIN:VEVENT", f"UID:{ev['uid']}@mindmaps-for-the-frca", f"DTSTAMP:{stamp}T000000Z",
                  f"DTSTART;VALUE=DATE:{s:%Y%m%d}", f"DTEND;VALUE=DATE:{f:%Y%m%d}", f"SUMMARY:{_ics_esc(ev['summary'])}",
                  "TRANSP:TRANSPARENT"]
        if ev.get("location"):
            lines.append(f"LOCATION:{_ics_esc(ev['location'])}")
        if ev.get("url"):
            lines.append(f"URL:{ev['url']}")
        if ev.get("desc"):
            lines.append(f"DESCRIPTION:{_ics_esc(ev['desc'])}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(_ics_fold(x) for x in lines) + "\r\n"


def write_ics(files):
    """files: {name: text}. Writes site/cal/*.ics and removes stale ones."""
    dest = os.path.join(OUT, "cal")
    os.makedirs(dest, exist_ok=True)
    for n, t in files.items():
        with open(os.path.join(dest, n), "w", newline="") as fh:
            fh.write(t)
    for f in os.listdir(dest):
        if f not in files:
            os.remove(os.path.join(dest, f))


def _stamp(checked):
    import datetime as dt
    return dt.datetime.strptime(checked, "%d %B %Y").strftime("%Y%m%d")


def conference_ics(data, evs):
    stamp, files, allev = _stamp(data["checked"]), {}, []
    for ev in evs:
        sl = re.sub(r"[^a-z0-9]+", "-", ev["name"].lower()).strip("-")[:50].rstrip("-")
        if ev["start"][:4] not in sl:
            sl += "-" + ev["start"][:4]
        x = dict(uid=f"conf-{sl}", summary=ev["name"], start=ev["start"], end=ev["end"], location=ev["place"], url=ev["url"],
                 desc=f'{ev["org"]}. Confirm dates and registration at {ev["url"]} (listed on {SITE_URL}/conferences.html)')
        ev["ics"] = f"conf-{sl}.ics"
        files[ev["ics"]] = ics_events([x], stamp)
        allev.append(x)
    files["conferences-all.ics"] = ics_events(allev, stamp)
    return files


EXAMS_JS = r"""
(()=>{const t=new Date();t.setHours(0,0,0,0);const D=s=>new Date(s+'T00:00:00'),days=s=>Math.round((D(s)-t)/864e5);
const f=s=>D(s).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'}),pl=n=>n+(n===1?' day':' days');
document.querySelectorAll('.ex').forEach(c=>{const d=c.dataset;if(D(d.end)<t){c.remove();return}
const st=c.querySelector('.st');let h='',k='';
if(d.open&&days(d.open)>0){h='Applications open '+f(d.open)+' ('+pl(days(d.open))+')';k='soon'}
else if(d.close&&days(d.close)>=0){const n=days(d.close);h='Applications open now · close '+f(d.close)+' at 5pm ('+(n?pl(n)+' left':'today')+')';k=n<=14?'urgent':'open'}
else if(days(d.start)>0){h='Applications closed · exam in '+pl(days(d.start));k='closed'}
else{h='Exam in progress';k='closed'}
st.textContent=h;st.className='st '+k});
const n=document.querySelectorAll('.ex').length,c=document.getElementById('xcount');if(c)c.textContent=n+(n===1?' upcoming sitting':' upcoming sittings');
if(!n)document.getElementById('xnone').hidden=false})();
"""


def build_exams_page():
    import datetime as dt
    data = json.load(open(os.path.join(ROOT, "exams.json")))
    today, stamp = dt.date.today(), _stamp(data["checked"])
    exs = sorted((x for x in data["exams"] if dt.date.fromisoformat(x["end"]) >= today), key=lambda x: x["start"])
    fd = lambda s: f"{dt.date.fromisoformat(s):%-d %b %Y}"
    files, cards = {}, []
    for x in exs:
        evs = []
        if x.get("apps_open"):
            evs.append(dict(uid=f'{x["id"]}-open', summary=f'Applications open: {x["name"]}', start=x["apps_open"], end=x["apps_open"], url=x["url"],
                            desc="RCoA applications open at 9am. Confirm on the RCoA website."))
        if x.get("ra_deadline"):
            evs.append(dict(uid=f'{x["id"]}-ra', summary=f'Reasonable adjustments deadline: {x["name"]}', start=x["ra_deadline"], end=x["ra_deadline"], url=x["url"]))
        if x.get("apps_close"):
            evs.append(dict(uid=f'{x["id"]}-close', summary=f'Applications close 5pm: {x["name"]}', start=x["apps_close"], end=x["apps_close"], url=x["url"],
                            desc="RCoA applications close at 5pm; late applications are not accepted. Confirm on the RCoA website."))
        evs.append(dict(uid=f'{x["id"]}-exam', summary=x["name"], start=x["start"], end=x["end"], url=x["url"], desc=f'{x["when"]}. Confirm on the RCoA website.'))
        if x.get("results"):
            evs.append(dict(uid=f'{x["id"]}-results', summary=f'Results: {x["name"]}', start=x["results"], end=x["results"], url=x["url"]))
        evs = [v for v in evs if dt.date.fromisoformat(v["end"]) >= today]
        files[f'exam-{x["id"]}.ics'] = ics_events(evs, stamp)
        rows = []
        if x.get("apps_open"):
            rows.append(("Applications", f'{fd(x["apps_open"])} – {fd(x["apps_close"])}'))
        if x.get("ra_deadline"):
            rows.append(("Reasonable adjustments by", fd(x["ra_deadline"])))
        if x.get("results"):
            rows.append(("Results", fd(x["results"])))
        dl = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in rows)
        warn = "" if x.get("verified") else '<p class="unv">From a third-party listing: confirm with the RCoA.</p>'
        note = f'<p class="xn">{e(x["note"])}</p>' if x.get("note") else ""
        cards.append(
            f'<li class="ex {x["part"].lower()}" data-start="{x["start"]}" data-end="{x["end"]}" data-open="{x.get("apps_open", "")}" data-close="{x.get("apps_close", "")}">'
            f'<span class="pt">{e(x["part"])}</span><h2><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["name"])} <span aria-hidden="true">↗</span></a></h2>'
            f'<p class="wh">{e(x["when"])}</p><p class="st"></p><dl>{dl}</dl>{note}{warn}'
            f'<a class="ics" href="cal/exam-{x["id"]}.ics" download>{CAL_ICON}Add dates to calendar</a></li>')
    changes = "".join(f"<p>{e(c)}</p>" for c in data["changes"])
    return head(f"FRCA exam dates · {SITE_TITLE}",
                "Upcoming Primary and Final FRCA exam dates and application windows, with countdowns and calendar downloads.",
                "", "exams.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("exams.html", "")}</div>
<main class="page wide"><div class="intro"><h1>FRCA exam dates</h1>
<p>Upcoming Primary and Final FRCA sittings with their application windows. The countdowns update each day, and sittings drop off once they have finished. Use <b>Add dates to calendar</b> to save the application deadlines and exam days to your phone or computer. <span id="xcount"></span></p>
<p><small>Dates last checked {e(data["checked"])}. The <a href="https://www.rcoa.ac.uk/examinations/frca-examination-information/examination-calendars" target="_blank" rel="noopener">RCoA examination calendars</a> are the only authoritative source: always check there before applying. Applications open at 9am and close at 5pm on the dates shown. Spotted a wrong date? Email {MAILTO}.</small></p></div>
<ul class="exgrid">{"".join(cards)}</ul>
<p id="xnone" class="cnone" hidden>No upcoming sittings are listed right now. Check the RCoA website.</p>
<section class="lsec xres"><h2>Official RCoA practice materials</h2><p>Sample questions, SOE videos and examiners' reports published by the Royal College of Anaesthetists. All open on the RCoA website.</p><ul class="lgrid">{"".join(f'<li class="lk"><a href="{e(r["url"])}" target="_blank" rel="noopener"><b>{e(r["name"])} <span aria-hidden="true">↗</span></b><span class="d">{e(r["what"])}</span></a></li>' for r in data.get("resources", []))}</ul></section>
<section class="xchg"><h2>New exam formats from 2027</h2>{changes}<p><a href="{e(data["changes_url"])}" target="_blank" rel="noopener">RCoA: 2027 launch of the new FRCA exams ↗</a></p></section>
<p class="alt2">Revising? Try the <a href="flashcards.html">flashcards</a>, or see <a href="conferences.html">upcoming conferences</a>.</p>
</main>
<footer class="site">{FOOTER}</footer><script>{EXAMS_JS}</script>{THEME_JS}</body></html>""", files



QA_DIR = os.path.join(ROOT, "flashcards_qa")
SBA_DIR = os.path.join(ROOT, "flashcards_sba")
VIVA_DIR = os.path.join(ROOT, "flashcards_viva")
BASIC_VIVA_DIR = os.path.join(ROOT, "flashcards_viva_basic")
OLD_BEFORE = 2010  # maps from reviews older than this get an "older guidance" badge on their flashcards


def _rich(t):
    """Escape text, then allow **bold**."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(t))


def _viva_html(c):
    """(question html, answer html) for one viva card dict."""
    q = f'<p class="stem">{_rich(c["stem"])}</p>' + ("<ol class=\"vq\">" + "".join(f"<li>{_rich(x)}</li>" for x in c["questions"]) + "</ol>" if c.get("questions") else "")
    a = "".join(f'<h3>{_rich(sec["h"])}</h3><ul>' + "".join(f"<li>{_rich(x)}</li>" for x in sec["points"]) + "</ul>" for sec in c["answer"])
    if c.get("followup"):
        a += f'<p class="fu"><b>Examiner\'s follow-up:</b> {_rich(c["followup"])}</p>'
    return q, a


def basic_vivas(name):
    """Viva cards for one equation or diagram from flashcards_viva_basic/<name>: [(id suffix, q, a)]."""
    f = os.path.join(BASIC_VIVA_DIR, name)
    if not os.path.exists(f):
        return []
    return [("vv" + hashlib.md5(c["stem"].encode()).hexdigest()[:8], *_viva_html(c)) for c in json.load(open(f))]


def viva_cards(m):
    f = os.path.join(VIVA_DIR, re.sub(r"[^A-Za-z0-9-]", "_", m["pmc"]) + ".json")
    if not os.path.exists(f):
        return []
    out = []
    for c in json.load(open(f)):
        q, a = _viva_html(c)
        out.append(["v" + hashlib.md5(c["stem"].encode()).hexdigest()[:8], "vv", c.get("topic", "Viva scenario"), q, a])
    return out
_UNITS = (r"mg/kg/h|mg/kg/min|µg/kg/min|µg/kg/h|ml/kg/h|mL/kg/h|mg/kg|µg/kg|ng/ml|ng/mL|mg/l|mg/L|mmol/l|mmol/L|ml/kg|mL/kg|"
          r"l/min|L/min|ml/min|mL/min|cmH2O|cmH₂O|mmHg|kPa|MHz|kHz|Hz|°C|mg|µg|mcg|ng|kg|g|ml|mL|l|L|mmol|mEq|mosm|mOsm|"
          r"mA|mV|kV|V|J|W|Ω|cm|mm|nm|µm|m|%|hours?|hrs?|h|minutes?|mins?|min|seconds?|s|days?|weeks?|wk|months?|years?|yr|x|×|times|fold")
_NUM = re.compile(r"(?<![\w\-–/.·])((?:[<>≥≤~≈]\s?)?\d+(?:[.,]\d+)?(?:\s?(?:–|-|to)\s?\d+(?:[.,]\d+)?)?(?:\s?(?:" + _UNITS + r"))?)(?![\w/])")
_COLON = re.compile(r"^([^:]{2,45}):\s+(.{6,})$")


def _cloze(text):
    """Return (front_html, back_html) blanking one key fact, or None."""
    for mt in _NUM.finditer(text):
        tok = mt.group(1)
        if re.fullmatch(r"(19|20)\d\d", tok) or re.fullmatch(r"\d", tok):  # years and bare single digits are poor blanks
            continue
        a, b = mt.span(1)
        return (e(text[:a]) + '<span class="gap">?</span>' + e(text[b:]),
                e(text[:a]) + f"<mark>{e(tok)}</mark>" + e(text[b:]))
    mc = _COLON.match(text)
    if mc and len(mc.group(2).split()) >= 2:
        return (f'{e(mc.group(1))}: <span class="gap">?</span>', f"{e(mc.group(1))}: <mark>{e(mc.group(2))}</mark>")
    return None


def sba_cards(m):
    """Single-best-answer questions from flashcards_sba/<ID>.json. The answer html carries the correct index."""
    f = os.path.join(SBA_DIR, re.sub(r"[^A-Za-z0-9-]", "_", m["pmc"]) + ".json")
    if not os.path.exists(f):
        return []
    out = []
    for c in json.load(open(f)):
        q = (f'<p class="stem">{e(c["stem"])}</p><p class="lead">{e(c["lead"])}</p><ol class="opts">'
             + "".join(f"<li>{e(o)}</li>" for o in c["options"]) + "</ol>")
        a = f'<div class="sbx" data-ans="{int(c["answer"])}"><p>{e(c["explanation"])}</p></div>'
        out.append(["b" + hashlib.md5(c["stem"].encode()).hexdigest()[:8], "sb", c.get("topic", "Exam question"), q, a])
    return out


def map_cards(m):
    """Viva scenarios, single-best-answer questions, plus quick cards (hand-written Q&As if present, otherwise generated fill-the-gap and recall cards).
    Each card: [id, kind, context, question_html, answer_html, older_year_or_0]."""
    old = int(m["year"]) if int(m["year"]) < OLD_BEFORE else 0
    return [c + [old] for c in viva_cards(m) + sba_cards(m) + _quick_cards(m)]


def _quick_cards(m):
    d, out = m["data"], []
    hid = lambda t: hashlib.md5(t.encode()).hexdigest()[:8]
    qa_file = os.path.join(QA_DIR, re.sub(r"[^A-Za-z0-9-]", "_", m["pmc"]) + ".json")
    if os.path.exists(qa_file):
        for c in json.load(open(qa_file)):
            a = c["a"]
            ah = "<ul>" + "".join(f"<li>{e(x)}</li>" for x in a) + "</ul>" if isinstance(a, list) else f"<p>{e(a)}</p>"
            out.append(["q" + hid(c["q"]), "qa", c.get("topic", ""), e(c["q"]), ah])
        return out
    for b in d.get("left", []) + d.get("right", []):
        h, items, got = b.get("h", ""), b.get("items", []), 0
        for x in items:
            cz = _cloze(x)
            if cz:
                out.append(["z" + hid(h + x), "cz", h, *cz]); got += 1
        if items and not got:
            out.append(["r" + hid(h), "rc", "", e(h), "<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"])
    for x in d.get("keyPoints", []) + d.get("tips", []):
        cz = _cloze(x)
        if cz:
            out.append(["z" + hid("kp" + x), "cz", "Key points", *cz])
    kp = d.get("keyPoints", [])
    if kp:
        out.append(["k", "rc", "", "Key points", "<ol>" + "".join(f"<li>{e(x)}</li>" for x in kp) + "</ol>"])
    return out

FC_KEY = "frca-cards-v1"


def build_flashcard_data(maps):
    """Writes per-deck JSON for the flashcards page; returns the deck list (key, group, label, count, file)."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, "equations"))
    import make_equations as meq
    dest = os.path.join(OUT, "assets", "cards")
    os.makedirs(dest, exist_ok=True)
    keep, decks = set(), []

    def dump(name, obj):
        keep.add(name)
        json.dump(obj, open(os.path.join(dest, name), "w"), ensure_ascii=False, separators=(",", ":"))

    # viva rows carry 7 (equations) or 6 (diagrams) items; plain recall rows 5 or 4
    eq = []
    for si, (sname, _col, rows) in enumerate(meq.SECTIONS):
        for nm, f, nt in rows:
            slug = re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-')
            eq.append([f"e:{si}:{slug}", sname, nm, f.replace("   ·   ", '<span class="sep"></span>'), nt])
            eq += [[f"e:{si}:{slug}:{vid}", sname, nm, None, None, q, a] for vid, q, a in basic_vivas(f"e-{si}-{slug}.json")]
    dump("eq.json", eq)
    nv = lambda rows: sum(1 for r in rows if ":vv" in r[0])
    decks.append(("e:", "Key equations", "All equations", len(eq), "eq.json", nv(eq)))
    for si, (sname, _c, rows) in enumerate(meq.SECTIONS):
        sub = [r for r in eq if r[0].startswith(f"e:{si}:")]
        decks.append((f"e:{si}:", "Key equations", sname, len(sub), "eq.json", nv(sub)))

    dg = []
    for i, t, c in sorted(json.load(open(os.path.join(ROOT, "site_diagrams.json"))), key=lambda x: (x[2], x[1].lower())):
        dg.append([f"d:{c}:{i}", c, t, i])
        dg += [[f"d:{c}:{i}:{vid}", c, t, i, q, a] for vid, q, a in basic_vivas(f"dg-{i}.json")]
    dump("dg.json", dg)
    decks.append(("d:", "Must-know diagrams", "All diagrams", len(dg), "dg.json", nv(dg)))
    for c in sorted({x[1] for x in dg}):
        sub = [r for r in dg if r[1] == c]
        decks.append((f"d:{c}:", "Must-know diagrams", c, len(sub), "dg.json", nv(sub)))

    names = {c: n for c, n, _d, _s in SECTIONS}
    names["OT"] = "Other"
    for code in [c for c, *_ in SECTIONS] + ["OT"]:
        ms = [m for m in maps if m["sec"] == code]
        if not ms:
            continue
        out, n, nv, nb = [], 0, 0, 0
        for m in sorted(ms, key=lambda m: m["title"].lower()):
            cs = map_cards(m)
            out.append([m["pmc"], m["title"], m["slug"], [c + [map_anchor(m, c[2])] for c in cs]])
            n += len(cs)
            nv += sum(1 for c in cs if c[1] == "vv")
            nb += sum(1 for c in cs if c[1] == "sb")
        dump(f"m-{code}.json", out)
        decks.append((f"m:{code}:", "Mindmaps by section", names[code], n, f"m-{code}.json", nv, nb))
    for f in os.listdir(dest):
        if f not in keep:
            os.remove(os.path.join(dest, f))
    return [d + (0,) * (7 - len(d)) for d in decks]  # 6th item: viva scenarios; 7th: single-best-answer questions


FC_JS = r"""
(()=>{const K='__KEY__',DECKS=__DECKS__,IV=[1,3,7,16,35,90],NEW=20;
const today=()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5);
let S;try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){S={}}
const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}};
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const isV=k=>/:vv[0-9a-f]{8}$/.test(k)||(k.startsWith('m:')&&k[k.lastIndexOf(':')+1]==='v'),isB=k=>k.startsWith('m:')&&k[k.lastIndexOf(':')+1]==='b',
inMode=(k,md)=>md==='all'||(md==='viva'?isV(k):md==='sba'?isB(k):!isV(k)&&!isB(k));
const cnt=(d,md)=>md==='viva'?d[5]:md==='sba'?d[6]:md==='quick'?d[3]-d[5]-d[6]:d[3],kOk=(k,md)=>md==='all'||(md==='viva'?k.endsWith(' vv'):md==='sba'?k.endsWith(' sb'):!k.endsWith(' vv')&&!k.endsWith(' sb'));
const stats=(p,md)=>{let l=0,d=0,s=0,t=today();for(const k in S)if(k.startsWith(p)&&inMode(k,md)){s++;if(S[k][0]>0)l++;if(S[k][1]<=t)d++}return[l,d,s]};
const fmode=()=>(document.querySelector('[name=fmode]:checked')||{}).value||'all';
let PER=0;
function paintSit(){const el=$('#fsit'),v=frcaSit.get(),d=frcaSit.days(),[tn,tr]=frcaDay.today(),st=frcaDay.streak(),tb=$('#todayGo');PER=0;
const tally=`Today: <b>${tn}</b> new · <b>${tr}</b> reviewed${st>1?` · ${st}-day streak`:''}`;
if(!v||d===null||d<0){el.hidden=!(tn+tr);el.innerHTML=tally;tb.hidden=true;return}el.hidden=false;
if(d===0){el.innerHTML=`Good luck in ${esc(v.name)} today!`;tb.hidden=true;return}const tot=DECKS.filter(x=>x[0]==='e:'||x[0]==='d:'||(x[0].startsWith('m:')&&frcaExam.ok(x[0].split(':')[1]))).reduce((a,x)=>a+x[3],0);
const seen=Object.keys(S).filter(k=>fileOf(k)&&secOk(k)).length,{per}=frcaSit.plan(tot-seen,d);PER=tot>seen?per:0;const left=Math.max(0,PER-tn),nd=dueKeys('all').length;
el.innerHTML=`<b>${d} day${d===1?'':'s'}</b> to ${esc(v.name)}${PER?`: target <b>${PER} new card${PER===1?'':'s'} a day</b> plus your due cards`:''}. ${tally}. <a href="progress.html#exam">Your plan →</a>`;
tb.hidden=!(left||nd);tb.textContent=`Start today's session (${nd} due + ${left} new)`}
function paintStarDeck(){const md=fmode(),n=[...frcaStar.get('cards')].filter(k=>fileOf(k)&&inMode(k,md)&&secOk(k)).length,w=$('#fstarw');w.hidden=!n;w.querySelector('b').textContent=`${n.toLocaleString()} starred card${n===1?'':'s'}`}
function paintDecks(){paintSit();paintStarDeck();const md=fmode(),nd=dueKeys(md).length,fd=$('#fdue');if(fd){fd.hidden=!nd;fd.querySelector('b').textContent=`${nd.toLocaleString()} card${nd===1?'':'s'} due`}document.querySelectorAll('.deck').forEach(b=>{const d=DECKS[b.dataset.i],n=cnt(d,md);
b.querySelector('.dn').textContent=md==='viva'?(n?`${n} viva scenario${n===1?'':'s'}`:'No viva scenarios'):md==='sba'?(n?`${n} exam question${n===1?'':'s'}`:'No exam questions'):`${n} card${n===1?'':'s'}`;const xo=!d[0].startsWith('m:')||frcaExam.ok(d[0].split(':')[1]);b.closest('li').hidden=!xo;b.classList.toggle('none',!n);b.disabled=!n||!xo});
document.querySelectorAll('.fgrp').forEach(g=>{g.hidden=![...g.querySelectorAll('.deck')].some(b=>!b.disabled)});
document.querySelectorAll('.deck').forEach(b=>{const d=DECKS[b.dataset.i],n=cnt(d,md),[l,du,seen]=stats(d[0],md);
const nw=Math.max(0,n-seen);b.querySelector('.ds').textContent=n?`${l}/${n} learned · ${du} due · ${nw} new`:'';
b.querySelector('.bar i').style.width=(n?100*l/n:0)+'%'})}
const cache={};async function load(f){if(!cache[f]){const r=await fetch('assets/cards/'+f);cache[f]=await r.json()}return cache[f]}
function cardsFor(f,data,only){const out=[];
const VH='Talk through your answer out loud, as in the viva, then flip';
if(f==='eq.json')data.forEach(([id,sec,nm,eq,nt,vq,va])=>out.push(vq?{id,kind:'mm vv',tag:sec+' · '+nm,q:vq,hint:VH,a:va}:{id,kind:'eq',tag:sec,q:nm,hint:'Write out the equation',a:`<div class="feq">${eq}</div>${nt?`<p class="fnote">${nt}</p>`:''}`}));
else if(f==='dg.json')data.forEach(([id,c,t,img,vq,va])=>out.push(vq?{id,kind:'mm vv',tag:c+' · '+t,q:vq,hint:VH,a:va+`<img src="diagrams/${img}.png" alt="${esc(t)}">`}:{id,kind:'dg',tag:c,q:esc(t),hint:'Sketch it and label the key features',a:`<img src="diagrams/${img}.png" alt="${esc(t)}">`}));
else{const code=f.slice(2,-5),H={qa:'Answer, then flip',cz:'Fill the gap',vv:'Talk through your answer out loud, as in the viva, then flip',sb:'Choose the single best answer'};data.forEach(([pmc,title,slug,cs])=>{if(only&&pmc!==only)return;
cs.forEach(([cid,k,ctx,q,a,old,anc])=>{const n=k==='rc'?(a.match(/<li>/g)||[]).length:0;
out.push({id:`m:${code}:${pmc}:${cid}`,kind:'mm '+k,tag:title+(ctx?' · '+ctx:''),link:`m/${slug}.html`,anc:anc||'',old,q,hint:k==='rc'?`Recall ${n} point${n===1?'':'s'}`:H[k],a})})})}
return out}
const shuf=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const RE='__EMAIL__',RU='__URL__',rtxt=h=>{const d=document.createElement('div');d.innerHTML=String(h).replace(/<\/(p|li|h3)>/g,'\n');return d.textContent.replace(/\n{3,}/g,'\n\n').trim()};
const repHref=(id,title,slug,text)=>'mailto:'+RE+'?subject='+encodeURIComponent('FRCA question - problem: '+title)+'&body='+encodeURIComponent(`Question ID: ${id}\nMindmap: ${RU}/${slug?'m/'+slug+'.html':''}\n\n${text}\n\nWhat looks wrong (and the correct version, with a source if possible):\n\n`);
const repA=(id,title,slug,text)=>`<a class="qrep" href="${esc(repHref(id,title,slug,text))}" title="Email a problem with this question">__ICON__Report a problem</a>`;
let Q=[],cur=null,done=0,title='',D={};
async function start(prefix,f,label,only){const mode=(document.querySelector('[name=fmode]:checked')||{}).value||'all';
const t=today(),cram=$('#cram').checked;let all;if(f==='*'){const fs=dueFiles('all'),lists=await Promise.all(fs.map(async x=>{try{return cardsFor(x,await load(x))}catch(e){return null}}));
const okF=fs.filter((x,i)=>lists[i]),ok=new Set(lists.flat().filter(Boolean).map(c=>c.id));let gone=0;for(const k of Object.keys(S))if(okF.includes(fileOf(k))&&!ok.has(k)){delete S[k];gone++}if(gone)save();
all=lists.flat().filter(c=>c&&S[c.id]&&S[c.id][1]<=t&&kOk(c.kind,mode)&&secOk(c.id))}else all=cardsFor(f,await load(f),only).filter(c=>c.id.startsWith(prefix)&&kOk(c.kind,mode));
if(!all.length){D={prefix,f,label,only};title=label;$('#decks').hidden=true;$('#study').hidden=false;scrollTo(0,0);finish(mode==='viva'?'No viva scenarios here yet':mode==='sba'?'No exam questions here yet':'No quick questions here',mode==='viva'?'This mindmap has no viva scenario yet. Switch <b>Card type</b> to <b>All</b> to practise its questions.':'Switch <b>Card type</b> to <b>All</b> to practise this deck.');return}
let due=all.filter(c=>S[c.id]&&S[c.id][1]<=t),nw=all.filter(c=>!S[c.id]);
Q=cram?shuf(all.slice()):shuf(due).concat(shuf(nw).slice(0,NEW));done=0;title=label;D={prefix,f,label,only};
$('#decks').hidden=true;$('#study').hidden=false;scrollTo(0,0);
if(!Q.length&&f==='*'){finish('Nothing due today',`You're up to date. Pick a deck below to learn new cards.`);return}
if(!Q.length){finish(`Nothing due in ${esc(label)}`,`You're up to date. Come back tomorrow, or tick <b>Practise all cards</b> to go through the whole deck now.`);return}
show()}
const FILES=new Set(DECKS.map(d=>d[4])),fileOf=k=>{const p=k.split(':'),f=p[0]==='m'?`m-${p[1]}.json`:p[0]==='e'?'eq.json':p[0]==='d'?'dg.json':null;return FILES.has(f)?f:null};
const secOk=k=>{const p=k.split(':');return p[0]!=='m'||frcaExam.ok(p[1])};
const dueKeys=md=>{const t=today();return Object.keys(S).filter(k=>Array.isArray(S[k])&&S[k][1]<=t&&fileOf(k)&&inMode(k,md)&&secOk(k))};
const dueFiles=md=>[...new Set(dueKeys(md).map(fileOf))];
function startDue(){start('','*','All due cards')}
async function startToday(){const md=fmode(),t=today(),fs=ALLF.filter(f=>!f.startsWith('m-')||frcaExam.ok(f.slice(2,-5)));const all=(await Promise.all(fs.map(async f=>{try{return cardsFor(f,await load(f))}catch(e){return[]}}))).flat().filter(c=>kOk(c.kind,md));
const ids=new Set(),u=all.filter(c=>{if(ids.has(c.id))return false;ids.add(c.id);return true}),due=u.filter(c=>S[c.id]&&S[c.id][1]<=t),nw=shuf(u.filter(c=>!S[c.id])).slice(0,Math.max(0,PER-frcaDay.today()[0]));
Q=shuf(due).concat(nw);done=0;title="Today's session";D={prefix:'',f:'?',label:title};$('#decks').hidden=true;$('#study').hidden=false;scrollTo(0,0);if(!Q.length){finish('All done for today','You have met today\'s target. Come back tomorrow.');return}show()}
function nextMap(){if(!D.only||!cache[D.f])return null;const d=cache[D.f],i=d.findIndex(x=>x[0]===D.only);return i>=0&&i+1<d.length?d[i+1]:null}
function goMap(m){const code=D.f.slice(2,-5);history.replaceState(null,'',`?sec=${code}&map=${encodeURIComponent(m[0])}&t=${encodeURIComponent(m[1])}`);start(`m:${code}:${m[0]}:`,D.f,m[1],m[0])}
function finish(h,msg){cur=null;const nm=nextMap();
$('#study').innerHTML=`<div class="fdone"><h2>${h}</h2><p>${msg}</p><div class="fctl">${nm?`<button type="button" class="fbtn pri" id="nmap">Next mindmap →<small>${esc(nm[1])}</small></button>`:''}<button type="button" class="fbtn${nm?'':' pri'}" id="back">Back to decks</button></div></div>`;
$('#back').onclick=back;if(nm)$('#nmap').onclick=()=>goMap(nm)}
function skip(){if(!cur)return;if(!Q.length){finish('Session complete',`${done} card${done===1?'':'s'} rated in ${esc(title)}. Skipped cards stay in the deck for next time.`);return}show()}
function show(){cur=Q.shift();const st=$('#study');
st.innerHTML=`<div class="fbar"><button type="button" class="flink" id="back">← Decks</button><b>${esc(title)}</b><span>${done} done · ${Q.length+1} left</span>${nextMap()?'<button type="button" class="flink" id="nmap">Next mindmap →</button>':''}</div>
<div class="fcard ${cur.kind}" id="fc" tabindex="0"><button type="button" class="fstar" id="fstar" aria-pressed="${frcaStar.get('cards').has(cur.id)}" title="Star this card to come back to it (S)" aria-label="Star this card">__STAR__</button><p class="ftag">${esc(cur.tag)}${cur.link?` · <a href="${cur.link}${cur.anc||''}" target="_blank" rel="noopener">${cur.anc?'see this on the mindmap':'open mindmap'} ↗</a>`:''} · ${repA(cur.id,cur.tag,cur.link?cur.link.slice(2,-5):'',rtxt(cur.q))}${cur.old?`<span class="old" title="Based on a ${cur.old} review: check current guidelines">Older guidance · ${cur.old}</span>`:''}</p><div class="fq" role="heading" aria-level="2">${cur.q}</div>
<p class="fh">${esc(cur.hint)}</p><div class="fa" hidden>${cur.a}</div></div>
<div class="fctl" id="ctl">${isSB()?'':'<button type="button" class="fbtn pri" id="flip">Show answer <kbd>Space</kbd></button>'}</div>
<div class="fskip"><button type="button" class="fbtn sk" id="skip">Next card → <kbd>N</kbd><small>skip without rating</small></button></div>`;
$('#back').onclick=back;$('#fstar').onclick=starCur;if(isSB())$('#fc').querySelectorAll('.opts li').forEach((li,i)=>{li.tabIndex=0;li.setAttribute('role','button');li.onclick=()=>pick(i)});else $('#flip').onclick=flip;$('#skip').onclick=skip;const nm=nextMap();if(nm)$('#nmap').onclick=()=>goMap(nm);$('#fc').focus({preventScroll:true})}
const isSB=()=>cur&&cur.kind.endsWith(' sb');
function starCur(){if(!cur)return;const on=frcaStar.toggle('cards',cur.id),b=$('#fstar');if(b){b.setAttribute('aria-pressed',on);b.title=on?'Starred: click to unstar (S)':'Star this card to come back to it (S)'}}
async function startStarred(){const md=fmode(),ids=frcaStar.get('cards'),fs=[...new Set([...ids].map(fileOf).filter(Boolean))];
const all=(await Promise.all(fs.map(async f=>{try{return cardsFor(f,await load(f))}catch(e){return[]}}))).flat().filter(c=>ids.has(c.id)&&kOk(c.kind,md)&&secOk(c.id));
const seen=new Set(),u=all.filter(c=>!seen.has(c.id)&&seen.add(c.id));
if(!u.length){D={prefix:'',f:'?',label:'Starred cards'};title='Starred cards';$('#decks').hidden=true;$('#study').hidden=false;scrollTo(0,0);finish('No starred cards here',ids.size?'None of your starred cards match this <b>Card type</b> or exam. Switch to <b>All</b> or <b>Mixed</b> to see them.':'Tap the star on any card while you study and it will be kept here for another go.');return}
startList(u,'Starred cards')}
function pick(i){if(!isSB()||!$('.fa').hidden)return;const ans=+$('.sbx').dataset.ans,ok=i===ans;
$('#fc').querySelectorAll('.opts li').forEach((li,j)=>{li.classList.add(j===ans?'right':j===i?'wrong':'dim');li.onclick=null;li.removeAttribute('role');li.tabIndex=-1});
$('.fa').hidden=false;$('.fh').hidden=true;$('.fa').insertAdjacentHTML('afterbegin',`<p class="verdict ${ok?'ok':'no'}">${ok?'Correct':'Not quite: the answer is '+'ABCDE'[ans]}</p>`);
if(ok){const b=(S[cur.id]||[0])[0],nx=IV[Math.min(b+1,IV.length-1)];
$('#ctl').innerHTML=`<button type="button" class="fbtn hard" data-g="1">Lucky guess <kbd>2</kbd><small>1 day</small></button><button type="button" class="fbtn good" data-g="2">Knew it <kbd>3</kbd><small>${nx} day${nx===1?'':'s'}</small></button>`}
else $('#ctl').innerHTML=`<button type="button" class="fbtn again" data-g="0">Continue <kbd>1</kbd><small>comes back soon</small></button>`;
$('#ctl').querySelectorAll('button').forEach(x=>x.onclick=()=>grade(+x.dataset.g))}
function flip(){if(isSB())return;if(!cur||!$('.fa')||!$('.fa').hidden)return;$('.fa').hidden=false;$('.fh').hidden=true;
const b=(S[cur.id]||[0])[0],nx=IV[Math.min(b+1,IV.length-1)];
$('#ctl').innerHTML=`<button type="button" class="fbtn again" data-g="0">Again <kbd>1</kbd></button><button type="button" class="fbtn hard" data-g="1">Hard <kbd>2</kbd><small>1 day</small></button><button type="button" class="fbtn good" data-g="2">Got it <kbd>3</kbd><small>${nx} day${nx===1?'':'s'}</small></button>`;
$('#ctl').querySelectorAll('button').forEach(x=>x.onclick=()=>grade(+x.dataset.g))}
function grade(g){const t=today(),b=(S[cur.id]||[0])[0];frcaDay.tally(cur.id,!!S[cur.id]);
if(g===0){S[cur.id]=[0,t];Q.splice(Math.min(3,Q.length),0,cur)}
else if(g===1)S[cur.id]=[Math.max(b,1),t+1];
else S[cur.id]=[b+1,t+IV[Math.min(b+1,IV.length-1)]];
if(g)done++;save();
if(!Q.length){finish('Session complete',`${done} card${done===1?'':'s'} reviewed in ${esc(title)}. Cards you got right come back after a gap that grows each time: 3, 7, 16, 35, then 90 days.`);return}
show()}
function back(){if(history.state&&history.state.fc){history.back();return}closeDeck()}
function closeDeck(){cur=null;$('#study').hidden=true;$('#decks').hidden=false;paintDecks();history.replaceState(null,'',location.pathname)}
addEventListener('popstate',()=>{if(!$('#study').hidden)closeDeck()});
addEventListener('keydown',ev=>{if($('#study').hidden||!cur||ev.target.matches('input,textarea'))return;
const k=ev.key.toLowerCase();
if(isSB()&&$('.fa').hidden&&'abcde'.includes(k)&&k.length===1){ev.preventDefault();pick('abcde'.indexOf(k))}
else if(isSB()&&$('.fa').hidden&&ev.key==='Enter'&&ev.target.matches('.opts li')){ev.preventDefault();ev.target.click()}
else if(ev.key===' '||ev.key==='Enter'){if($('.fa').hidden&&!isSB()){ev.preventDefault();flip()}}
else if($('.fa')&&!$('.fa').hidden&&'123'.includes(ev.key)&&$(`#ctl [data-g="${+ev.key-1}"]`)){ev.preventDefault();grade(+ev.key-1)}
else if(ev.key==='n'||ev.key==='N'||ev.key==='ArrowRight'){ev.preventDefault();skip()}
else if((ev.key==='s'||ev.key==='S')&&!ev.metaKey&&!ev.ctrlKey){ev.preventDefault();starCur()}
else if(ev.key==='Escape')back()});
const ALLF=[...new Set(DECKS.map(d=>d[4]))],plain=h=>{const d=document.createElement('div');d.innerHTML=String(h||'').replace(/<\/?(p|li|div|h\d|br|ol|ul|tr|td)\b[^>]*>/gi,' ');return d.textContent.replace(/\s+/g,' ').trim()};let IDX=null,idxDone=false,hits=[],sT;
function index(){if(!IDX)IDX=Promise.all(ALLF.map(async f=>{try{return cardsFor(f,await load(f))}catch(e){return[]}})).then(ls=>{const seen=new Set(),out=[];
ls.flat().forEach(c=>{if(seen.has(c.id))return;seen.add(c.id);const oq=String(c.q).match(/<ol class="opts">[\s\S]*?<\/ol>/);c._q=plain(oq?String(c.q).replace(oq[0],''):c.q);c._a=(oq?plain(oq[0].replace(/<\/li>/g,'; </li>'))+' ':'')+plain(c.a);c._t=(c.tag+' '+c._q+' '+c._a).toLowerCase();out.push(c)});idxDone=true;return out});return IDX}
const KN=k=>/\bvv$/.test(k)?'Viva':/\bsb$/.test(k)?'Exam Q':k==='eq'?'Equation':k==='dg'?'Diagram':'Quick',rxe=t=>t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const hl=(t,ts)=>{let h=esc(t);ts.forEach(w=>{const r=new RegExp('('+rxe(esc(w))+')','gi');h=h.replace(r,'<mark>$1</mark>')});return h};
const snip=(t,w,n)=>{const i=t.toLowerCase().indexOf(w);if(i<0||t.length<=n||i<n-40)return t.length>n?t.slice(0,n)+'…':t;const a=Math.max(0,i-50);return(a?'…':'')+t.slice(a,a+n)+(a+n<t.length?'…':'')};
async function doSearch(){const raw=$('#fq').value.trim(),v=raw.toLowerCase(),r=$('#fres');if(v.length<3){r.hidden=true;r.innerHTML='';return}
r.hidden=false;if(!idxDone)r.innerHTML='<p class="fsl">Loading every question (about 2 MB, first search only)…</p>';const all=await index();if($('#fq').value.trim().toLowerCase()!==v)return;
const md=fmode(),ts=v.split(/\s+/);const RK={'Exam Q':0,Quick:1,Equation:1,Diagram:1,Viva:2},sc=c=>{const q=(c.tag+' '+c._q).toLowerCase();return(ts.every(t=>q.includes(t))?0:10)+RK[KN(c.kind)]};
hits=all.filter(c=>kOk(c.kind,md)&&secOk(c.id)&&ts.every(t=>c._t.includes(t))).map(c=>[sc(c),c]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);const n=hits.length,by={};hits.forEach(c=>{const k=KN(c.kind);by[k]=(by[k]||0)+1});
const nb=by['Exam Q']||0,sum=Object.entries(by).map(([k,x])=>`${x} ${k==='Exam Q'?'exam question':k.toLowerCase()==='quick'?'quick question':k.toLowerCase()}${x===1?'':'s'}`).join(', ');
if(!n){r.innerHTML=`<p class="fsl">No ${md==='all'?'':'matching '+({quick:'quick',viva:'viva',sba:'exam'}[md])+' '}questions mention “${esc(raw)}”.${md!=='all'?' Try <b>Card type: All</b>.':''}</p>`;return}
r.innerHTML=`<div class="fsh"><div><b>${n.toLocaleString()} question${n===1?'':'s'}</b> mention “${esc(raw)}” <small>${esc(sum)}</small></div><button type="button" class="fbtn pri" id="fdrill">Drill all ${n.toLocaleString()}</button>${nb?`<a class="fbtn" href="questions.html?q=${encodeURIComponent(raw)}">Practice test (${nb})</a>`:''}</div>`+
'<ul class="flist">'+hits.slice(0,60).map((c,j)=>{const inq=ts.every(t=>c._q.toLowerCase().includes(t));
return`<li><button type="button" data-j="${j}"><span class="fk">${KN(c.kind)}</span><b>${hl(snip(c._q,ts[0],170),ts)}</b>${inq?'':`<span class="fin"><i>${KN(c.kind)==='Exam Q'?'Options/explanation':'Answer'}:</i> ${hl(snip(c._a,ts[0],150),ts)}</span>`}<small>${esc(c.tag)}</small></button></li>`}).join('')+'</ul>'+
(n>60?`<p class="fsl">Showing 60 of ${n.toLocaleString()}. <b>Drill all</b> includes every one.</p>`:'');
$('#fdrill').onclick=()=>{history.pushState({fc:1},'');startList(hits,`“${raw}”`)};
r.querySelectorAll('.flist button').forEach(b=>b.onclick=()=>{const j=+b.dataset.j;history.pushState({fc:1},'');startList([hits[j]].concat(shuf(hits.filter((x,k)=>k!==j))),`“${raw}”`,1)})}
function startList(list,label,keep){Q=keep?list.slice():shuf(list.slice());done=0;title=label;D={prefix:'',f:'?',label};$('#decks').hidden=true;$('#study').hidden=false;scrollTo(0,0);show()}
$('#fq').addEventListener('input',()=>{clearTimeout(sT);sT=setTimeout(doSearch,250)});$('#fq').addEventListener('focus',()=>{index()},{once:true});
addEventListener('frca-sit',()=>paintDecks());addEventListener('frca-exam',()=>{paintDecks();if($('#fq').value.trim().length>2)doSearch()});
$('#todayGo').addEventListener('click',()=>{history.pushState({fc:1},'');startToday()});
$('#dueGo').addEventListener('click',()=>{history.pushState({fc:1},'');startDue()});
$('#starGo').addEventListener('click',()=>{history.pushState({fc:1},'');startStarred()});addEventListener('frca-star',()=>{if($('#study').hidden)paintStarDeck()});
document.querySelectorAll('.deck').forEach(b=>b.addEventListener('click',()=>{const d=DECKS[b.dataset.i];history.pushState({fc:1},'');start(d[0],d[4],d[2])}));
try{const md=localStorage.getItem('frca-cards-mode');if(md){const r=document.querySelector(`[name=fmode][value=${md}]`);if(r)r.checked=true}}catch(e){}
document.querySelectorAll('[name=fmode]').forEach(r=>r.addEventListener('change',()=>{try{localStorage.setItem('frca-cards-mode',r.value)}catch(e){}paintDecks();if($('#fq').value.trim().length>2)doSearch()}));
$('#reset').addEventListener('click',()=>{if(confirm('Clear all flashcard progress saved in this browser?')){S={};save();paintDecks()}});
paintDecks();
const u=new URLSearchParams(location.search),mp=u.get('map'),sc=u.get('sec');
const dk=u.get('deck'),di=dk?DECKS.findIndex(d=>d[0]===dk):-1;if(u.get('q')){$('#fq').value=u.get('q');doSearch()}else if(u.get('today')){paintSit();startToday()}else if(u.get('starred'))startStarred();else if(u.get('due'))startDue();else if(di>=0){const d=DECKS[di];start(d[0],d[4],d[2])}
else if(mp&&sc&&/^[A-Z]{2,3}$/.test(sc))start(`m:${sc}:${mp}:`,`m-${sc}.json`,u.get('t')||'This mindmap',mp)})();
"""


def build_test_data(maps):
    """Per-section single-best-answer files for the practice-test page; returns [(code, name, count)]."""
    dest = os.path.join(OUT, "assets", "sba")
    os.makedirs(dest, exist_ok=True)
    for f in os.listdir(dest):
        os.remove(os.path.join(dest, f))
    names = {c: n for c, n, _d, _s in SECTIONS}
    names["OT"] = "Other"
    out = []
    for code in [c for c, *_ in SECTIONS] + ["OT"]:
        rows = []
        for m in sorted((m for m in maps if m["sec"] == code), key=lambda m: m["title"].lower()):
            f = os.path.join(SBA_DIR, re.sub(r"[^A-Za-z0-9-]", "_", m["pmc"]) + ".json")
            if not os.path.exists(f):
                continue
            old = int(m["year"]) if int(m["year"]) < OLD_BEFORE else 0
            for c in json.load(open(f)):
                cid = "b" + hashlib.md5(c["stem"].encode()).hexdigest()[:8]
                rows.append([m["pmc"], m["title"], m["slug"], cid, c.get("topic", ""), c["stem"], c["lead"],
                             c["options"], int(c["answer"]), c["explanation"], old, map_anchor(m, c.get("topic", ""))])
        if rows:
            json.dump(rows, open(os.path.join(dest, f"sba-{code}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
            out.append((code, names[code], len(rows)))
    return out


TEST_JS = r"""
(()=>{const SECS=__SECS__,K='__KEY__',HK='frca-test-history',IV=[1,3,7,16,35,90],L='ABCDE';
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const today=()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5);
const ld=(k,d)=>{try{return JSON.parse(localStorage.getItem(k)||'')||d}catch(e){return d}},sv=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const shuf=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const RE='__EMAIL__',RU='__URL__',rtxt=h=>{const d=document.createElement('div');d.innerHTML=String(h).replace(/<\/(p|li|h3)>/g,'\n');return d.textContent.replace(/\n{3,}/g,'\n\n').trim()};
const repHref=(id,title,slug,text)=>'mailto:'+RE+'?subject='+encodeURIComponent('FRCA question - problem: '+title)+'&body='+encodeURIComponent(`Question ID: ${id}\nMindmap: ${RU}/${slug?'m/'+slug+'.html':''}\n\n${text}\n\nWhat looks wrong (and the correct version, with a source if possible):\n\n`);
const repA=(id,title,slug,text)=>`<a class="qrep" href="${esc(repHref(id,title,slug,text))}" title="Email a problem with this question">__ICON__Report a problem</a>`;
const qtext=q=>`${q.stem}\n${q.lead}\n${q.opts.map((o,k)=>'ABCDE'[k]+'. '+o).join('\n')}`;
const fmt=s=>{s=Math.max(0,Math.round(s));return`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};
let T=null,tick=null;const cache={};
async function load(code){if(!cache[code])cache[code]=(await (await fetch(`assets/sba/sba-${code}.json`)).json()).map(r=>({sec:code,pmc:r[0],title:r[1],slug:r[2],id:`m:${code}:${r[0]}:${r[3]}`,topic:r[4],stem:r[5],lead:r[6],opts:r[7],ans:r[8],exp:r[9],old:r[10],anc:r[11]||''}));return cache[code]}
const mistakes=()=>{const S=ld(K,{});return Object.keys(S).filter(k=>{const p=k.split(':');return p[0]==='m'&&p[3]&&p[3][0]==='b'&&Array.isArray(S[k])&&S[k][0]===0&&SECS.some(x=>x[0]===p[1])&&frcaExam.ok(p[1])})};
const exSecs=()=>{document.querySelectorAll('[name=tsec]').forEach(x=>{x.checked=frcaExam.ok(x.value)});paintSetup()};addEventListener('frca-exam',exSecs);
async function beginSearch(raw){const ts=raw.toLowerCase().trim().split(/\s+/).filter(Boolean);if(!ts.length)return;const all=(await Promise.all(SECS.filter(s=>frcaExam.ok(s[0])).map(s=>load(s[0])))).flat();
const pool=all.filter(q=>{const t=(q.title+' '+q.topic+' '+q.stem+' '+q.lead+' '+q.opts.join(' ')+' '+q.exp).toLowerCase();return ts.every(w=>t.includes(w))});
if(!pool.length){$('#tavail').textContent=`No exam questions mention “${raw}”`;return}begin(pool,`Search: ${raw}`)}
async function beginMistakes(){const ids=new Set(mistakes()),secs=[...new Set([...ids].map(k=>k.split(':')[1]))];let pool=(await Promise.all(secs.map(load))).flat().filter(q=>ids.has(q.id));
if(!pool.length){paintSetup();return}const want=$('#tnum').value;pool=shuf(pool);if(want!=='all')pool=pool.slice(0,+want);begin(pool,'My mistakes')}
const chosen=()=>[...document.querySelectorAll('[name=tsec]:checked')].map(x=>x.value);
function paintSetup(){const c=chosen(),n=SECS.filter(s=>c.includes(s[0])).reduce((a,s)=>a+s[2],0);
$('#tall').checked=c.length===SECS.length;$('#tall').indeterminate=c.length>0&&c.length<SECS.length;
const mk=mistakes(),mb=$('#tmist');mb.hidden=!mk.length;mb.textContent=`Test my mistakes (${mk.length})`;
$('#tavail').textContent=n?`${n.toLocaleString()} question${n===1?'':'s'} available`:'Pick at least one section';$('#tgo').disabled=!n;
const h=ld(HK,[]);$('#thist').innerHTML=h.length?'<h2>Recent tests <button type="button" class="flink" id="tclr">Clear history</button></h2><ul>'+h.slice(-6).reverse().map(r=>`<li><b>${r.p}%</b> · ${r.c}/${r.n} correct${r.sw?` · <em class="hsw">${r.sw} sure but wrong</em>`:''} · ${esc(r.s)}<span>${new Date(r.d).toLocaleDateString()}</span></li>`).join('')+'</ul>':'';
if($('#tclr'))$('#tclr').onclick=()=>{if(confirm('Clear your recent test results? Flashcard progress is not affected.')){try{localStorage.removeItem(HK)}catch(e){}paintSetup()}}}
async function begin(list,lab){const md=$('[name=tmode]:checked').value,timed=$('#ttimer').checked;
let pool=list;if(!pool){const c=chosen();pool=(await Promise.all(c.map(load))).flat();const want=$('#tnum').value;pool=shuf(pool.slice());if(want!=='all')pool=pool.slice(0,+want);
var label=c.length===SECS.length?'All sections':c.map(x=>SECS.find(s=>s[0]===x)[1]).join(', ')}else{pool=shuf(pool.slice());label=lab||T.label+' (retry)'}
if(!pool.length)return;
const conf=$('#tconf').checked;try{localStorage.setItem('frca-test-conf',conf?'1':'0')}catch(e){}
T={q:pool,a:Array(pool.length).fill(null),cf:Array(pool.length).fill(null),pend:null,conf,i:0,md,label,t0:Date.now(),end:timed?Date.now()+pool.length*120e3:0};
if(!(history.state&&history.state.t))history.pushState({t:1},'');$('#tsetup').hidden=true;$('#trun').hidden=false;scrollTo(0,0);if(timed){clearInterval(tick);tick=setInterval(clock,1000)}show()}
function clock(){if(!T||!T.end)return;const left=(T.end-Date.now())/1e3,el=$('#tclock');if(el){el.textContent=fmt(left);el.classList.toggle('low',left<60)}if(left<=0){clearInterval(tick);finish(true)}}
const CF={s:'Sure',u:'Unsure',g:'Guess'};
function show(){const q=T.q[T.i],sel=T.a[T.i],lock=T.md==='learn'&&sel!==null,cur=sel!==null?sel:T.pend;
$('#trun').innerHTML=`<div class="fbar"><button type="button" class="flink" id="tquit">← End test</button><b>Question ${T.i+1} of ${T.q.length}</b>${T.end?'<span id="tclock" class="tclock"></span>':`<span>${T.a.filter(x=>x!==null).length} answered</span>`}</div>
<div class="tprog"><i style="width:${100*(T.i)/T.q.length}%"></i></div>
<div class="fcard tq"><p class="ftag">${esc(SECS.find(s=>s[0]===q.sec)[1])} · ${esc(q.title)} · ${repA(q.id,q.title,q.slug,qtext(q))}${q.old?`<span class="old" title="Based on a ${q.old} review: check current guidelines">Older guidance · ${q.old}</span>`:''}</p>
<p class="stem">${esc(q.stem)}</p><p class="lead">${esc(q.lead)}</p>
<ol class="opts">${q.opts.map((o,j)=>`<li data-j="${j}" class="${lock?(j===q.ans?'right':j===sel?'wrong':'dim'):cur===j?'sel':''}" ${lock?'':'role="button" tabindex="0"'}>${esc(o)}</li>`).join('')}</ol>
${T.conf&&!lock&&cur!==null&&cur!==undefined?`<div class="tconf" role="group" aria-label="How sure are you?"><span>${T.md==='learn'?'How sure are you? Choose to see the answer:':'How sure are you?'}</span>${Object.entries(CF).map(([k,v],n)=>`<button type="button" data-c="${k}" class="c${k}" aria-pressed="${T.cf[T.i]===k}">${v} <kbd>${n+1}</kbd></button>`).join('')}</div>`:''}
${lock&&T.cf[T.i]?`<p class="tcfl">You said: <b class="c${T.cf[T.i]}">${CF[T.cf[T.i]]}</b>${T.cf[T.i]==='s'&&sel!==q.ans?' – worth a close look at the explanation.':''}</p>`:''}
${lock?`<div class="fa"><p class="verdict ${sel===q.ans?'ok':'no'}">${sel===q.ans?'Correct':'Not quite: the answer is '+L[q.ans]}</p><p>${esc(q.exp)}</p><p class="tsrc"><a href="m/${q.slug}.html${q.anc}" target="_blank" rel="noopener">${q.anc&&q.topic?`See “${esc(q.topic)}” on the mindmap`:'Open the mindmap'} ↗</a></p></div>`:''}</div>
<div class="fctl">${T.md==='exam'?`<button type="button" class="fbtn" id="tprev" ${T.i?'':'disabled'}>← Previous</button>`:''}${T.i<T.q.length-1?`<button type="button" class="fbtn pri" id="tnext" ${T.md==='learn'&&!lock?'disabled':''}>Next →</button>`:''}${T.md==='exam'||T.i===T.q.length-1?`<button type="button" class="fbtn ${T.i===T.q.length-1?'pri':''}" id="tfin">Finish and mark</button>`:''}</div>
${T.md==='exam'?`<div class="tnav" aria-label="Jump to question">${T.q.map((_,j)=>`<button type="button" data-j="${j}" class="${j===T.i?'cur ':''}${T.a[j]!==null?'done':''}">${j+1}</button>`).join('')}</div>`:''}`;
clock();$('#tquit').onclick=()=>{if(confirm('End this test now and mark the questions answered so far?'))finish()};
document.querySelectorAll('.tq .opts li[role=button]').forEach(li=>li.onclick=()=>pick(+li.dataset.j));document.querySelectorAll('.tconf button').forEach(b=>b.onclick=()=>rate(b.dataset.c));
if($('#tnext'))$('#tnext').onclick=()=>go(1);if($('#tprev'))$('#tprev').onclick=()=>go(-1);if($('#tfin'))$('#tfin').onclick=()=>{const u=T.a.filter(x=>x===null).length;if(T.md==='exam'&&u&&!confirm(`${u} question${u===1?' is':'s are'} unanswered. Finish anyway?`))return;finish()};
document.querySelectorAll('.tnav button').forEach(b=>b.onclick=()=>{T.i=+b.dataset.j;T.pend=null;show()})}
function rate(c){if(T.md==='learn'){if(T.pend===null||T.a[T.i]!==null)return;T.a[T.i]=T.pend;T.pend=null}else if(T.a[T.i]===null)return;T.cf[T.i]=c;show();if(T.md==='learn'){const f=$('.tq .fa');if(f)f.scrollIntoView({block:'nearest',behavior:'smooth'})}}
function pick(j){if(T.md==='learn'&&T.a[T.i]!==null)return;if(T.conf&&T.md==='learn'){T.pend=j;show();const c=$('.tconf');if(c)c.scrollIntoView({block:'nearest',behavior:'smooth'});return}T.a[T.i]=j;show();if(T.md==='learn'){const f=$('.tq .fa');if(f)f.scrollIntoView({block:'nearest',behavior:'smooth'})}}
function go(d){const j=T.i+d;if(j<0||j>=T.q.length)return;T.i=j;T.pend=null;show();scrollTo(0,0)}
function finish(timeout){clearInterval(tick);T.fin=1;const S=ld(K,{}),t=today();let c=0;const by={};
T.q.forEach((q,j)=>{const a=T.a[j];by[q.sec]=by[q.sec]||[0,0];if(a===null)return;by[q.sec][1]++;const b=(S[q.id]||[0])[0];frcaDay.tally(q.id,!!S[q.id]);
if(a===q.ans){c++;by[q.sec][0]++;S[q.id]=T.cf[j]==='g'?[Math.max(b,1),t+1]:[b+1,t+IV[Math.min(b+1,IV.length-1)]]}else S[q.id]=[0,t]});sv(K,S);
const CS={s:[0,0],u:[0,0],g:[0,0]};T.q.forEach((q,j)=>{const f=T.cf[j];if(f&&T.a[j]!==null){CS[f][1]++;if(T.a[j]===q.ans)CS[f][0]++}});const sw=CS.s[1]-CS.s[0],lg=CS.g[0];
const swq=T.q.filter((q,j)=>T.cf[j]==='s'&&T.a[j]!==null&&T.a[j]!==q.ans);
const n=T.q.length,done=T.a.filter(x=>x!==null).length,p=n?Math.round(100*c/n):0,secs=(Date.now()-T.t0)/1e3;
const h=ld(HK,[]);h.push(Object.assign({d:Date.now(),n,c,p,s:T.label.slice(0,80)},T.conf?{sw}:{}));sv(HK,h.slice(-30));
const wrong=T.q.filter((q,j)=>T.a[j]!==q.ans);
$('#trun').innerHTML=`<div class="tres"><h1>${p}%</h1><p class="tsum">${timeout?'Time is up. ':''}${c} of ${n} correct${done<n?` (${n-done} unanswered)`:''} · ${fmt(secs)} taken</p>
<table class="tbl"><thead><tr><th>Section</th><th>Correct</th><th>Score</th></tr></thead><tbody>${Object.entries(by).map(([k,v])=>{const tot=T.q.filter(q=>q.sec===k).length;return`<tr><td>${esc(SECS.find(s=>s[0]===k)[1])}</td><td>${v[0]}/${tot}</td><td>${Math.round(100*v[0]/tot)}%</td></tr>`}).join('')}</tbody></table>
${T.conf&&(CS.s[1]+CS.u[1]+CS.g[1])?`<div class="tcal"><h2>How well you judged yourself</h2>${sw?`<p class="tsw"><b>${sw} answer${sw===1?'':'s'} you were sure about ${sw===1?'was':'were'} wrong.</b> These are the dangerous gaps: a confident wrong answer is the hardest kind to fix, so read those explanations carefully.</p>`:CS.s[1]?'<p class="tsw ok">Every answer you were sure about was right.</p>':''}
<table class="tbl"><thead><tr><th>You said</th><th>Answered</th><th>Right</th></tr></thead><tbody>${Object.entries(CF).filter(([k])=>CS[k][1]).map(([k,v])=>`<tr><td><b class="c${k}">${v}</b></td><td>${CS[k][1]}</td><td>${CS[k][0]} (${Math.round(100*CS[k][0]/CS[k][1])}%)</td></tr>`).join('')}</tbody></table>
${lg?`<p class="tnote">${lg} lucky guess${lg===1?'':'es'} came out right: ${lg===1?'it':'they'} will come back tomorrow rather than being treated as known.</p>`:''}</div>`:''}
<div class="fctl">${sw?`<button type="button" class="fbtn pri" id="tretrys">Retry the ${sw} I was sure about</button>`:''}${wrong.length?`<button type="button" class="fbtn ${sw?'':'pri'}" id="tretry">Retry the ${wrong.length} I got wrong</button>`:''}<button type="button" class="fbtn" id="tnew">New test</button></div>
<p class="tnote">Your answers have been added to your <a href="flashcards.html">flashcard</a> progress: questions you missed will come up again there.</p>
<div class="trev"><h2>Review <label><input type="checkbox" id="twonly"> Only show questions I got wrong</label>${sw?'<label><input type="checkbox" id="tswonly"> Only sure but wrong</label>':''}</h2>${T.q.map((q,j)=>{const a=T.a[j],ok=a===q.ans,f=T.cf[j];return`<details class="ri ${ok?'ok':'no'}${f==='s'&&a!==null&&!ok?' sw':''}"><summary><b>${j+1}.</b> ${ok?'✓':a===null?'–':'✗'} ${esc(q.lead)}${f?` <span class="tcb c${f}">${CF[f]}</span>`:''} <small>${esc(q.title)}</small></summary>
<p class="stem">${esc(q.stem)}</p><ol class="opts">${q.opts.map((o,k)=>`<li class="${k===q.ans?'right':k===a?'wrong':'dim'}">${esc(o)}</li>`).join('')}</ol><p>${esc(q.exp)}</p><p class="tsrc"><a href="m/${q.slug}.html${q.anc}" target="_blank" rel="noopener">${q.anc&&q.topic?`See “${esc(q.topic)}” on the mindmap`:'Open the mindmap'} ↗</a> · ${repA(q.id,q.title,q.slug,qtext(q))}</p></details>`}).join('')}</div></div>`;
scrollTo(0,0);$('#tnew').onclick=reset;if($('#tretry'))$('#tretry').onclick=()=>begin(wrong);
const rf=()=>{const w=$('#twonly').checked,s2=$('#tswonly')&&$('#tswonly').checked;document.querySelectorAll('.ri').forEach(d=>d.hidden=(w&&d.classList.contains('ok'))||(s2&&!d.classList.contains('sw')))};
$('#twonly').onchange=rf;if($('#tswonly'))$('#tswonly').onchange=rf;if($('#tretrys'))$('#tretrys').onclick=()=>begin(swq)}
function reset(){if(history.state&&history.state.t){history.back();return}closeTest()}
addEventListener('popstate',()=>{if($('#trun').hidden)return;if(T&&!T.fin&&T.a.some(x=>x!==null)&&!confirm('Leave this test? Your answers so far will not be marked.')){history.pushState({t:1},'');return}closeTest()});
function closeTest(){T=null;clearInterval(tick);$('#trun').hidden=true;$('#tsetup').hidden=false;paintSetup();scrollTo(0,0)}
addEventListener('keydown',ev=>{if(!T||$('#trun').hidden||ev.target.matches('input,select,textarea')||!$('.tq'))return;const k=ev.key.toLowerCase();
if(k.length===1&&'abcde'.includes(k)){ev.preventDefault();pick('abcde'.indexOf(k))}
else if(T.conf&&'123'.includes(k)&&k&&$('.tconf')){ev.preventDefault();rate('sug'['123'.indexOf(k)])}
else if(ev.key==='Enter'&&ev.target.matches('.opts li[role=button]')){ev.preventDefault();ev.target.click()}
else if((ev.key==='ArrowRight'||ev.key==='Enter'||k==='n')&&$('#tnext')&&!$('#tnext').disabled){ev.preventDefault();go(1)}
else if(ev.key==='ArrowLeft'&&T.md==='exam'){ev.preventDefault();go(-1)}});
$('#tall').onchange=e=>{document.querySelectorAll('[name=tsec]').forEach(x=>x.checked=e.target.checked);paintSetup()};
document.querySelectorAll('[name=tsec]').forEach(x=>x.onchange=paintSetup);
{const qs=new URLSearchParams(location.search).get('sec');if(qs&&SECS.some(x=>x[0]===qs))document.querySelectorAll('[name=tsec]').forEach(x=>x.checked=x.value===qs);else if(frcaExam.get()!=='mixed')document.querySelectorAll('[name=tsec]').forEach(x=>{x.checked=frcaExam.ok(x.value)})}
try{if(localStorage.getItem('frca-test-conf')==='0')$('#tconf').checked=false}catch(e){}
$('#tmist').onclick=beginMistakes;$('#tgo').onclick=()=>begin();paintSetup();{const u=new URLSearchParams(location.search);if(u.get('mistakes'))beginMistakes();else if(u.get('q'))beginSearch(u.get('q'))}})();
"""


def build_test_page(secs):
    total = sum(n for _c, _n, n in secs)
    boxes = "".join(f'<label><input type="checkbox" name="tsec" value="{c}" checked><span>{e(nm)} <small>{n}</small></span></label>' for c, nm, n in secs)
    js = (TEST_JS.replace("__SECS__", json.dumps(secs, ensure_ascii=False)).replace("__KEY__", FC_KEY)
          .replace("__EMAIL__", REPORT_EMAIL).replace("__URL__", SITE_URL).replace("__ICON__", MAIL_ICON))
    return head(f"Practice test · {SITE_TITLE}",
                f"Free FRCA single-best-answer practice tests: {total:,} questions across every part of the syllabus, with explanations.",
                "", "questions.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("questions.html", "")}</div>
<main class="page wide"><div id="tsetup"><div class="intro"><h1>Practice test</h1>
<p>{total:,} single-best-answer questions in the style of the FRCA written papers, each built from one of the mindmaps and with an explanation. Choose the sections and how many questions you want.</p></div>
{EXAM_SEG}<div class="tform"><fieldset><legend>Sections</legend><label class="tall"><input type="checkbox" id="tall" checked> <b>All sections</b></label><div class="tsecs">{boxes}</div></fieldset>
<fieldset class="trow"><legend>Test</legend>
<label>Questions <select id="tnum"><option>10</option><option selected>20</option><option>30</option><option>50</option><option>100</option><option value="all">All available</option></select></label>
<label><input type="radio" name="tmode" value="learn" checked> Show the answer after each question</label>
<label><input type="radio" name="tmode" value="exam"> Exam style: mark at the end</label>
<label><input type="checkbox" id="ttimer"> Timed (2 minutes per question)</label><label><input type="checkbox" id="tconf" checked> Rate my confidence (sure, unsure or guess)</label></fieldset>
<div class="tgo"><button type="button" class="fbtn pri" id="tgo">Start test</button><button type="button" class="fbtn" id="tmist" hidden title="Every exam question you got wrong last time, from any section">Test my mistakes</button><span id="tavail"></span></div></div>
<div id="thist" class="thist"></div>
<p class="alt2">Prefer spaced repetition? The same questions are in the <a href="flashcards.html">flashcards</a> under <b>Exam questions (SBA)</b>. Your scores by section are on <a href="progress.html">My revision</a>.</p></div>
<div id="trun" hidden aria-live="polite"></div></main>
<footer class="site">{FOOTER}</footer><script>{js}</script>{THEME_JS}</body></html>"""

PROG_JS = r"""
(()=>{const SECS=__SECS__,OTHER=__OTHER__,SITS=__SITS__.filter(x=>new Date(x.date+'T23:59:59')>=new Date()),K='__KEY__',HK='frca-test-history',RK='__RV__',BK='frca-backup-at',APP='mindmaps-for-the-frca';
const SC='frca-star-cards',SM='frca-star-maps',NK='frca-notes-v1',KEYS=[K,HK,RK,SC,SM,NK,RK+'-hide','frca-cards-mode','frca-theme','frca-dl-sel','frca-exam','frca-sitting'],SYNC=[K,HK,RK,SC,SM,NK,'frca-exam','frca-sitting'],SITE='__SITE__';
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const today=()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5);
const P=(v,d)=>{try{const x=JSON.parse(v);return x==null?d:x}catch(e){return d}},ld=(k,d)=>P(localStorage.getItem(k),d);
const sv=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const isB=k=>k[k.lastIndexOf(':')+1]==='b',pc=(a,b)=>b?Math.round(100*a/b):0,pl=(n,w)=>`${n.toLocaleString()} ${w}${n===1?'':'s'}`;
const bar=(a,b)=>`<span class="pbar"><i style="width:${b?100*a/b:0}%"></i></span>`;
const MI={};SECS.forEach(([c,nm,ms])=>ms.forEach(m=>MI[c+':'+m[0]]=[c,nm,...m]));
function paint(){const S=ld(K,{}),H=ld(HK,[]),R=new Set(ld(RK,[])),t=today(),A={},PM={};let due=0;
for(const k in S){const v=S[k];if(!Array.isArray(v))continue;const p=k.split(':'),g=p[0]==='m'?`m:${p[1]}:`:p[0]==='e'||p[0]==='d'?p[0]+':':null;if(!g||(p[0]==='m'&&!frcaExam.ok(p[1])))continue;
const a=A[g]||(A[g]={s:0,l:0,d:0,bs:0,bo:0});a.s++;if(v[0]>0)a.l++;if(v[1]<=t){a.d++;due++}
if(p[0]==='m'){if(isB(k)){a.bs++;if(v[0]>0)a.bo++}const o=PM[p[1]+':'+p[2]]||(PM[p[1]+':'+p[2]]={s:0,x:0});o.s++;if(v[0]===0)o.x++}}
let tn=0,tl=0,ts=0,mn=0,mr=0;const rows=SECS.filter(x=>frcaExam.ok(x[0])).map(([c,nm,ms])=>{const a=A[`m:${c}:`]||{s:0,l:0,d:0,bs:0,bo:0},n=ms.reduce((x,m)=>x+m[3],0),rv=ms.filter(m=>R.has(m[1])).length;
tn+=n;tl+=a.l;ts+=a.s;mn+=ms.length;mr+=rv;
return`<tr><th scope="row">${esc(nm)}</th><td>${bar(rv,ms.length)}<small>${rv}/${ms.length}</small></td><td>${bar(a.l,n)}<small>${a.l.toLocaleString()}/${n.toLocaleString()}${a.d?` · <b>${a.d} due</b>`:''}</small></td>`+
`<td>${a.bs?`<b>${pc(a.bo,a.bs)}%</b> <small>of ${a.bs}</small>`:'<small>–</small>'}</td><td class="pact"><a href="flashcards.html?deck=${encodeURIComponent(`m:${c}:`)}">Flashcards</a><a href="questions.html?sec=${c}">Test</a></td></tr>`}).join('');
const orows=OTHER.map(([g,nm,n])=>{const a=A[g]||{l:0,d:0,s:0};tn+=n;tl+=a.l;ts+=a.s;
return`<tr><th scope="row">${esc(nm)}</th><td><small>–</small></td><td>${bar(a.l,n)}<small>${a.l}/${n}${a.d?` · <b>${a.d} due</b>`:''}</small></td><td><small>–</small></td><td class="pact"><a href="flashcards.html?deck=${encodeURIComponent(g)}">Flashcards</a></td></tr>`}).join('');
const last=H.slice(-5),avg=last.length?Math.round(last.reduce((x,r)=>x+r.p,0)/last.length):null;
$('#ptiles').innerHTML=[[due.toLocaleString(),'cards due today',due?'<a href="flashcards.html?due=1">Review now →</a>':'All caught up'],
[`${pc(tl,tn)}%`,'of flashcards learned',`${tl.toLocaleString()} of ${tn.toLocaleString()}`],
[`${mr}<small>/${mn}</small>`,'mindmaps marked revised','<a href="maps.html">Browse mindmaps →</a>'],
[avg===null?'–':avg+'%',avg===null?'practice tests':'average, last '+pl(last.length,'test'),avg===null?'<a href="questions.html">Take a test →</a>':pl(H.length,'test')+' taken']]
.map(([v,l,s])=>`<li><b>${v}</b><span>${l}</span><small>${s}</small></li>`).join('');
$('#ptab tbody').innerHTML=rows+`<tr class="psep"><td colspan="5"></td></tr>`+orows;
const weak=Object.entries(PM).filter(([k,o])=>o.x&&MI[k]).sort((a,b)=>b[1].x/b[1].s-a[1].x/a[1].s||b[1].x-a[1].x).slice(0,8);
$('#pweak').innerHTML=weak.length?'<ul class="pweak">'+weak.map(([k,o])=>{const[c,sn,pmc,slug,title]=MI[k];
return`<li><div><a href="m/${slug}.html">${esc(title)}</a><small>${esc(sn)} · missed ${o.x} of ${o.s} last time</small></div><a class="fbtn" href="flashcards.html?sec=${c}&map=${encodeURIComponent(pmc)}&t=${encodeURIComponent(title)}">Drill</a></li>`}).join('')+'</ul>'
:'<p class="pnone">No weak spots yet. Cards you get wrong in the flashcards or practice tests will show up here so you can go back to them.</p>';
{let nb=0;for(const k in S){const p=k.split(':'),v=S[k];if(p[0]==='m'&&frcaExam.ok(p[1])&&p[3]&&p[3][0]==='b'&&Array.isArray(v)&&v[0]===0)nb++}const ml=$('#pmist');ml.hidden=!nb;ml.textContent=`Test my exam-question mistakes (${nb})`}
$('#ptests').innerHTML=H.length?'<ul>'+H.slice(-8).reverse().map(r=>`<li><b>${r.p}%</b> · ${r.c}/${r.n} correct${r.sw?` · <em class="hsw">${r.sw} sure but wrong</em>`:''} · ${esc(r.s)}<span>${new Date(r.d).toLocaleDateString()}</span></li>`).join('')+'</ul>'
:'<p class="pnone">No practice tests yet. <a href="questions.html">Take one →</a></p>';
paintSit(tn-ts,due);paintMine();$('#pempty').hidden=!!(Object.keys(S).length||H.length||R.size);paintBk()}
const BYS={};SECS.forEach(([c,nm,ms])=>ms.forEach(m=>BYS[m[1]]=[c,nm,m[2]]));
function paintMine(){const SMp=[...frcaStar.get('maps')].filter(x=>BYS[x]),nc=[...frcaStar.get('cards')].filter(k=>{const p=k.split(':');return p[0]!=='m'||frcaExam.ok(p[1])}).length,N=frcaNotes.all(),nk=Object.keys(N).filter(x=>BYS[x]&&N[x].t).sort((a,b)=>N[b].at-N[a].at);
$('#pstar').innerHTML=(SMp.length?'<ul class="pweak">'+SMp.map(x=>`<li><div><a href="m/${x}.html">${esc(BYS[x][2])}</a><small>${esc(BYS[x][1])}</small></div></li>`).join('')+'</ul>':'<p class="pnone">No starred mindmaps yet. Tap <b>Star</b> on any mindmap to keep it here.</p>')+
`<div class="bact">${nc?`<a class="fbtn pri" href="flashcards.html?starred=1">Drill ${pl(nc,'starred card')}</a>`:''}${SMp.length?`<a class="fbtn" href="maps.html?starred=1">Starred mindmaps</a>`:''}</div>`+(nc?'':'<p class="pnone">Star a flashcard while you study (the star, or <kbd>S</kbd>) to drill it again later.</p>');
$('#pnotes').innerHTML=nk.length?'<ul class="pweak pnl">'+nk.slice(0,5).map(x=>`<li><div><a href="m/${x}.html#notes">${esc(BYS[x][2])}</a><small>${esc(N[x].t.length>140?N[x].t.slice(0,140)+'…':N[x].t)}</small></div></li>`).join('')+`</ul><div class="bact"><a class="fbtn pri" href="notes.html">All my notes (${nk.length})</a><button type="button" class="fbtn" id="ndl">Download my notes</button></div>`
:'<p class="pnone">No notes yet. Every mindmap has a <b>My notes</b> box under the key points.</p>';
const dl=$('#ndl');if(dl)dl.onclick=()=>{const txt=nk.map(x=>`${BYS[x][2]}\n${SITE}/m/${x}.html\n\n${N[x].t.trim()}\n`).join('\n----------\n\n');
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{type:'text/plain'}));a.download=`frca-my-notes-${new Date().toISOString().slice(0,10)}.txt`;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000)}}
function paintSit(unseen,due){const v=frcaSit.get(),d=frcaSit.days(),box=$('#psitv'),sel=$('#psel');
sel.value=v?(SITS.some(x=>x.id===v.id)?v.id:'custom'):'';$('#pdate').hidden=sel.value!=='custom';if(v&&sel.value==='custom')$('#pdate').value=v.date;$('#pclr').hidden=!v;
if(!v){box.innerHTML='<p class="pnone">Choose your sitting to see a countdown and a daily target.</p>';return}
if(d<0){box.innerHTML=`<p class="pnone">${esc(v.name)} was on ${frcaSit.fmt(v)}. Choose your next sitting.</p>`;return}
if(d===0){box.innerHTML=`<p class="psd"><b>Today</b> ${esc(v.name)}. Good luck!</p>`;return}
const{pd,per}=frcaSit.plan(unseen,d),by=new Date(),[tn,tr]=frcaDay.today(),st=frcaDay.streak(),wl=frcaDay.load(per,pd),hrs=m=>m<60?`${m} min`:`${(m/60).toFixed(1).replace('.0','')} h`;by.setDate(by.getDate()+pd);const md=frcaExam.get(),scope=md==='mixed'?'':` in your ${md==='primary'?'Primary':'Final'} sections`;
box.innerHTML=`<p class="psd"><b>${d}</b> day${d===1?'':'s'} to <b>${esc(v.name)}</b> · ${frcaSit.fmt(v)}</p>`+
(unseen>0?`<p>To see all <b>${unseen.toLocaleString()}</b> flashcards you have not met yet${scope} ${d>21?`by ${by.toLocaleDateString(undefined,{day:'numeric',month:'short'})}, leaving the last week for review`:'before then'}, learn about <b>${per.toLocaleString()} new card${per===1?'':'s'} a day</b>, plus whatever is due (<b>${due.toLocaleString()}</b> today).</p>`+
`<p class="pwl">At its busiest that is about ${per} new cards and ${wl.rev} quick reviews a day, roughly ${hrs(wl.min)}. Most reviews take a few seconds.</p>`+
(wl.min>180?`<p class="pwarn">Tip: ${md==='mixed'?'choosing <b>Primary</b> or <b>Final</b> above focuses the plan on your exam and makes the daily load lighter.':'you do not need to see every card: focusing on your weaker sections and practice tests works well too.'}</p>`:'')+
`<p class="ptoday">Today: <b>${Math.min(tn,per)}/${per}</b> new · <b>${tr}</b> reviewed${tn>=per?' ✓':''}${st>1?` · <b>${st}</b>-day streak`:''}</p>`
:`<p>You have met every card${scope}. Keep on top of your due cards (<b>${due.toLocaleString()}</b> today) and use practice tests.</p>`)+
`<div class="bact"><a class="fbtn pri" href="flashcards.html?today=1">Start today's session</a><a class="fbtn" href="flashcards.html?due=1">Due cards only</a><a class="fbtn" href="questions.html">Practice test</a></div>`}
const saveSit=()=>{const v=$('#psel').value;if(!v){frcaSit.set(null);return}if(v==='custom'){$('#pdate').hidden=false;const dv=$('#pdate').value;if(dv)frcaSit.set({id:'custom',name:'your exam',date:dv});return}
const x=SITS.find(y=>y.id===v);if(x){frcaSit.set({id:x.id,name:x.name,date:x.date});if(/^Primary/.test(x.name)&&frcaExam.get()==='final')frcaExam.set('primary');else if(/^Final/.test(x.name)&&frcaExam.get()==='primary')frcaExam.set('final');else if(frcaExam.get()==='mixed')frcaExam.set(/^Primary/.test(x.name)?'primary':'final')}};
$('#psel').onchange=saveSit;$('#pdate').onchange=saveSit;$('#pclr').onclick=()=>frcaSit.set(null);addEventListener('frca-sit',paint);
function paintBk(){const b=+localStorage.getItem(BK)||0,d=b?Math.floor((Date.now()-b)/864e5):0;
$('#blast').textContent=b?`Last backup saved from this browser ${d===0?'today':d===1?'yesterday':d+' days ago'}.`:'You have not saved a backup from this browser yet.'}
const msg=(h,ok)=>{const m=$('#bmsg');m.innerHTML=h;m.className='bmsg '+(ok?'ok':'bad');m.hidden=false};
$('#bexp').onclick=()=>{const data={};KEYS.forEach(k=>{const v=localStorage.getItem(k);if(v!=null)data[k]=v});
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({app:APP,v:1,at:new Date().toISOString(),data})],{type:'application/json'}));
a.download=`frca-revision-backup-${new Date().toISOString().slice(0,10)}.json`;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000);
try{localStorage.setItem(BK,String(Date.now()))}catch(e){}paintBk();msg('Backup downloaded. Keep the file somewhere safe (or send it to your other device) and use <b>Restore from a backup</b> there.',1)};
$('#bfile').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;let j=null;try{j=JSON.parse(await f.text())}catch(x){}
if(!j||j.app!==APP||!j.data||typeof j.data!=='object'){msg('That file is not a Mindmaps for the FRCA backup.');return}merge(j,'the backup')};
function merge(j,src){const D=j.data;let nc=0,nt=0,nr=0,ns=0,nn=0;
if(D[K]){const S=ld(K,{}),B=P(D[K],{});for(const k in B){const b=B[k],a=S[k];if(!Array.isArray(b)||b.length<2)continue;if(!Array.isArray(a)||b[1]>a[1]||(b[1]===a[1]&&b[0]>a[0])){S[k]=b;nc++}}sv(K,S)}
if(D[HK]){const H=ld(HK,[]),have=new Set(H.map(r=>r.d));P(D[HK],[]).forEach(r=>{if(r&&r.d&&!have.has(r.d)){H.push(r);nt++}});H.sort((a,b)=>a.d-b.d);sv(HK,H.slice(-30))}
if(D[RK]){const R=new Set(ld(RK,[])),n0=R.size;P(D[RK],[]).forEach(x=>R.add(x));nr=R.size-n0;sv(RK,[...R])}
[SC,SM].forEach(k=>{if(!D[k])return;const R=new Set(ld(k,[])),n0=R.size;P(D[k],[]).forEach(x=>{if(typeof x==='string')R.add(x)});ns+=R.size-n0;sv(k,[...R])});
if(D[NK]){const N=ld(NK,{}),B=P(D[NK],{});for(const k in B){const b=B[k];if(!b||typeof b.t!=='string'||!/^[a-z0-9-]+$/.test(k))continue;if(!N[k]||(+b.at||0)>(+N[k].at||0)){N[k]={t:b.t.slice(0,20000),at:+b.at||Date.now()};nn++}}sv(NK,N)}
KEYS.slice(6).forEach(k=>{if(D[k]!=null&&localStorage.getItem(k)==null)try{localStorage.setItem(k,D[k])}catch(e){}});
dispatchEvent(new Event('frca-sit'));paint();msg(`Added from ${src} of ${new Date(j.at).toLocaleDateString()}: ${pl(nc,'flashcard')} updated, ${pl(nt,'test result')}, ${pl(nr,'revised mindmap')}, ${pl(ns,'star')} and ${pl(nn,'note')}. Progress already in this browser was kept.`,1)}
const b64=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const unb64=t=>{const s=atob(t.replace(/-/g,'+').replace(/_/g,'/'));const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
const pipe=async(u,T)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(T)).arrayBuffer());
const canZ=typeof CompressionStream==='function'&&typeof DecompressionStream==='function';
async function syncLink(){const data={};SYNC.forEach(k=>{const v=localStorage.getItem(k);if(v!=null)data[k]=v});
if(data[K]){const S=P(data[K],{}),t=today(),g={};for(const k in S){const v=S[k],i=k.lastIndexOf(':');if(!Array.isArray(v)||i<0)continue;const p=k.slice(0,i);g[p]=(g[p]?g[p]+';':'')+k.slice(i+1)+','+v[0]+','+(v[1]-t)}delete data[K];data.cp={t,g}}
const z=await pipe(new TextEncoder().encode(JSON.stringify({app:APP,v:1,at:new Date().toISOString(),data})),new CompressionStream('deflate-raw'));return SITE+'/progress.html#sync='+b64(z)}
let qrP=null;const qrLib=()=>qrP||(qrP=new Promise((ok,no)=>{const s=document.createElement('script');s.src='assets/qrcode.js';s.onload=()=>ok(window.qrcode);s.onerror=()=>{qrP=null;no(new Error('load'))};document.head.append(s)}));
const tmsg=(h,ok)=>{const m=$('#tmsg');m.innerHTML=h;m.className='bmsg '+(ok?'ok':'bad');m.hidden=!h};
$('#tsend').hidden=!canZ;$('#tnone').hidden=canZ;
$('#bqr').onclick=async()=>{const v=$('#bqrv');tmsg('');v.innerHTML='';let url,q;try{url=await syncLink();const QR=await qrLib();q=QR(0,'L');q.addData(url,'Byte');q.make()}catch(e){
tmsg(url?`You have too much progress to fit in one QR code (${Math.round(url.length/1000)} KB). Use <b>Share link</b> or <b>Copy link</b> to send it to your other device instead (for example by message or email to yourself), or use a backup file.`:'Sorry, the QR code could not be made here. Use <b>Share link</b> or a backup file instead.');return}
const n=q.getModuleCount(),M=4;let d='';for(let r=0;r<n;r++)for(let c=0;c<n;c++)if(q.isDark(r,c))d+=`M${c+M} ${r+M}h1v1h-1z`;
v.innerHTML=`<svg class="qr" viewBox="0 0 ${n+2*M} ${n+2*M}" role="img" aria-label="QR code with your progress" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="#fff"/><path d="${d}" fill="#000"/></svg><p class="pnone">Point your other device's camera at this code and open the link. ${n>89?'It is a dense code: make it large on screen and hold the camera steady. ':''}It merges with anything already on that device. <button type="button" class="flink" id="qrx">Hide</button></p>`;
$('#qrx').onclick=()=>{v.innerHTML=''}};
$('#bshare').onclick=async()=>{tmsg('');try{const url=await syncLink();if(navigator.share){await navigator.share({title:'My FRCA revision progress',url})}else{await navigator.clipboard.writeText(url);tmsg('Link copied. Send it to yourself (for example by email or message) and open it on your other device.',1)}}catch(e){if(e&&e.name!=='AbortError')tmsg('Sorry, that did not work here. Try <b>Copy link</b> or a backup file.')}};
$('#bcopy').onclick=async()=>{tmsg('');try{await navigator.clipboard.writeText(await syncLink());tmsg('Link copied. Send it to yourself (for example by email or message) and open it on your other device.',1)}catch(e){tmsg('Sorry, the link could not be copied here. Try <b>Share link</b> or a backup file.')}};
(async()=>{const h=location.hash;if(!h.startsWith('#sync='))return;history.replaceState(null,'',location.pathname+location.search+'#backup');
setTimeout(()=>{const b=$('#backup');if(b)b.scrollIntoView()},50);
let j=null;try{if(!canZ)throw 0;j=JSON.parse(new TextDecoder().decode(await pipe(unb64(h.slice(6)),new DecompressionStream('deflate-raw'))))}catch(e){}
if(j&&j.data&&j.data.cp&&j.data.cp.g){const{t,g}=j.data.cp,S={};for(const p in g)String(g[p]).split(';').forEach(x=>{const[c,l,d]=x.split(',');if(c&&!isNaN(+l)&&!isNaN(+d))S[p+':'+c]=[+l,t+ +d]});j.data[K]=JSON.stringify(S);delete j.data.cp}
if(!j||j.app!==APP||!j.data||typeof j.data!=='object'){tmsg(canZ?'That link did not contain readable progress. It may have been cut short: try sending it again, or use a backup file.':'This browser cannot open progress links. Use a backup file instead.');return}
if(confirm(`Add the revision progress from your other device (sent ${new Date(j.at).toLocaleString()})? It is merged with what is already here, so nothing is lost.`))merge(j,'your other device');else tmsg('Nothing was added.')})();
addEventListener('storage',paint);addEventListener('frca-exam',paint);addEventListener('frca-star',paint);paint()})();
"""


def sittings():
    """Upcoming RCoA sittings from exams.json for the countdown: [{id, name, date (first day), label}]."""
    import datetime as dt
    today = dt.date.today()
    out = []
    for x in sorted(json.load(open(os.path.join(ROOT, "exams.json")))["exams"], key=lambda x: x["start"]):
        if dt.date.fromisoformat(x["end"]) >= today:
            out.append({"id": x["id"], "name": x["name"], "date": x["start"], "label": f'{dt.date.fromisoformat(x["start"]):%-d %b %Y}'})
    return out


GUIDE = [
    ("start", "Getting started", """
<p>The site has three parts that work together: <b>mindmaps</b> to learn a topic, <b>flashcards and practice tests</b> to check you remember it, and <b>My revision</b> to see how you are doing and what to do next.</p>
<ol><li><b>Tell it your exam.</b> Use the <b>Revising for: Primary · Final · Mixed</b> switch (on most pages). Primary shows the basic-science sections, Final the clinical ones, Mixed everything. It applies across the whole site and is remembered.</li>
<li><b>Set your sitting.</b> On <a href="progress.html#exam">My revision</a>, choose your exam date to get a countdown and a daily card target.</li>
<li><b>Each day,</b> press <b>Start today’s session</b> (flashcards page or My revision), read the mindmaps for anything you get wrong, and take a <a href="questions.html">practice test</a> now and then.</li></ol>"""),
    ("mindmaps", "Mindmaps", """
<p><a href="maps.html">All mindmaps</a> lists every one-page summary by RCoA syllabus section.</p>
<ul><li><b>Search</b> looks inside every map, not just the titles. Press <kbd>/</kbd> to jump to the search box and <kbd>Esc</kbd> to clear it.</li>
<li><b>Filter</b> by year published, by exam (Primary, Final or Mixed), or tick <b>Hide revised</b>.</li>
<li>Switch between <b>List</b> and <b>Mindmap</b> at the top to explore everything as one giant, zoomable mindmap.</li>
<li>Open a map for the full page. Each has an <b>A4 PDF</b>, a link to the <b>original source</b>, <b>Test me on this topic</b>, related mindmaps and diagrams, and <b>Mark as revised</b> to track what you have covered.</li>
<li><b>Star</b> any map (the ☆ on the list, or the <b>Star</b> button on the map) to keep it handy; tick <b>Starred only</b> to see just those.</li>
<li><b>My notes</b>: every map has a notes box under the key points for your own mnemonics, local practice or things you keep forgetting. Notes are saved as you type, searched along with the maps, printed with the map, and maps with notes show a <b>Notes</b> link in the list.</li>
<li><a href="notes.html">My notes</a> collects every note in one place: search them, sort by date, title or section, edit or delete them, and print or download the lot.</li>
<li>To build your own pack, tick <b>Select</b> on the maps you want and download them as one PDF, or download a whole section as a ZIP.</li></ul>"""),
    ("flashcards", "Flashcards", """
<p><a href="flashcards.html">Flashcards</a> are built from every mindmap, plus the key equations and must-know diagrams. They use spaced repetition: cards you know come back less and less often (after 3, 7, 16, 35, then 90 days); cards you miss come straight back.</p>
<ul><li><b>Card type</b>: quick questions, viva scenarios (talk your answer out loud, then flip), exam questions (single best answer), or all of them.</li>
<li>Pick a deck, try to recall the answer, flip, then rate yourself: <b>Again</b>, <b>Hard</b> or <b>Got it</b>. Each session gives your due cards plus up to 20 new ones; tick <b>Practise all cards</b> to ignore the schedule.</li>
<li><b>Start today’s session</b> serves everything due plus your daily target of new cards. <b>Review all due</b> does just the due cards, across every deck.</li>
<li><b>Search every question</b> (for example “sugammadex”) finds every quick question, viva and exam question on a subject. Drill the matches, or turn the exam questions into a practice test.</li>
<li>Each card links to its mindmap, opening it at the right branch.</li>
<li><b>Star</b> a card (the ☆ in its corner, or <kbd>S</kbd>) to come back to it. <b>Drill starred</b> on the flashcards page, or on My revision, goes through just those.</li>
<li>Keys: <kbd>Space</kbd> flip · <kbd>A</kbd>–<kbd>E</kbd> choose an option · <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> rate · <kbd>N</kbd> or <kbd>→</kbd> next · <kbd>S</kbd> star · <kbd>Esc</kbd> back.</li></ul>"""),
    ("test", "Practice tests", """
<p><a href="questions.html">Practice test</a> builds a paper of single-best-answer questions in the style of the FRCA written exams.</p>
<ul><li>Choose the sections and how many questions (10 to all). <b>Show the answer after each question</b> is best for learning; <b>Exam style</b> marks everything at the end, with a question grid to jump around. Add a <b>2-minute-per-question timer</b> if you like.</li>
<li><b>Rate my confidence</b> asks Sure, Unsure or Guess for each answer. The results show how well you judged yourself, and pick out answers you were sure about but got wrong: the gaps most worth fixing. Untick it to turn it off.</li>
<li><b>Test my mistakes</b> builds a test from every exam question you got wrong last time. After a test you can retry the ones you got wrong.</li>
<li>Answers feed into your flashcard progress, so missed questions come back. Keys: <kbd>A</kbd>–<kbd>E</kbd> answer · <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> confidence · <kbd>→</kbd> next.</li></ul>"""),
    ("progress", "My revision", """
<p><a href="progress.html">My revision</a> brings everything together.</p>
<ul><li><b>Your exam</b>: a countdown to your sitting, how many new cards a day will get you through every card a week before it, a rough idea of the daily time, and today’s tally and streak.</li>
<li>Your cards due, flashcards learned, mindmaps revised and recent test scores, then a table <b>by section</b> with one-click flashcards or a test for each.</li>
<li><b>Weak spots</b>: the mindmaps whose cards you have missed most, with a <b>Drill</b> button for each.</li>
<li><b>Starred</b> and <b>My notes</b>: your starred mindmaps and cards, and every note you have written, with a link back to each map and a button to download all your notes as a text file.</li></ul>"""),
    ("more", "Diagrams, equations, dates and links", """
<ul><li><a href="diagrams.html">Must-know diagrams</a>: tap to enlarge and swipe or use the arrow keys to move through them; tick the ones you want and download them as a ZIP or PDF, or practise them as flashcards.</li>
<li><a href="downloads/frca-equations.pdf" download>Key equations (PDF)</a>: every equation you need on one printable document (also in the flashcards).</li>
<li><a href="exams.html">Exam dates</a> and <a href="conferences.html">conferences</a>: add any of them to your calendar with one click.</li>
<li><a href="links.html">Useful links</a>: hand-picked anaesthesia websites and resources.</li></ul>"""),
    ("data", "Your progress, privacy and devices", """
<ul><li>There are no accounts. Your progress is saved <b>in this browser only</b> and nothing is sent anywhere.</li>
<li>That means clearing your browser data, or changing phone or computer, loses it. <b>Download a backup</b> on <a href="progress.html#backup">My revision</a> now and then, and use <b>Restore from a backup</b> on your other device: restoring merges, so nothing is overwritten. Backups include your stars and notes.</li>
<li><b>Moving to another device?</b> On <a href="progress.html#transfer">My revision</a>, press <b>Show QR code</b> and scan it with your other phone or tablet’s camera, or use <b>Share link</b> to send it to yourself. Your progress travels inside the link and is never uploaded. If you have a lot of progress the QR code gets too big, so use the link or a backup file instead.</li>
<li>Add the site to your home screen (in your browser’s share or menu, <b>Add to Home Screen</b> or <b>Install</b>) to use it like an app. Pages you have opened also work offline.</li></ul>"""),
    ("problems", "Spotted a mistake?", """
<p>The mindmaps and questions have not all been checked by hand, so use them as a revision aid alongside the original sources. Every mindmap and every question has a <b>Report a problem</b> link that opens a pre-filled email: please use it, and it will be put right.</p>"""),
]


def build_guide_page():
    toc = "".join(f'<a href="#{k}">{e(t)}</a>' for k, t, _ in GUIDE)
    body = "".join(f'<section class="gsec" id="{k}"><h2>{e(t)}</h2>{h}</section>' for k, t, h in GUIDE)
    return head(f"How to use the site · {SITE_TITLE}", "How to use Mindmaps for the FRCA: mindmaps, spaced-repetition flashcards, "
                "practice tests, exam countdown and progress tracking.", "", "guide.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("guide.html", "")}</div>
<main class="page guide"><div class="intro"><h1>How to use the site</h1>
<p>A quick tour of everything the site can do, and a suggested way to use it for your revision.</p></div>
<nav class="gtoc" aria-label="On this page">{toc}</nav>{body}</main>
<footer class="site">{FOOTER}</footer>{THEME_JS}</body></html>"""


NOTES_JS = r"""
(()=>{const MAPS=__MAPS__,$=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const q=$('#nq'),so=$('#nsort'),list=$('#nlist'),cnt=$('#ncount');
const info=k=>MAPS[k]||[k.replace(/-/g,' '),'No longer on the site',99];
const when=t=>{const d=new Date(t);return d.toDateString()===new Date().toDateString()?'today, '+d.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}):d.toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'})};
const grow=t=>{t.style.height='auto';t.style.height=Math.max(t.scrollHeight+2,64)+'px'};
function keys(){const N=frcaNotes.all();return Object.keys(N).filter(k=>N[k]&&N[k].t&&N[k].t.trim())}
function paint(){const N=frcaNotes.all(),ks=keys(),t=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),m=so.value;
$('#nhas').hidden=!ks.length;$('#nempty').hidden=!!ks.length;
let v=ks.filter(k=>{const h=(info(k)[0]+' '+info(k)[1]+' '+N[k].t).toLowerCase();return t.every(w=>h.includes(w))});
v.sort(m==='az'?(a,b)=>info(a)[0].localeCompare(info(b)[0]):m==='sec'?(a,b)=>info(a)[2]-info(b)[2]||info(a)[0].localeCompare(info(b)[0]):(a,b)=>N[b].at-N[a].at);
cnt.textContent=t.length?`${v.length} of ${ks.length} note${ks.length===1?'':'s'}`:`${ks.length} note${ks.length===1?'':'s'}`;
let last='';list.innerHTML=v.length?v.map(k=>{const[ti,sn]=info(k),h=m==='sec'&&sn!==last?`<h2 class="nsec">${esc(last=sn)}</h2>`:'',live=!!MAPS[k];
return h+`<article class="ncard" data-k="${esc(k)}"><div class="nhd"><div>${live?`<a href="m/${esc(k)}.html#notes"><b>${esc(ti)}</b></a>`:`<b>${esc(ti)}</b>`}<small>${esc(sn)} · edited ${when(N[k].at)}</small></div>
<div class="nact">${live?`<a class="flink" href="m/${esc(k)}.html">Open mindmap</a>`:''}<button type="button" class="flink ndel">Delete</button></div></div>
<textarea aria-label="Notes on ${esc(ti)}" rows="2">${esc(N[k].t)}</textarea><div class="np">${esc(N[k].t)}</div><p class="nst" aria-live="polite"></p></article>`}).join('')
:(ks.length?'<p class="pnone">No notes match your search.</p>':'');
list.querySelectorAll('textarea').forEach(grow)}
let tm={};list.addEventListener('input',e=>{const ta=e.target.closest('textarea');if(!ta)return;const c=ta.closest('.ncard'),k=c.dataset.k;grow(ta);c.querySelector('.nst').textContent='Saving…';clearTimeout(tm[k]);
tm[k]=setTimeout(()=>{frcaNotes.set(k,ta.value);c.querySelector('.np').textContent=ta.value;c.querySelector('.nst').textContent=ta.value.trim()?'Saved':'Note cleared: it will go when you leave this page'},400)});
list.addEventListener('click',e=>{const b=e.target.closest('.ndel');if(!b)return;const c=b.closest('.ncard');if(confirm(`Delete your notes on “${info(c.dataset.k)[0]}”? This cannot be undone.`)){frcaNotes.set(c.dataset.k,'');paint()}});
q.addEventListener('input',paint);so.addEventListener('change',()=>{try{localStorage.setItem('frca-notes-sort',so.value)}catch(e){}paint()});
try{const v=localStorage.getItem('frca-notes-sort');if(v&&[...so.options].some(o=>o.value===v))so.value=v}catch(e){}
$('#ndl').onclick=()=>{const N=frcaNotes.all(),ks=keys().sort((a,b)=>info(a)[2]-info(b)[2]||info(a)[0].localeCompare(info(b)[0]));
const txt='My FRCA notes ('+new Date().toLocaleDateString()+')\n\n'+ks.map(k=>`${info(k)[0]}\n${info(k)[1]}${MAPS[k]?' · __SITE__/m/'+k+'.html':''}\n\n${N[k].t.trim()}\n`).join('\n----------\n\n');
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{type:'text/plain'}));a.download=`frca-my-notes-${new Date().toISOString().slice(0,10)}.txt`;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000)};
$('#nprint').onclick=()=>print();
addEventListener('storage',e=>{if(e.key==='frca-notes-v1'&&!list.contains(document.activeElement))paint()});addEventListener('pageshow',paint);paint()})();
"""


def build_notes_page(maps):
    order = {c: i for i, (c, *_r) in enumerate(SECTIONS)}
    names = {c: n for c, n, _d, _s in SECTIONS}
    data = {m["slug"]: [m["title"], names.get(m["sec"], "Other"), order.get(m["sec"], 98)] for m in maps}
    js = NOTES_JS.replace("__MAPS__", json.dumps(data, ensure_ascii=False, separators=(",", ":"))).replace("__SITE__", SITE_URL)
    return head(f"My notes · {SITE_TITLE}", "Your own notes on the FRCA mindmaps, all in one place: search, edit, print or download them.",
                "", "notes.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("notes.html", "")}</div>
<main class="page notes"><div class="intro"><h1>My notes</h1>
<p>Everything you have written in the <b>My notes</b> box on the mindmaps, in one place. Edit a note here and it is saved as you type. Notes are kept in this browser only: they are included in your <a href="progress.html#backup">backups</a> and when you <a href="progress.html#transfer">move your progress to another device</a>.</p></div>
<div id="nempty" class="pempty" hidden><b>No notes yet.</b> Open any <a href="maps.html">mindmap</a> and use the <b>My notes</b> box under the key points: for mnemonics, local practice, or anything you keep forgetting. Your notes will be collected here.</div>
<div id="nhas" hidden><div class="ntools"><label class="search"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg><input id="nq" type="search" placeholder="Search your notes" aria-label="Search your notes" autocomplete="off"></label>
<label class="nsort">Sort <select id="nsort"><option value="recent">Most recent</option><option value="az">A–Z</option><option value="sec">By section</option></select></label><span id="ncount" class="ncount"></span>
<span class="nbtns"><button type="button" class="fbtn" id="ndl">{DL_ICON} Download</button><button type="button" class="fbtn" id="nprint">Print</button></span></div>
<div id="nlist"></div></div></main>
<footer class="site">{FOOTER}</footer><script>{js}</script>{THEME_JS}</body></html>"""


def build_progress_page(maps, decks):
    names = {c: n for c, n, _d, _s in SECTIONS}
    names["OT"] = "Other"
    secs = []
    for code in [c for c, *_ in SECTIONS] + ["OT"]:
        ms = []
        for m in sorted((m for m in maps if m["sec"] == code), key=lambda m: m["title"].lower()):
            cs = map_cards(m)
            ms.append([m["pmc"], m["slug"], m["title"], len(cs)])
        if ms:
            secs.append([code, names[code], ms])
    other = [[d[0], d[1], d[3]] for d in decks if d[0] in ("e:", "d:")]
    js = (PROG_JS.replace("__SECS__", json.dumps(secs, ensure_ascii=False, separators=(",", ":")))
          .replace("__OTHER__", json.dumps(other, ensure_ascii=False)).replace("__KEY__", FC_KEY).replace("__RV__", RV_KEY)
          .replace("__SITS__", json.dumps(sittings(), ensure_ascii=False)).replace("__SITE__", SITE_URL))
    sit_opts = "".join(f'<option value="{e(x["id"])}">{e(x["name"])} · {e(x["label"])}</option>' for x in sittings())
    return head(f"My revision · {SITE_TITLE}", "Your FRCA revision progress across every syllabus section: flashcards learned, cards due, "
                "practice-test scores and weak spots, with backup and restore.", "", "progress.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("progress.html", "")}</div>
<main class="page wide"><div class="intro"><h1>My revision</h1>
<p>Your progress across the flashcards, practice tests and mindmaps you have marked as revised. It is all stored in this browser only, so <a href="#backup">save a backup</a> now and then, and <a href="#transfer">move it to another device</a> with a QR code or link.</p></div>
{EXAM_SEG}<section class="psit" id="exam"><div class="psitf"><label for="psel">Your exam</label><select id="psel"><option value="">Choose your sitting…</option>{sit_opts}<option value="custom">Another date…</option></select><input type="date" id="pdate" aria-label="Exam date" hidden><button type="button" class="flink" id="pclr" hidden>Clear</button></div><div id="psitv"></div></section><div id="pempty" class="pempty" hidden><b>Nothing here yet.</b> Your progress appears as you use the <a href="flashcards.html">flashcards</a>, take a <a href="questions.html">practice test</a> or tick <b>Mark as revised</b> on a mindmap. Used the site on another device? <a href="#backup">Restore a backup</a>.</div>
<ul class="ptiles" id="ptiles"></ul>
<h2>By section</h2>
<div class="ptwrap"><table class="ptab" id="ptab"><thead><tr><th scope="col">Section</th><th scope="col">Mindmaps revised</th><th scope="col">Flashcards learned</th><th scope="col">Exam questions right <small>(last attempt)</small></th><th scope="col"><span class="vh">Study</span></th></tr></thead><tbody></tbody></table></div>
<div class="pcols"><section><h2>Weak spots</h2><div id="pweak"></div><a class="fbtn pri pmist" id="pmist" href="questions.html?mistakes=1" hidden></a></section>
<section class="thist"><h2>Recent tests</h2><div id="ptests"></div></section></div>
<div class="pcols"><section id="starred"><h2>Starred</h2><div id="pstar"></div></section><section id="notes"><h2>My notes</h2><div id="pnotes"></div></section></div>
<section class="pbk" id="backup"><h2>Back up and restore</h2>
<p>Your progress lives only in this browser. Clearing browser data, or switching phone or computer, loses it. Download a backup file and restore it on any device: restoring merges with what is already there, so nothing is overwritten with older progress.</p>
<div class="bact"><button type="button" class="fbtn pri" id="bexp">{DL_ICON} Download a backup</button>
<label class="fbtn" for="bfile">Restore from a backup</label><input type="file" id="bfile" accept=".json,application/json" class="vh"></div>
<p class="blast" id="blast"></p><p id="bmsg" class="bmsg" role="status" hidden></p>
<h3 id="transfer">Move your progress to another device</h3>
<div id="tsend"><p>Show a QR code and scan it with your other phone or tablet’s camera, or send yourself the link. Your progress travels inside the link itself, so it is never uploaded or stored anywhere. Opening it merges with what is on that device.</p>
<div class="bact"><button type="button" class="fbtn pri" id="bqr">Show QR code</button><button type="button" class="fbtn" id="bshare">Share link</button><button type="button" class="fbtn" id="bcopy">Copy link</button></div>
<div id="bqrv" class="bqrv"></div></div><p id="tnone" class="pnone" hidden>This browser cannot make progress links. Use a backup file instead.</p><p id="tmsg" class="bmsg" role="status" hidden></p></section></main>
<footer class="site">{FOOTER}</footer><script>{js}</script>{THEME_JS}</body></html>"""


def build_flashcards_page(decks):
    groups, body = {}, []
    for i, (key, g, label, n, f, *_rest) in enumerate(decks):
        groups.setdefault(g, []).append(
            f'<li><button type="button" class="deck{" all" if label.startswith("All ") else ""}" data-i="{i}"><b>{e(label)}</b>'
            f'<span class="dn">{n} cards</span><span class="ds"></span><span class="bar"><i></i></span></button></li>')
    intro = {"Key equations": "Recall each formula from its name.",
             "Must-know diagrams": "Sketch each diagram from its title, then compare.",
             "Mindmaps by section": "Quick questions, single-best-answer exam questions and viva scenarios for every mindmap. You can also start flashcards from any mindmap page."}
    for g, items in groups.items():
        body.append(f'<section class="fgrp" data-g="{e(g)}"><h2>{e(g)}</h2><p>{e(intro[g])}</p><ul class="dgrid2">{"".join(items)}</ul></section>')
    js = (FC_JS.replace("__KEY__", FC_KEY).replace("__DECKS__", json.dumps(decks, ensure_ascii=False))
          .replace("__EMAIL__", REPORT_EMAIL).replace("__URL__", SITE_URL).replace("__ICON__", MAIL_ICON).replace("__STAR__", STAR_ICON))
    total = sum(d[3] for d in decks if d[2].startswith("All ")) + sum(d[3] for d in decks if d[1] == "Mindmaps by section")
    return head(f"Flashcards · {SITE_TITLE}",
                "Free FRCA flashcards with spaced repetition: key equations, must-know diagrams and every mindmap branch.",
                "", "flashcards.html") + f"""
<body><div class="topbar"><div class="in">
<a class="brand" href="index.html"><img src="assets/logo.svg" alt=""><span>{SITE_TITLE}</span></a>
<div class="nav"><a class="all" href="maps.html" aria-label="All mindmaps">← <span>All mindmaps</span></a>
{THEME_BTN}<a class="btn kofi small" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}<span>Ko-fi</span></a></div>
</div>{site_nav("flashcards.html", "")}</div>
<main class="page wide"><div id="decks"><div class="intro"><h1>Flashcards</h1>
<p>{total:,} cards built from the key equations, the must-know diagrams and every mindmap. Pick a deck, try to recall the answer, then flip the card and say how you did. Cards you know come back less and less often (spaced repetition); ones you miss come straight back. Each session gives you the cards that are due plus up to 20 new ones.</p>
<p><small>Progress is saved in this browser only: nothing is sent anywhere. See it all, and back it up to move it to another device, on <a href="progress.html">My revision</a>. Keys: <kbd>Space</kbd> to flip, <kbd>A</kbd>–<kbd>E</kbd> to choose an exam-question option, <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> to rate, <kbd>N</kbd> or <kbd>→</kbd> for the next card, <kbd>S</kbd> to star a card, <kbd>Esc</kbd> to go back.</small></p>
<div class="fopts"><fieldset class="fmode"><legend>Card type</legend><label><input type="radio" name="fmode" value="all" checked> All</label><label><input type="radio" name="fmode" value="quick"> Quick questions</label><label><input type="radio" name="fmode" value="viva"> Viva scenarios</label><label><input type="radio" name="fmode" value="sba"> Exam questions (SBA)</label></fieldset><label><input type="checkbox" id="cram"> Practise all cards (ignore the schedule)</label><button type="button" class="flink" id="reset">Reset progress</button></div></div>
{EXAM_SEG}<div class="fsearch"><label class="search"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg><input id="fq" type="search" aria-label="Search every question" placeholder="Search every question, e.g. sugammadex" autocomplete="off"></label><div id="fres" hidden aria-live="polite"></div></div>
<div class="fsitw"><p class="fsit" id="fsit" hidden></p><button type="button" class="fbtn pri" id="todayGo" hidden></button></div><div class="fdue" id="fdue" hidden><div><b></b> across all your decks, from every section you have studied.</div><button type="button" class="fbtn pri" id="dueGo">Review all due</button></div><div class="fdue fstarw" id="fstarw" hidden><div><b></b> you marked to come back to.</div><button type="button" class="fbtn" id="starGo">Drill starred</button></div>
{"".join(body)}</div>
<div id="study" hidden aria-live="polite"></div>
<p class="alt2">Want a mock paper? Try a <a href="questions.html">practice test</a>. See your progress on <a href="progress.html">My revision</a>. Exams coming up? See the <a href="exams.html">FRCA exam dates</a>.</p></main>
<footer class="site">{FOOTER}</footer><script>{js}</script>{THEME_JS}</body></html>"""


EXTRA_CSS = r"""
.cf{position:relative}.cf a.cc{padding-bottom:2.3rem}
.ics{display:inline-flex;align-items:center;gap:.3rem;font-size:.78rem;font-weight:600;color:var(--teal);text-decoration:none;border:1px solid currentColor;border-radius:999px;padding:.15rem .6rem;background:var(--card);white-space:nowrap}
.ics:hover{background:var(--teal);color:#fff}
.cf .ics{position:absolute;right:.75rem;bottom:.6rem}
.allics{margin:.2rem 0 1.4rem}
.qlinks{display:flex;flex-wrap:wrap;gap:.45rem;margin:.9rem 0 .2rem}
.qlinks a{display:inline-flex;align-items:center;gap:.4rem;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.38rem .85rem;font-size:.88rem;font-weight:600;text-decoration:none;white-space:nowrap;transition:background-color .15s,color .15s,border-color .15s}
.qlinks a:hover{background:var(--pri-bg);color:var(--pri-fg);border-color:transparent}
.testme{display:flex;align-items:center;gap:.9rem;margin:1.6rem 0 .4rem;padding:1rem 1.2rem;border-radius:14px;background:var(--pri-bg);color:var(--pri-fg);text-decoration:none;box-shadow:0 8px 24px rgba(20,33,61,.18);transition:transform .15s,box-shadow .15s}
.testme:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(20,33,61,.25)}
.testme svg{width:28px;height:28px;flex:0 0 auto}.testme b{display:block;font-size:1.08rem}.testme small{display:block;opacity:.8;font-size:.86rem;margin-top:.1rem}
.testme .go{margin-left:auto;font-size:1.4rem}
@media print{.testme{display:none}}
.intro .ics{color:var(--teal)}.intro .ics:hover{color:#fff}
.fbtn.pri small{color:inherit;opacity:.75}.fbtn.pri kbd{background:transparent;color:inherit;border-color:currentColor;opacity:.7}
.exgrid{list-style:none;padding:0;margin:0 0 2rem;display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:.9rem}
.ex{background:var(--card);border:1px solid var(--line);border-top:5px solid var(--teal);border-radius:12px;padding:1rem 1.1rem 1.1rem;display:flex;flex-direction:column;align-items:flex-start}
.ex.final{border-top-color:var(--accent)}
.ex .pt{font-size:.72rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--teal)}.ex.final .pt{color:var(--accent)}
.ex h2{font-size:1.12rem;margin:.2rem 0 .1rem;line-height:1.3}.ex h2 a{text-decoration:none}.ex h2 a:hover{text-decoration:underline}
.ex .wh{margin:0;font-weight:600}
.ex .st{margin:.6rem 0 .2rem;font-size:.86rem;font-weight:650;padding:.3rem .65rem;border-radius:8px;background:var(--soft)}
.ex .st:empty{display:none}.ex .st.open{background:var(--donebg);color:var(--doneink)}
.ex .st.urgent{background:#fdecea;color:#8a2c22}.ex .st.soon{background:var(--tipbg)}
:root[data-theme="dark"] .ex .st.urgent{background:#3a1f1f;color:#f4b0a8}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .ex .st.urgent{background:#3a1f1f;color:#f4b0a8}}
.ex dl{display:grid;grid-template-columns:auto 1fr;gap:.15rem .8rem;margin:.5rem 0;font-size:.88rem}.ex dt{color:var(--muted)}.ex dd{margin:0}
.ex .xn{font-size:.85rem;color:var(--muted);margin:.2rem 0}.ex .unv{font-size:.8rem;color:var(--accent);margin:.2rem 0;font-weight:600}
.ex .ics{margin-top:auto}.ex dl+.ics,.ex p+.ics{margin-top:.7rem}
.xchg{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--gold);border-radius:12px;padding:.9rem 1.2rem;max-width:760px}
.xchg h2{font-family:var(--serif);font-size:1.25rem;margin:0 0 .3rem}.xchg p{margin:.45rem 0;font-size:.93rem}
.alt2{margin-top:2rem;color:var(--muted)}
.fopts{display:flex;gap:1.2rem;align-items:center;flex-wrap:wrap;font-size:.92rem;margin-top:.6rem}
.flink{background:none;border:0;padding:0;font:inherit;color:var(--muted);text-decoration:underline;cursor:pointer}
.fgrp{margin:0 0 2rem}.fgrp h2{font-family:var(--serif);font-size:1.45rem;margin:0 0 .2rem;padding-bottom:.35rem;border-bottom:2px solid var(--ink)}
.fgrp>p{color:var(--muted);margin:.4rem 0 .8rem;font-size:.92rem}
.dgrid2{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:.6rem}
.deck{width:100%;height:100%;text-align:left;font:inherit;color:inherit;cursor:pointer;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:10px;padding:.7rem .9rem;display:flex;flex-direction:column;gap:.15rem;transition:box-shadow .15s,transform .15s}
.deck.all{border-left-color:var(--accent)}
.deck:hover{box-shadow:0 8px 20px rgba(20,33,61,.1);transform:translateY(-2px)}.deck:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.deck.none{opacity:.45;cursor:default}.deck.none:hover{transform:none;box-shadow:none}
.deck b{font-weight:650;line-height:1.3}.deck .dn,.deck .ds{font-size:.8rem;color:var(--muted)}
.deck .bar{display:block;height:5px;border-radius:9px;background:var(--track);margin-top:.35rem;overflow:hidden}.deck .bar i{display:block;height:100%;width:0;background:var(--teal)}
#study{max-width:760px;margin:0 auto}
.fbar{display:flex;gap:1rem;align-items:baseline;flex-wrap:wrap;margin:0 0 1rem}.fbar span{margin-left:auto;color:var(--muted);font-size:.88rem}
.fcard{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1.6rem 1.6rem 1.8rem;min-height:300px;box-shadow:0 10px 30px rgba(20,33,61,.08);outline:none}
.ftag{margin:0;font-size:.8rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;font-weight:600}.ftag a{text-transform:none;letter-spacing:0;color:var(--teal)}
.fq{font-family:var(--serif);font-size:clamp(1.4rem,4vw,1.9rem);line-height:1.25;margin:.5rem 0 .4rem;font-weight:700}
.mm.vv .fq{font-family:var(--sans);font-size:1.05rem;font-weight:400;line-height:1.55}
.mm.vv .stem{margin:.2rem 0 .8rem;padding:.8rem 1rem;background:var(--soft);border-left:4px solid var(--teal);border-radius:8px}
.mm.vv .vq{margin:0;padding-left:1.4rem;font-weight:650}.mm.vv .vq li{margin:.35rem 0}
.mm.vv .fa h3{font-size:1rem;margin:1rem 0 .3rem;color:var(--accent)}.mm.vv .fa h3:first-child{margin-top:0}
.mm.vv .fa .fu{margin:1.1rem 0 0;padding:.6rem .9rem;background:var(--tipbg);border-radius:8px;font-size:.95rem}
.ftag .old{display:inline-block;margin-left:.5rem;padding:.05rem .5rem;border-radius:999px;background:#fdecea;color:#8a2c22;text-transform:none;letter-spacing:0;font-size:.75rem}
:root[data-theme="dark"] .ftag .old{background:#3a1f1f;color:#f4b0a8}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .ftag .old{background:#3a1f1f;color:#f4b0a8}}
.fmode{border:0;padding:0;margin:0;display:flex;gap:.8rem;align-items:center;flex-wrap:wrap}.fmode legend{float:left;font-weight:650;margin-right:.2rem;padding:0}
.fh{color:var(--muted);font-style:italic;margin:0}
.fa{border-top:1px dashed var(--ring);margin-top:1rem;padding-top:1rem;font-size:1.02rem}
.fa ul,.fa ol{margin:0;padding-left:1.3rem}.fa li{margin:.3rem 0}
.fa img{display:block;max-width:100%;max-height:62vh;margin:0 auto;background:#fff;border-radius:8px}
.feq{font-family:"Times New Roman",Times,serif;font-size:1.45rem;text-align:center;padding:.6rem 0}
.feq sub,.feq sup{font-size:70%}.feq .sep{display:block;height:.5rem}.feq .rt{font-size:190%;vertical-align:middle;line-height:1}
.feq .fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 2px}
.feq .fr>span:first-child{border-bottom:1.5px solid currentColor;padding:0 3px 1px}.feq .fr>span:last-child{padding:1px 3px 0}
.feq .ov{border-top:1.5px solid currentColor;padding:0 2px}
.mm.sb .fq{font-family:var(--sans);font-size:1.05rem;font-weight:400;line-height:1.55}
.mm.sb .stem{margin:.2rem 0 .8rem;padding:.8rem 1rem;background:var(--soft);border-left:4px solid var(--teal);border-radius:8px}
.mm.sb .lead{font-weight:700;margin:.4rem 0 .7rem}
.opts{list-style:none;counter-reset:o;margin:0;padding:0;display:grid;gap:.5rem}
.opts li{counter-increment:o;display:flex;gap:.7rem;align-items:flex-start;padding:.65rem .85rem;border:1.5px solid var(--line);border-radius:10px;background:var(--card)}
.opts li::before{content:counter(o,upper-alpha);font-weight:750;min-width:1.1rem;color:var(--muted)}
.opts li[role=button]{cursor:pointer}.opts li[role=button]:hover,.opts li[role=button]:focus-visible{border-color:var(--teal);outline:none;background:var(--soft)}
.opts li.right{border-color:#16a34a;background:rgba(22,163,74,.12)}.opts li.right::before{content:'✓';color:#16a34a}
.opts li.wrong{border-color:#dc2626;background:rgba(220,38,38,.1)}.opts li.wrong::before{content:'✗';color:#dc2626}
.opts li.dim{opacity:.6}
.mm.sb .fa{margin-top:1rem}.verdict{font-weight:750;margin:0 0 .4rem}.verdict.ok{color:#16a34a}.verdict.no{color:#dc2626}
.tform{display:grid;gap:1.1rem;margin:1rem 0 1.5rem}.tform fieldset{border:1px solid var(--line);border-radius:14px;padding:1rem 1.1rem;margin:0;background:var(--card)}
.tform legend{font-weight:700;padding:0 .3rem}.tall{display:block;margin:.2rem 0 .6rem}
.tsecs{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:.35rem .9rem}.tsecs label{display:flex;gap:.45rem;align-items:baseline}.tsecs small{color:var(--muted)}
.trow{display:flex;flex-wrap:wrap;gap:.7rem 1.4rem;align-items:center}.trow select{font:inherit;padding:.25rem .4rem;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);margin-left:.3rem}
.tgo{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}.tgo span{color:var(--muted)}.fbtn:disabled{opacity:.45;cursor:default}
.thist h2{display:flex;align-items:baseline;gap:1rem;flex-wrap:wrap}.thist h2 .flink{font-size:.85rem;font-weight:500}
.thist ul{list-style:none;padding:0;margin:0}.thist li{display:flex;gap:.6rem;padding:.35rem 0;border-bottom:1px solid var(--line);flex-wrap:wrap}.thist li span{margin-left:auto;color:var(--muted);font-size:.9rem}
.tprog{height:5px;background:var(--line);border-radius:3px;margin:.2rem 0 1rem;overflow:hidden}.tprog i{display:block;height:100%;background:var(--teal)}
.tclock{font-variant-numeric:tabular-nums;font-weight:700}.tclock.low{color:#dc2626}
.tq .stem,.trev .stem{margin:.2rem 0 .8rem;padding:.8rem 1rem;background:var(--soft);border-left:4px solid var(--teal);border-radius:8px;line-height:1.55}
.tq .lead{font-weight:700;margin:.4rem 0 .7rem}.opts li.sel{border-color:var(--teal);background:var(--soft);box-shadow:inset 0 0 0 1px var(--teal)}
.tsrc{font-size:.92rem}.qrep{display:inline-flex;align-items:center;gap:.25rem;white-space:nowrap;text-transform:none;letter-spacing:0;font-weight:500}.qrep svg{width:13px;height:13px}.tnav{display:flex;flex-wrap:wrap;gap:.3rem;justify-content:center;margin:1.2rem auto 0;max-width:640px}
.tnav button{font:inherit;font-size:.8rem;min-width:2.1rem;padding:.25rem .3rem;border-radius:7px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.tnav button.done{background:var(--soft);border-color:var(--teal)}.tnav button.cur{outline:2px solid var(--teal)}
.tres h1{font-size:3rem;margin:.5rem 0 0}.tsum{color:var(--muted);margin:.2rem 0 1rem}.tnote{color:var(--muted);font-size:.92rem}
.tres .tbl{border-collapse:collapse;margin:0 0 1rem;min-width:min(100%,420px)}.tres .tbl th,.tres .tbl td{text-align:left;padding:.35rem .8rem .35rem 0;border-bottom:1px solid var(--line)}
.trev h2{display:flex;flex-wrap:wrap;gap:.5rem 1.2rem;align-items:baseline}.trev h2 label{font-size:.9rem;font-weight:500}
.ri{border:1px solid var(--line);border-radius:12px;padding:.6rem .9rem;margin:.5rem 0;background:var(--card)}.ri summary{cursor:pointer}.ri summary small{color:var(--muted);margin-left:.3rem}
.ri.no{border-left:4px solid #dc2626}.ri.ok{border-left:4px solid #16a34a}.ri .opts{margin:.6rem 0}
.mm.cz .fq,.mm.qa .fq{font-family:var(--sans);font-size:clamp(1.15rem,3.2vw,1.45rem);font-weight:600;line-height:1.4}
.gap{display:inline-block;min-width:3.5em;border-bottom:2px solid var(--accent);color:var(--accent);text-align:center;font-weight:700}
.fa mark{background:var(--tipbg);color:var(--ink);font-weight:700;padding:0 .15em;border-radius:3px;box-shadow:inset 0 -2px 0 var(--gold)}
.fnote{color:var(--muted);font-size:.93rem;margin:.6rem 0 0}
.fctl{display:flex;gap:.6rem;justify-content:center;margin:1.1rem 0 0;flex-wrap:wrap}
.fbtn{font:inherit;font-weight:650;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.7rem 1.3rem;cursor:pointer;display:inline-flex;flex-direction:column;align-items:center;min-width:7.5rem;line-height:1.2}
.fbtn small{font-weight:500;color:var(--muted);font-size:.74rem}.fbtn kbd{display:none}
.fbtn.pri{background:var(--pri-bg);color:var(--pri-fg);border-color:transparent;flex-direction:row;gap:.5rem}
.fbtn.again{border-color:#d9776c}.fbtn.good{border-color:var(--teal);background:var(--donebg);color:var(--doneink)}
.fbtn:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(20,33,61,.12)}
@media (hover:hover) and (pointer:fine){.fbtn kbd{display:inline;font-size:.7rem;opacity:.65;font-family:inherit}}
kbd{font-family:var(--sans);font-size:.82em;border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 .3rem;background:var(--card)}
.fdone{text-align:center;padding:3rem 1rem}
.fskip{display:flex;justify-content:center;margin:.6rem 0 0}.fbtn.sk{background:none;border-style:dashed;font-weight:600;font-size:.92rem;padding:.45rem 1.1rem}
.fbar #nmap{flex-basis:100%;text-align:right}@media (min-width:600px){.fbar #nmap{flex-basis:auto}}.fdone h2{font-family:var(--serif)}
@media (max-width:600px){.fcard{padding:1.1rem 1.1rem 1.3rem}.fbtn{min-width:0;flex:1;padding:.7rem .6rem}}
.vh{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.ptiles{list-style:none;padding:0;margin:0 0 2rem;display:grid;grid-template-columns:repeat(4,1fr);gap:.7rem}
.ptiles li{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1rem 1.1rem;display:flex;flex-direction:column;gap:.15rem}
.ptiles b{font-family:var(--serif);font-size:2rem;line-height:1.1}.ptiles b small{font-size:1rem;color:var(--muted)}
.ptiles span{font-weight:600}.ptiles li>small{color:var(--muted);font-size:.85rem}.ptiles a{color:var(--accent);font-weight:600}
.ptwrap{overflow-x:auto;margin:0 0 2rem;background:var(--card);border:1px solid var(--line);border-radius:14px}
.ptab{width:100%;border-collapse:collapse;font-size:.92rem}.ptab th,.ptab td{padding:.55rem .8rem;text-align:left;border-bottom:1px solid var(--line);vertical-align:middle}
.ptab thead th{font-size:.8rem;color:var(--muted);font-weight:600}.ptab tbody th{font-weight:600}.ptab tr:last-child>*{border-bottom:0}
.ptab td small{color:var(--muted);white-space:nowrap}.ptab td small b{color:var(--accent)}.ptab .psep td{padding:0;border-bottom:2px solid var(--line)}
.pbar{display:block;width:100%;min-width:90px;height:6px;border-radius:9px;background:var(--track);overflow:hidden;margin:0 0 .25rem}.pbar i{display:block;height:100%;background:var(--teal)}
.pact{white-space:nowrap;text-align:right!important}.pact a{display:inline-block;margin-left:.35rem;border:1px solid var(--line);border-radius:999px;padding:.25rem .7rem;font-size:.82rem;font-weight:600;color:var(--ink);text-decoration:none;transition:background-color .15s,color .15s,border-color .15s}
.pact a:hover{background:var(--pri-bg);color:var(--pri-fg);border-color:transparent}
.pcols{display:grid;grid-template-columns:1fr 1fr;gap:2rem;margin:0 0 2rem}
.fstar{position:absolute;top:.8rem;right:.8rem;display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border:0;border-radius:50%;background:none;color:var(--ring);cursor:pointer;padding:0}.fstar svg{width:22px;height:22px}.fstar:hover{color:var(--gold)}
.fcard{position:relative}.fcard .ftag{padding-right:2.4rem}.fstarw{border-left-color:var(--gold)}
.pnl small{white-space:pre-line}.pcols .bact{margin-top:.8rem}.pcols .bact .fbtn{text-decoration:none;min-width:0;padding:.5rem 1rem}
.pbk h3{font-family:var(--serif);font-size:1.15rem;margin:1.6rem 0 .3rem;padding-top:1.2rem;border-top:1px solid var(--line)}
.bqrv svg.qr{display:block;width:min(100%,340px);height:auto;margin:1rem 0 .4rem;border-radius:8px;box-shadow:0 4px 18px rgba(20,33,61,.12)}
.notes{max-width:900px}.ntools{display:flex;flex-wrap:wrap;align-items:center;gap:.7rem;margin:0 0 1.2rem}.ntools .search{flex:1 1 16rem;max-width:none}
.nsort{display:flex;align-items:center;gap:.4rem;font-size:.9rem;color:var(--muted)}.nsort select{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.35rem .5rem}
.ncount{color:var(--muted);font-size:.88rem}.nbtns{display:flex;gap:.5rem;margin-left:auto}.nbtns .fbtn{flex-direction:row;gap:.35rem;min-width:0;padding:.45rem .9rem}
.nsec{font-family:var(--serif);font-size:1.2rem;margin:1.4rem 0 .5rem;padding-bottom:.3rem;border-bottom:2px solid var(--ink)}
.ncard{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;padding:.8rem 1rem;margin:0 0 .8rem}
.nhd{display:flex;gap:.8rem;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;margin-bottom:.5rem}.nhd a{text-decoration:none;color:var(--ink)}.nhd a:hover b{text-decoration:underline}.nhd small{display:block;color:var(--muted);font-size:.8rem;margin-top:.1rem}
.nact{display:flex;gap:.9rem;font-size:.85rem}.ndel:hover{color:#b3261e}
.ncard textarea{width:100%;box-sizing:border-box;font:inherit;font-size:.95rem;line-height:1.5;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:.55rem .7rem;resize:vertical}
.ncard textarea:focus{outline:2px solid var(--teal);outline-offset:1px}.ncard .np{display:none}.ncard .nst{margin:.25rem 0 0;font-size:.78rem;color:var(--muted)}.ncard .nst:empty{display:none}.ncard textarea{display:block}.nbtns .fbtn{white-space:nowrap;flex:0 0 auto}.nact a.flink{color:var(--teal)}
@media (max-width:600px){.nbtns{margin-left:0;width:100%}.nbtns .fbtn{flex:1 1 0}.nhd{flex-direction:column;gap:.3rem}}
@media print{.ntools,.nact,.ncard textarea,.ncard .nst,.notes .intro p,.sitenav{display:none}.ncard .np{display:block;white-space:pre-wrap}.ncard{break-inside:avoid;border-left-width:3px}}
.pweak{list-style:none;padding:0;margin:0}.pweak li{display:flex;align-items:center;gap:.8rem;padding:.5rem 0;border-bottom:1px solid var(--line)}
.pweak li div{flex:1;display:flex;flex-direction:column}.pweak li div a{color:var(--ink);font-weight:600}.pweak small{color:var(--muted)}
.pweak .fbtn{min-width:0;padding:.35rem .9rem;font-size:.85rem;text-decoration:none}
.pnone{color:var(--muted)}.pempty{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:10px;padding:.9rem 1.1rem;margin:0 0 1.5rem}
.pbk{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1.2rem 1.4rem}.pbk h2{margin-top:0}
.bact{display:flex;gap:.6rem;flex-wrap:wrap}.bact .fbtn{flex-direction:row;gap:.4rem}.bact label.fbtn{cursor:pointer}
.blast{color:var(--muted);font-size:.9rem;margin:.8rem 0 0}.bmsg{margin:.6rem 0 0;padding:.6rem .9rem;border-radius:8px}.bmsg.ok{background:color-mix(in srgb,var(--teal) 14%,transparent)}.bmsg.bad{background:color-mix(in srgb,var(--accent) 14%,transparent)}
@media (max-width:760px){.ptiles{grid-template-columns:1fr 1fr}.pcols{grid-template-columns:1fr}.ptab th,.ptab td{padding:.5rem .55rem}}
.fdue{display:flex;align-items:center;gap:1rem;flex-wrap:wrap;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:.8rem 1rem;margin:0 0 1.6rem}.fdue div{flex:1;min-width:14rem;color:var(--muted)}.fdue b{color:var(--ink)}
.pmist{margin-top:1rem;text-decoration:none}
.br,.box{scroll-margin-top:130px}.br:target,.box:target{box-shadow:0 0 0 3px var(--gold);animation:brflash 2.5s ease-out}@keyframes brflash{0%{background:color-mix(in srgb,var(--gold) 30%,var(--card))}100%{background:var(--card)}}
.fsearch{margin:0 0 1.6rem}.fsearch .search{margin:0;max-width:none}#fres{margin-top:.8rem;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:.8rem 1rem}.fsh{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap;margin-bottom:.4rem}.fsh div{flex:1;min-width:14rem}.fsh small{display:block;color:var(--muted)}.fsh .fbtn{min-width:0;padding:.5rem 1rem;flex-direction:row;text-decoration:none}.flist{list-style:none;margin:0;padding:0;max-height:26rem;overflow:auto}.flist li{border-top:1px solid var(--line)}.flist button{all:unset;box-sizing:border-box;display:flex;flex-direction:column;gap:.15rem;width:100%;padding:.55rem .3rem;cursor:pointer;border-radius:6px}.flist button:hover,.flist button:focus-visible{background:color-mix(in srgb,var(--teal) 9%,transparent)}.flist b{font-weight:500;line-height:1.4}.flist small{color:var(--muted);font-size:.8rem}.flist .fin{font-size:.86rem;color:var(--muted)}.flist .fin i{font-style:normal;font-weight:600}.fk{align-self:flex-start;font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--teal)}.flist mark{background:color-mix(in srgb,var(--gold) 40%,transparent);color:inherit;border-radius:3px;padding:0 .1em}.fsl{color:var(--muted);margin:.3rem 0}
.exseg{display:inline-flex;align-items:center;gap:.2rem;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:.2rem;font-size:.88rem}.exseg span{padding:0 .5rem 0 .6rem;color:var(--muted);font-weight:600;white-space:nowrap}.exseg button{font:inherit;font-weight:600;border:0;background:none;color:var(--ink);border-radius:999px;padding:.3rem .8rem;cursor:pointer}.exseg button:hover{background:color-mix(in srgb,var(--teal) 12%,transparent)}.exseg button[aria-pressed=true]{background:var(--pri-bg);color:var(--pri-fg)}.exseg button:focus-visible{outline:3px solid var(--teal);outline-offset:1px}.prog{max-width:none}.prog .pt,.prog .bar{max-width:640px}.pfil{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1.2rem;margin-top:.9rem}.prog .pfil label{margin-left:0}.pfil .exseg{font-size:.82rem}.fsearch,.tform,.pempty,.ptiles{margin-top:0}#decks>.exseg,#tsetup>.exseg,main>.exseg{margin:0 0 1rem}.exland{margin:2rem 0 0;display:flex;justify-content:center}.exland+.tools{margin-top:1rem}
.tconf{display:flex;flex-wrap:wrap;align-items:center;gap:.45rem;margin:.9rem 0 0;padding:.7rem .8rem;border:1px dashed var(--line);border-radius:10px}.tconf span{flex-basis:100%;color:var(--muted);font-size:.88rem;font-weight:600}.tconf button{font:inherit;font-weight:650;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.45rem 1rem;cursor:pointer;display:inline-flex;gap:.4rem;align-items:center}.tconf button[aria-pressed=true],.tconf button:hover{background:var(--pri-bg);color:var(--pri-fg);border-color:transparent}.cs{color:var(--teal)}.cu{color:var(--gold)}.cg{color:var(--accent)}.tconf button.cs{border-color:var(--teal)}.tconf button.cu{border-color:var(--gold)}.tconf button.cg{border-color:var(--accent)}.tcfl{margin:.6rem 0 0;font-size:.9rem;color:var(--muted)}.tcb{font-size:.75rem;font-weight:700;border:1px solid currentColor;border-radius:999px;padding:0 .45rem;margin-left:.3rem}.tcal{margin:1.4rem 0}.tsw{background:color-mix(in srgb,var(--accent) 12%,transparent);border-left:4px solid var(--accent);border-radius:8px;padding:.7rem .9rem}.tsw.ok{background:color-mix(in srgb,var(--teal) 12%,transparent);border-left-color:var(--teal)}.ri.sw>summary{box-shadow:inset 3px 0 0 var(--accent)}.trev h2 label+label{margin-left:1rem}.hsw{color:var(--accent);font-style:normal;font-weight:600}
.psit{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:14px;padding:1rem 1.2rem;margin:0 0 1.4rem}.psitf{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem;margin-bottom:.4rem}.psitf label{font-weight:700}.psitf select,.psitf input{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.35rem .5rem}.psd{font-size:1.05rem;margin:.4rem 0}.psd b:first-child{font-family:var(--serif);font-size:2.2rem;color:var(--accent);margin-right:.2rem}.psit .bact{margin-top:.6rem}.psit .bact .fbtn{text-decoration:none;min-width:0;padding:.5rem 1rem}.fsit{margin:0 0 .8rem;color:var(--muted)}.fsit b{color:var(--ink)}.exland{flex-wrap:wrap;gap:.6rem;align-items:center}.sitpill{font-weight:600;font-size:.9rem;color:var(--accent);text-decoration:none;border:1px solid currentColor;border-radius:999px;padding:.35rem .9rem}.sitpill:hover{background:var(--accent);color:#fff}
.fsitw{display:flex;align-items:center;gap:.8rem;flex-wrap:wrap;margin:0 0 .8rem}.fsitw .fsit{margin:0;flex:1;min-width:16rem}.fsitw .fbtn{min-width:0;padding:.55rem 1.1rem;flex-direction:row}.pwl{color:var(--muted);margin:.3rem 0}.pwarn{background:color-mix(in srgb,var(--gold) 16%,transparent);border-left:4px solid var(--gold);border-radius:8px;padding:.55rem .8rem;margin:.5rem 0}.ptoday{margin:.5rem 0 0;font-size:.95rem}
.sitenav{border-top:1px solid var(--line)}.sitenav .in2{max-width:1320px;margin:0 auto;display:flex;gap:.15rem;overflow-x:auto;padding:.3rem 1.25rem;scrollbar-width:none}.sitenav .in2::-webkit-scrollbar{display:none}.sitenav a{font-size:.84rem;font-weight:600;color:var(--muted);text-decoration:none;padding:.28rem .7rem;border-radius:999px;white-space:nowrap;transition:background-color .15s,color .15s}.sitenav a:hover{color:var(--ink);background:color-mix(in srgb,var(--teal) 12%,transparent)}.sitenav a[aria-current=page]{background:var(--pri-bg);color:var(--pri-fg)}@media (max-width:860px){.sitenav .in2{padding:.3rem .9rem}}@media (max-width:640px){.topbar .nav>a.all{display:none}.sitenav .in2{padding:.35rem .75rem;gap:.1rem;scroll-padding:0 2rem;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 1.1rem,#000 calc(100% - 2rem),transparent 100%);mask-image:linear-gradient(90deg,transparent 0,#000 1.1rem,#000 calc(100% - 2rem),transparent 100%)}.sitenav a{font-size:.82rem;padding:.3rem .65rem}.psitf select{max-width:100%;min-width:0;flex:1 1 12rem}body:not(:has(.topbar .search)) .brand span{display:inline;font-size:1.05rem;white-space:nowrap}}@media (max-width:390px){body:not(:has(.topbar .search)) .brand span{font-size:.9rem}body:not(:has(.topbar .search)) .topbar .in{gap:.45rem}}@media (max-width:330px){body:not(:has(.topbar .search)) .brand span{display:none}}
.guide{max-width:820px}.gtoc{display:flex;flex-wrap:wrap;gap:.45rem;margin:0 0 1.8rem}.gtoc a{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.35rem .85rem;font-size:.88rem;font-weight:600;text-decoration:none;transition:background-color .15s,color .15s,border-color .15s}.gtoc a:hover{background:var(--pri-bg);color:var(--pri-fg);border-color:transparent}.gsec{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.4rem;margin:0 0 1rem;scroll-margin-top:124px}.gsec h2{margin:0 0 .6rem;font-family:var(--serif)}.gsec p,.gsec li{line-height:1.6}.gsec ul,.gsec ol{padding-left:1.2rem;margin:.4rem 0}.gsec li{margin:.35rem 0}.gsec a{color:var(--ink);font-weight:600}.gland{font-weight:600;font-size:.9rem;color:var(--ink)}
"""


SW_JS = r"""
const V='__VERSION__',CORE=__CORE__,CC='frca-core-'+V,PC='frca-pages',AC='frca-assets';
self.addEventListener('install',e=>{e.waitUntil(caches.open(CC).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('frca-core-')&&k!==CC).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const put=(name,req,res)=>{if(res&&res.ok&&res.type==='basic'){const c=res.clone();caches.open(name).then(x=>x.put(req,c))}return res};
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>put(PC,r,res)).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('offline.html'))));return}
if(u.pathname.endsWith('/sw.js'))return;
e.respondWith(caches.match(r,{ignoreSearch:u.pathname.endsWith('.json')}).then(m=>{const net=fetch(r).then(res=>put(AC,r,res)).catch(()=>m);return m||net}))});
"""

def build_pwa(n_maps):
    """Manifest, icons, offline page and service worker (written last, versioned by content)."""
    icons = os.path.join(ROOT, "icons")
    for f in os.listdir(icons):
        shutil.copy2(os.path.join(icons, f), os.path.join(OUT, "assets", f))
    json.dump({"name": SITE_TITLE, "short_name": "FRCA Mindmaps", "start_url": "./index.html", "scope": "./",
               "display": "standalone", "background_color": "#f7f4ef", "theme_color": "#14213d",
               "description": "One-page FRCA revision mindmaps, flashcards and viva practice.",
               "icons": [{"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
                         {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
                         {"src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
              open(os.path.join(OUT, "manifest.webmanifest"), "w"), indent=1)
    open(os.path.join(OUT, "offline.html"), "w").write(head(f"Offline · {SITE_TITLE}", "You are offline.", "", "offline.html") + f"""
<body><main class="page"><div class="intro"><h1>You're offline</h1><p>This page hasn't been saved on this device yet. Pages you have opened before still work without a connection.</p>
<p><a href="index.html">Home</a> · <a href="maps.html">All mindmaps</a> · <a href="flashcards.html">Flashcards</a></p></div></main>{THEME_JS}</body></html>""")
    rel = lambda *a: "/".join(a)
    assets = [rel("assets", "cards", f) for f in sorted(os.listdir(os.path.join(OUT, "assets", "cards")))]
    assets += [rel("assets", "sba", f) for f in sorted(os.listdir(os.path.join(OUT, "assets", "sba")))]
    assets += [rel("diagrams", f) for f in sorted(os.listdir(os.path.join(OUT, "diagrams"))) if f.endswith(".png")]
    core = ["./", "index.html", "maps.html", "flashcards.html", "questions.html", "progress.html", "notes.html", "guide.html", "offline.html", "manifest.webmanifest", "assets/style.css",
            "assets/mindmap.js", "assets/logo.svg", "assets/search.json", "assets/icon-192.png"]
    hsh = hashlib.md5()
    for x in core[1:] + assets[:40]:
        hsh.update(open(os.path.join(OUT, x), "rb").read())
    open(os.path.join(OUT, "sw.js"), "w").write(SW_JS.replace("__VERSION__", hsh.hexdigest()[:10]).replace("__CORE__", json.dumps(core)))


def _ic(d):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{d}"/></svg>'


LANDING_TOOLS = [
    ("maps.html?view=mindmap", "", "Giant mindmap", "Explore every topic as one map",
     _ic("M12 9a3 3 0 1 1 0 6 3 3 0 0 1 0-6ZM4 2h4v4H4V2Zm12 0h4v4h-4V2ZM4 18h4v4H4v-4Zm12 0h4v4h-4v-4ZM7.4 6.4l2.8 2.8-1 1-2.8-2.8 1-1Zm9.2 0 1 1-2.8 2.8-1-1 2.8-2.8ZM9.2 13.8l1 1-2.8 2.8-1-1 2.8-2.8Zm5.6 0 2.8 2.8-1 1-2.8-2.8 1-1Z")),
    ("diagrams.html", "", "Diagrams", "Browse the must-know diagrams",
     _ic("M3 3h2v16h16v2H3V3Zm4 12.6 4.3-5.8 3.4 3 4.6-6.4 1.6 1.2-5.9 8.1-3.4-3-3 4.1L7 15.6Z")),
    ("downloads/frca-equations.pdf", " download", "Equations", "Download the key FRCA equations (PDF)",
     _ic("M6 2h9l5 5v15H6V2Zm2 2v16h10V8h-4V4H8Zm2 7h6v2h-6v-2Zm0 4h6v2h-6v-2Z")),
    ("flashcards.html", "", "Flashcards", "Quick Qs, vivas and SBAs, spaced",
     _ic("M7 3h13a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1h-2v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1h2V4a1 1 0 0 1 1-1Zm1 5h9a1 1 0 0 1 1 1v5h1V5H8v3Zm-3 2v9h11v-9H5Z")),
    ("questions.html", "", "Practice test", "Timed exam-style SBA questions",
     _ic("M9 2h6v2h4a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h4V2Zm-3 4v14h12V6h-3v2H9V6H6Zm4.2 10.6-2.6-2.6 1.4-1.4 1.2 1.2 3.8-3.8 1.4 1.4-5.2 5.2Z")),
    ("progress.html", "", "My revision", "Your progress, weak spots and backup",
     _ic("M4 20V11h3v9H4Zm6.5 0V4h3v16h-3ZM17 20v-6h3v6h-3Z")),
    ("exams.html", "", "Exam dates", "Upcoming Primary and Final FRCA sittings",
     _ic("M7 2h2v2h6V2h2v2h3a1 1 0 0 1 1 1v15a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h3V2Zm12 8H5v9h14v-9ZM5 6v2h14V6H5Zm2 6h4v4H7v-4Z")),
    ("links.html", "", "Useful websites", "Hand-picked anaesthesia resources",
     _ic("M10.6 13.4a1 1 0 0 1 0-1.4l3.5-3.5a1 1 0 1 1 1.4 1.4L12 13.4a1 1 0 0 1-1.4 0ZM7.8 21a4.8 4.8 0 0 1-3.4-8.2l2.5-2.5 1.4 1.4-2.5 2.5a2.8 2.8 0 0 0 4 4l2.5-2.5 1.4 1.4-2.5 2.5A4.8 4.8 0 0 1 7.8 21Zm9.3-7.3-1.4-1.4 2.5-2.5a2.8 2.8 0 0 0-4-4l-2.5 2.5-1.4-1.4 2.5-2.5a4.8 4.8 0 0 1 6.8 6.8l-2.5 2.5Z")),
    ("conferences.html", "", "Conferences", "UK, European and international meetings",
     _ic("M12 2a10 10 0 1 1 0 20 10 10 0 0 1 0-20Zm-2.1 2.4A8 8 0 0 0 4.1 11h3.4c.1-2.4.9-4.7 2.4-6.6Zm4.2 0c1.5 1.9 2.3 4.2 2.4 6.6h3.4a8 8 0 0 0-5.8-6.6ZM12 4.4c-1.4 1.8-2.3 4.1-2.5 6.6h5c-.2-2.5-1.1-4.8-2.5-6.6ZM4.1 13a8 8 0 0 0 5.8 6.6c-1.5-1.9-2.3-4.2-2.4-6.6H4.1Zm5.4 0c.2 2.5 1.1 4.8 2.5 6.6 1.4-1.8 2.3-4.1 2.5-6.6h-5Zm7 0c-.1 2.4-.9 4.7-2.4 6.6a8 8 0 0 0 5.8-6.6h-3.4Z")),
]
TOOLS_HTML = '<ul class="tools">' + "".join(
    f'<li><a href="{h}"{dl}>{svg}<b>{t}</b><span>{d}</span></a></li>' for h, dl, t, d, svg in LANDING_TOOLS) + "</ul>"


def landing_jsonld(n_maps, n_secs, years):
    """schema.org description of the site and its collection of mindmaps; the collection lives at the syllabus index."""
    home, idx = f"{SITE_URL}/", f"{SITE_URL}/maps.html"
    graph = [
        {"@type": "WebSite", "@id": home + "#website", "url": home, "name": SITE_TITLE, "inLanguage": "en-GB",
         "description": "Free FRCA revision: one-page visual summaries of BJA Education articles, NAPs, MBRRACE and the "
                        "core Primary FRCA syllabus, with flashcards, viva practice and exam-style questions."},
        {"@type": "WebPage", "@id": home + "#webpage", "url": home, "name": SITE_TITLE, "inLanguage": "en-GB",
         "isPartOf": {"@id": home + "#website"}, "about": {"@id": idx + "#collection"},
         "primaryImageOfPage": f"{SITE_URL}/assets/icon-512.png"},
        {"@type": "Collection", "@id": idx + "#collection", "url": idx, "name": f"{SITE_TITLE}: all mindmaps",
         "description": f"{n_maps} one-page mindmaps of BJA Education articles ({years}), NAPs, MBRRACE-UK and the "
                        f"Primary FRCA syllabus, arranged in {n_secs} sections of the RCoA curriculum.",
         "collectionSize": n_maps, "inLanguage": "en-GB", "isAccessibleForFree": True,
         "learningResourceType": "Mind map", "educationalUse": "Exam revision",
         "audience": {"@type": "EducationalAudience", "educationalRole": "Anaesthesia trainee"},
         "about": {"@type": "Thing", "name": "Fellowship of the Royal College of Anaesthetists (FRCA) examination"},
         "isPartOf": {"@id": home + "#website"}},
    ]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + ld.replace("</", "<\\/") + "</script>"


def build_landing(n_maps, n_secs, years):
    return head(SITE_TITLE, f"{n_maps} one-page visual summaries of BJA Education articles and national reports for FRCA revision, organised by the RCoA syllabus.",
                extra=landing_jsonld(n_maps, n_secs, years)) + f"""
<body class="landing">{THEME_BTN}<main class="hero">
{HERO_LOGO}
<h1>Mindmaps <em>for the</em> FRCA</h1>
<p class="lede">One-page visual summaries of BJA Education articles, NAPs, MBRRACE and the core Primary FRCA syllabus, arranged by the RCoA curriculum. Built for revision on the go.</p>
<div class="actions"><a class="btn primary" href="maps.html">Enter <span aria-hidden="true">→</span></a>
<a class="btn kofi" href="{e(KOFI_URL)}" target="_blank" rel="noopener">{KOFI_CUP}Support on Ko-fi</a></div>
<div class="exland">{EXAM_SEG}<a class="gland" href="guide.html">New here? How to use the site →</a><a class="sitpill" id="sitpill" href="progress.html#exam" hidden></a></div>{TOOLS_HTML}<script>(()=>{{const p=document.getElementById("sitpill"),f=()=>{{const v=frcaSit.get(),d=frcaSit.days();p.hidden=!v||d<0;if(v&&d>=0)p.textContent=d?`${{d}} day${{d===1?"":"s"}} to ${{v.name}} →`:`Good luck today →`}};f();addEventListener("frca-sit",f)}})()</script>
<ul class="stats"><li><b>{n_maps}</b>mindmaps</li><li><b>{n_secs}</b>syllabus sections</li><li><b>{years}</b>publications</li></ul>
{MISSION}
<div class="notice">{READ_P}</div>
{CAVEAT}</main><p class="fineprint">{FOOTER}</p>{THEME_JS}</body></html>"""



def flashcard_todo(maps):
    """Write flashcards_todo.txt: everything still missing hand-written study material, so new uploads get
    quick questions, viva scenarios and exam questions (see authoring/README.md). Returns {section: [...]}."""
    sid = lambda m: re.sub(r"[^A-Za-z0-9-]", "_", m["pmc"])
    kinds = (("qa", QA_DIR), ("viva", VIVA_DIR), ("sba", SBA_DIR))
    skip = {("PMC10874713", "viva"), ("PMC10874713", "sba"), ("PMC10300449", "sba")}  # repeatedly blocked by the safety filter
    todo = {}
    for m in maps:
        miss = [k for k, d in kinds if not os.path.exists(os.path.join(d, sid(m) + ".json")) and (sid(m), k) not in skip]
        if miss:
            todo.setdefault(m["sec"], []).append((sid(m), m["title"], miss, m["file"]))
    import sys
    sys.path.insert(0, os.path.join(ROOT, "equations"))
    import make_equations as meq
    basic = [f"e-{si}-{re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-')}.json  (equation: {nm})"
             for si, (_s, _c, rows) in enumerate(meq.SECTIONS) for nm, _f, _n in rows]
    basic += [f"dg-{i}.json  (diagram: {t})" for i, t, _c in json.load(open(os.path.join(ROOT, "site_diagrams.json")))]
    basic = [b for b in basic if not os.path.exists(os.path.join(BASIC_VIVA_DIR, b.split()[0]))]
    n = sum(map(len, todo.values()))
    lines = [f"# Study material still to write: {n} mindmaps, {len(basic)} equations/diagrams. Regenerated on every build.",
             "# Columns: ID, missing kinds (qa = quick questions, viva = viva scenarios, sba = exam questions), title.",
             "# How to fill the gaps: authoring/README.md. Map filenames to hand to agents: flashcards_todo_files.txt", ""]
    for sec, rows in sorted(todo.items()):
        lines.append(f"## {sec} ({len(rows)})")
        lines += [f"{i}\t{'+'.join(miss)}\t{t}" for i, t, miss, _f in rows]
        lines.append("")
    if basic:
        lines += [f"## Equation and diagram vivas ({len(basic)}) -> flashcards_viva_basic/", *basic, ""]
    open(os.path.join(ROOT, "flashcards_todo.txt"), "w").write("\n".join(lines))
    files = {k: [f for rows in todo.values() for _i, _t, miss, f in rows if k in miss] for k, _d in kinds}
    open(os.path.join(ROOT, "flashcards_todo_files.txt"), "w").write(
        "".join(f"# missing {k}\n" + "".join(x + "\n" for x in v) for k, v in files.items() if v))
    return todo, basic


def main():
    maps = load_maps()
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    open(os.path.join(OUT, "assets", "logo.svg"), "w").write(LOGO_SVG)
    open(os.path.join(OUT, "assets", "style.css"), "w").write(CSS.strip() + EXTRA_CSS.rstrip() + "\n")
    shutil.copy(os.path.join(ROOT, "site_mindmap.js"), os.path.join(OUT, "assets", "mindmap.js"))
    shutil.copy(os.path.join(ROOT, "vendor", "pdf-lib.min.js"), os.path.join(OUT, "assets", "pdf-lib.min.js"))  # MIT, see vendor/pdf-lib-LICENSE.md
    shutil.copy(os.path.join(ROOT, "vendor", "qrcode.js"), os.path.join(OUT, "assets", "qrcode.js"))  # MIT, see vendor/qrcode-LICENSE.md
    copy_pdfs(maps)
    page, n_secs = build_maps_page(maps)
    build_map_pages(maps)
    open(os.path.join(OUT, "diagrams.html"), "w").write(build_diagrams_page())
    open(os.path.join(OUT, "links.html"), "w").write(build_links_page()[0])
    conf_html, conf_ics = build_conferences_page()
    open(os.path.join(OUT, "conferences.html"), "w").write(conf_html)
    exam_html, exam_ics = build_exams_page()
    open(os.path.join(OUT, "exams.html"), "w").write(exam_html)
    write_ics({**conf_ics, **exam_ics})
    decks = build_flashcard_data(maps)
    open(os.path.join(OUT, "flashcards.html"), "w").write(build_flashcards_page(decks))
    open(os.path.join(OUT, "progress.html"), "w").write(build_progress_page(maps, decks))
    open(os.path.join(OUT, "guide.html"), "w").write(build_guide_page())
    open(os.path.join(OUT, "notes.html"), "w").write(build_notes_page(maps))
    open(os.path.join(OUT, "questions.html"), "w").write(build_test_page(build_test_data(maps)))
    json.dump({m["slug"]: m["words"] for m in maps}, open(os.path.join(OUT, "assets", "search.json"), "w"),
              ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(OUT, "maps.html"), "w").write(page)
    yrs = sorted({m["year"] for m in maps})
    open(os.path.join(OUT, "index.html"), "w").write(build_landing(len(maps), n_secs, f"{yrs[0]}–{yrs[-1]}"))
    # PWA last: it lists and hashes the finished pages
    build_pwa(len(maps))
    other = [m["title"] for m in maps if m["sec"] == "OT"]
    print(f"Built {len(maps)} maps in {n_secs} sections -> {OUT}")
    todo, basic = flashcard_todo(maps)
    if todo or basic:
        print(f"Study material to write: {sum(map(len, todo.values()))} maps"
              f"{' (' + ', '.join(f'{k} {len(v)}' for k, v in sorted(todo.items())) + ')' if todo else ''}"
              f"{f', {len(basic)} equations/diagrams' if basic else ''} -> flashcards_todo.txt (see authoring/README.md)")
    if other:
        print("Unassigned (shown under 'Other'):", *other, sep="\n  ")


if __name__ == "__main__":
    main()
