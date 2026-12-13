import json, os, re, sys, datetime, urllib.request
from html.parser import HTMLParser

GROUP = os.environ.get("GROUP", "161")
URL = f"https://trit.biz/rr/group/{GROUP}"
DATE = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.ev = []; s.row = None; s.cell = None; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ("script", "style"): s.skip += 1
        elif t == "tr": s.row = []
        elif t in ("td", "th") and s.row is not None: s.cell = []
    def handle_endtag(s, t):
        if t in ("script", "style"): s.skip -= 1
        elif t in ("td", "th") and s.row is not None and s.cell is not None:
            s.row.append(" ".join("".join(s.cell).split())); s.cell = None
        elif t == "tr" and s.row is not None:
            s.ev.append(("row", s.row)); s.row = None
    def handle_data(s, d):
        if s.skip: return
        if s.cell is not None: s.cell.append(d)
        elif s.row is None and d.strip(): s.ev.append(("text", " ".join(d.split())))

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
p = P(); p.feed(html)

days, cur = {}, None
for kind, val in p.ev:
    text = val if kind == "text" else " ".join(val)
    first = "" if kind == "text" else (val[0] if val else "")
    m = DATE.search(text)
    if m and not first.isdigit():
        cur = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
        days.setdefault(cur, [])
    elif kind == "row" and cur and first.isdigit() and len(val) > 1 and val[1]:
        rooms = [x for x in val[2:] if x]
        days[cur].append({"n": int(first), "name": val[1], "room": " / ".join(rooms)})

if not any(days.values()):
    sys.exit("Расписание не найдено: структура сайта могла измениться")

old = {}
if os.path.exists("schedule.json"):
    try: old = json.load(open("schedule.json", encoding="utf-8"))
    except Exception: pass
if old.get("days") == days and old.get("group") == GROUP:
    print("Без изменений"); sys.exit(0)

out = {"group": GROUP, "updated": datetime.datetime.utcnow().isoformat() + "Z", "days": days}
json.dump(out, open("schedule.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Обновлено, дней:", len(days))
