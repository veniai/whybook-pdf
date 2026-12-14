"""Rebuild 视频版/选题总表.tsv from the PDF bookmarks.

Usage (from the repo root, with pypdf installed):
    python 视频版/tools/build_index.py

Numbering follows ORDER below and is stable: an existing row keeps its number
and its 视频 status; new titles are appended at the end.
"""
import csv, pathlib
from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "视频版" / "选题总表.tsv"
# 1980 年第四版正编 14 册，再接 1990 年代续编 10 册。
ORDER = ["数学1", "物理1", "物理2", "化学1", "化学2", "天文1", "气象1", "地学1",
         "动物1", "动物2", "植物1", "植物2", "医学1", "医学2",
         "数学2", "物理3", "化学3", "天文2", "气象2", "地学2",
         "动物3", "植物3", "医学3", "医学4"]
FIELDS = ["序号", "分册", "页", "题目", "视频状态", "视频链接"]

def titles(vol):
    r = PdfReader(str(ROOT / vol / f"十万个为什么-{vol}.pdf"))
    out = []
    def walk(items):
        for it in items:
            if isinstance(it, list):
                walk(it)
            else:
                out.append((r.get_destination_page_number(it) + 1, it.title.strip()))
    walk(r.outline)
    return out

old = {}
if OUT.exists():
    with OUT.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            old[(row["分册"], row["题目"])] = row
rows, n = [], 0
seen = set()
for vol in ORDER:
    for page, title in titles(vol):
        key = (vol, title)
        seen.add(key)
        if key in old:
            rows.append(old[key])
        else:
            rows.append({"序号": None, "分册": vol, "页": str(page), "题目": title,
                         "视频状态": "", "视频链接": ""})
used = {int(r["序号"]) for r in rows if r["序号"]}
nxt = max(used, default=0) + 1
for r in rows:
    if not r["序号"]:
        r["序号"] = f"{nxt:04d}"
        nxt += 1
rows.sort(key=lambda r: int(r["序号"]))
with OUT.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, FIELDS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} titles -> {OUT}")
