"""Self-check: every crossword topic places all its words, and each clue reads back its answer."""
import app

for i, t in enumerate(app.CROSSWORDS):
    rows, clues = app.crossword_layout(t["words"], seed=i)
    answers = sorted(w for w, _ in t["words"])
    read = []
    for d, (dr, dc) in (("across", (0, 1)), ("down", (1, 0))):
        for q in clues[d]:
            read.append("".join(rows[q["r"] + dr * k][q["c"] + dc * k]["ch"] for k in range(q["len"])))
    assert sorted(read) == answers, (t["topic"], set(answers) - set(read))
    print(f"ok {t['topic']}: {len(rows)}x{len(rows[0])}")
