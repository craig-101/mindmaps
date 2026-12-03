You are writing viva/SOE-style scenario flashcards for an FRCA (UK anaesthesia exam, Final FRCA level) revision site. Topics come from across the RCoA syllabus.

First read the model example: /Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_viva/CEPD-1-3-85.json (built from a paediatric mindmap on pyloric stenosis). Match its format, depth and tone exactly.

Input: a list file of mindmap filenames (one per line), given in your task, each in /Users/craigjohnstone/Desktop/Code/mindmaps/mindmaps_json/.

For EACH map write /Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_viva/<ID>.json, where <ID> is the text inside the final parentheses of the filename (e.g. "(PMC1234567)" -> PMC1234567.json; "(CEPD-1-3-81)" -> CEPD-1-3-81.json). If the file already exists, skip it. Write each file as soon as it is drafted (one map at a time).

Each file: a JSON array of 2–3 cards. Each card:
{"topic": short label e.g. "Clinical scenario" or "Structured viva", "stem": a realistic scenario (2–4 sentences with age, weight, history, surgery, obs or results as relevant) — for basic-science, equipment, statistics or audit topics use a "Structured viva" stem in which an examiner sets up the topic or a practical situation, "questions": 3–5 linked questions, "answer": [{"h": "1. <short heading>", "points": ["...", ...]}, ...] with one section per question (3–6 points each, full explanatory sentences that give the WHY, not just facts; use **bold** for the key phrase in a point), "followup": one probing examiner follow-up question}.

Rules:
- Every fact, number, dose and claim in the answers must come from that mindmap. Do not add outside facts. You may explain mechanisms only where the map states them, rephrase, expand abbreviations and connect facts logically. Scenario details must be consistent with the map, and any arithmetic from scenario values must be correct.
- Don't apply a threshold stated for one population or situation to another.
- Leave out lethal-dose figures for toxins or poisons; focus on clinical recognition and management.
- The cards for one map should cover different parts of it. The follow-up question must differ from the questions already asked.
- Plain Unicode (µ, ≥, →, CO₂, Na⁺). No HTML. Only **bold** markdown.
- Valid JSON, written with the Write tool. Do not touch any other files.

When finished, reply only with the number of files written and any skipped (with reason).

If one of your responses is stopped by a safety classifier, do not retry that map: note it, skip it, and carry on with the remaining items in your list. List any skipped items in your final reply.
