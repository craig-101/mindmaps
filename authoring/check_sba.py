import json, os, re, collections, sys
D = "/Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_sba"
want = [re.search(r"\(([^()]*)\)\.json$", l).group(1) for l in open(sys.argv[1]).read().split("\n") if l.strip()]
bad, n, pos, missing = [], 0, collections.Counter(), []
for i in want:
    f = os.path.join(D, i + ".json")
    if not os.path.exists(f): missing.append(i); continue
    try:
        d = json.load(open(f)); assert isinstance(d, list) and 1 <= len(d) <= 4, "count"
        for c in d:
            for k in ("stem", "lead", "options", "answer", "explanation"): assert c.get(k) not in (None, ""), k
            assert len(c["options"]) == 5 and all(isinstance(o, str) and o for o in c["options"]), "options"
            assert isinstance(c["answer"], int) and 0 <= c["answer"] <= 4, "answer"
            assert len(set(c["options"])) == 5, "dup option"
            pos[c["answer"]] += 1; n += 1
    except Exception as e: bad.append((i, repr(e)))
print("maps", len(want), "done", len(want) - len(missing), "questions", n, "answer positions", dict(sorted(pos.items())))
print("bad", bad); print("missing", len(missing))
