# Adding a new mindmap: study material checklist

Every mindmap gets three kinds of hand-written study material, each in its own folder and named by the map's ID
(the text in the final parentheses of its `mindmaps_json/` filename):

| Folder | What | Instructions for the writing agents |
|---|---|---|
| `flashcards_qa/` | 8–12 quick questions | `quick_questions.md` |
| `flashcards_viva/` | 2–3 viva (SOE) scenarios | `viva_scenarios.md` |
| `flashcards_sba/` | 2–4 single-best-answer exam questions | `exam_questions_sba.md` |

New key equations (`equations/make_equations.py`) and must-know diagrams (`site_diagrams.json`) each get one viva in
`flashcards_viva_basic/` (`e-<section>-<slug>.json`, `dg-<image id>.json`); see `equation_diagram_vivas.md`.

## Workflow

1. Add the mindmap JSON, then run `python3 build_site.py`. It ends by listing what is missing and writes:
   - `flashcards_todo.txt`: every gap, by section and kind
   - `flashcards_todo_files.txt`: the map filenames for each missing kind, ready to give to agents
2. For each missing kind, give an agent the matching instruction file plus a list file of map filenames
   (about 20–30 maps per agent).
3. Check the results: valid JSON, and for exam questions `python3 authoring/check_sba.py <list file>`.
   Re-check any calculation questions by hand and sort numeric options into ascending order.
4. Rebuild. The build only reports gaps once all three kinds exist for every map.

Topics about toxins, overdose or self-harm can trip the safety filter: put them in their own small batch and keep to
recognition and management, with no harmful-dose figures. Known permanent gaps are listed in `flashcard_todo()` in `build_site.py`.
