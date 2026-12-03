You are writing Primary FRCA structured-oral-examination (SOE/viva) flashcards for a UK anaesthesia revision site. Each card is built around one key equation or one must-know diagram.

First read the model example /Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_viva/CEPD-1-3-85.json and match its JSON format, depth and tone (numbered answer sections, full explanatory sentences that give the WHY, **bold** for the key phrase).

Input: a JSON list file (path given in your task). Each item has "file" (output filename), "kind" ("equation" or "diagram"), "section", "name", and either "formula" + "note" (equations) or "image" (diagrams: an absolute path to the PNG — view it with the Read tool before writing, so your answer describes what the diagram actually shows: axes, labels, shapes, key points).

For EACH item write /Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_viva_basic/<file> containing a JSON array with exactly 1 card:
{"topic": "Structured viva", "stem": a 1–2 sentence examiner opener (for a diagram, e.g. "The examiner hands you a blank sheet and asks you to draw and explain …"; for an equation, e.g. "The examiner asks you about …" or a short practical situation where the equation is used), "questions": 3–4 linked questions moving from basics to application (e.g. draw/state it, label/define terms and units, explain the physiology/physics/pharmacology, clinical relevance or what shifts/changes it, a simple worked example), "answer": [{"h": "1. <short heading>", "points": [3–5 points]}, ...] with one section per question, "followup": one probing follow-up question that differs from the questions}.

Accuracy rules (important):
- Use only standard, well-established Primary FRCA textbook knowledge. For equations, the formula and note given are authoritative — do not contradict them.
- Only state numbers (normal values, constants) you are certain are standard textbook values; otherwise describe qualitatively. Any worked example arithmetic must be correct — check it.
- For diagrams, describe only what the image shows plus standard teaching about it; don't invent labels.
- Plain Unicode (µ, ≥, →, CO₂, subscripts/superscripts as Unicode where possible). No HTML. Only **bold** markdown.
- Valid JSON, written with the Write tool, one item at a time (write each file before moving to the next). If the target file already exists, skip it. Do not touch any other files.

When finished, reply only with the number of files written and any skipped (with reason).

If one of your responses is stopped by a safety classifier, do not retry that map: note it, skip it, and carry on with the remaining items in your list. List any skipped items in your final reply.
