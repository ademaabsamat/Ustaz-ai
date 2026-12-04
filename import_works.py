# -*- coding: utf-8 -*-
"""Parse adebiet/*.docx -> data/works.json (one-time import)."""
import sys, io, os, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import docx

BASE = os.path.dirname(os.path.abspath(__file__))
NUM_TITLE = re.compile(r"^\d+([–\-]\d+)?\.\s*")
# author byline like "Айгүл Кемелбаева" / "Жәркен Бөдешұлы" (2-3 capitalized words)
AUTHOR_LINE = re.compile(r"^[А-ЯӘҒҚҢӨҰҮҺІ][а-яәғқңөұүһі]+( [А-ЯӘҒҚҢӨҰҮҺІ][а-яәғқңөұүһі]+){1,2}$")
FILES = {g: f"{g}-synyp_shygarmalar_zhinagy.docx" for g in (5, 6, 7, 8, 9)}
FILES[10] = "10-synyp_9_shygarma.docx"
FILES[11] = "11-synyp_5_shygarma.docx"

works = []
for grade in (5, 6, 7, 8, 9, 10, 11):
    path = os.path.join(BASE, "adebiet", FILES[grade])
    d = docx.Document(path)
    paras = []  # (text, is_bold)
    for p in d.paragraphs:
        t = p.text.strip()
        runs = [r for r in p.runs if r.text.strip()]
        bold = bool(runs) and all(r.bold for r in runs)
        paras.append((t, bold))

    def is_title(i):
        t, bold = paras[i]
        if not t or not bold:
            return False
        if grade == 5:
            return "ТАРАУ" not in t  # chapter markers are all-caps ТАРАУ lines
        if grade in (10, 11):
            # a real title is followed by an author byline; internal
            # subtitles (БІРІНШІ БӨЛІМ, Бірінші сурет, I, II, ...) are not
            j = i + 1
            while j < len(paras) and not paras[j][0]:
                j += 1
            return j < len(paras) and not paras[j][1] and bool(AUTHOR_LINE.match(paras[j][0]))
        return bool(NUM_TITLE.match(t))

    titles = [i for i in range(len(paras)) if is_title(i)]
    for k, start in enumerate(titles):
        end = titles[k + 1] if k + 1 < len(titles) else len(paras)
        title = NUM_TITLE.sub("", paras[start][0]).strip()
        body = [t for t, _b in paras[start + 1:end]]
        # meta = short first line (author / genre)
        meta = ""
        while body and not body[0]:
            body.pop(0)
        if body and len(body[0]) <= 80:
            meta = body.pop(0)
        text_lines = body
        while text_lines and not text_lines[-1]:
            text_lines.pop()
        # collapse 2+ empty lines
        content, prev_empty = [], False
        for ln in text_lines:
            if not ln:
                if not prev_empty:
                    content.append("")
                prev_empty = True
            else:
                content.append(ln)
                prev_empty = False
        works.append({"grade": grade, "title": title, "meta": meta,
                      "content": "\n".join(content)})

out = os.path.join(BASE, "data", "works.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(works, f, ensure_ascii=False, indent=1)

print(f"Барлығы {len(works)} шығарма -> data/works.json")
for w in works:
    wc = len(w["content"].split())
    print(f"  {w['grade']}-сынып | {w['title'][:50]:52s} | {w['meta'][:40]:42s} | {wc} сөз")
