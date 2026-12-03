You are writing exam-style flashcards for an FRCA (UK anaesthesia exam, mainly Final FRCA level) revision site. Topics come from across the RCoA syllabus (e.g. cardiothoracic, neuro, pain, surgical specialties, pharmacology, physiology, equipment/physics, statistics, resuscitation/trauma, global health, national audits).

Input: a list file of mindmap JSON filenames (one per line), given in your task. Each file is in /Users/craigjohnstone/Desktop/Code/mindmaps/mindmaps_json/. Each JSON has title, tagline, left/right branches (each {"h": heading, "items": [...]}), keyPoints and tips.

For EACH file, write /Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_qa/<ID>.json where <ID> is the text inside the final parentheses of the filename (e.g. "2018 - Some topic (PMC1234567).json" -> PMC1234567.json; "(CEPD-1-3-81)" -> CEPD-1-3-81.json). Write each file as soon as it is drafted (one map at a time). If the target file already exists, skip it.

Content: a JSON array of 8–12 cards, each {"q": "...", "a": "..." or ["...","..."], "topic": "<the branch heading the card draws on, or 'Key points'>"}.
Rules:
- Base every answer strictly on facts stated in that mindmap. Do not add facts, numbers, doses or claims that are not in the map. You may rephrase and expand abbreviations for clarity.
- Questions should read like viva/SOE, SAQ/CRQ or MCQ-stem prompts a consultant examiner would ask ("How would you assess/manage…", "List the causes/risk factors of…", "Why does…", "Describe the mechanism/principle of…", "What dose…", "What are the features/complications of…"). Make each question self-contained (name the topic; never say "this mindmap" or "this article").
- Cover the map broadly: most branches plus the key points; prioritise high-yield, examinable facts.
- Don't generalise a number stated for one specific population or situation to another (e.g. adults vs children).
- Leave out lethal-dose figures for toxins or poisons; focus on clinical recognition and management.
- Answers concise: one or two sentences as a string, or a list of 2–6 short bullet strings for "list" questions.
- Plain Unicode (µ, ≥, →, CO₂ allowed). No HTML or markdown.
- Valid JSON, UTF-8, written with the Write tool. Do not modify any other files.

When done, reply with just the number of files written and any files you skipped and why.

If one of your responses is stopped by a safety classifier, do not retry that map: note it, skip it, and carry on with the remaining maps in your list. List any skipped maps in your final reply.
