import json, os, re, sys, datetime, urllib.request
from html.parser import HTMLParser

GROUP = os.environ.get("GROUP", "161")
URL = f"https://trit.biz/rr/group/{GROUP}"
DATE = re.compile(r"^\s*(\d{2})\.(\d{2})\.(\d{4})")

class T(HTMLParser):
    """Собирает все непустые текстовые фрагменты страницы по порядку."""
    def __init__(s):
        super().__init__(); s.tokens = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ("script", "style"): s.skip += 1
    def handle_endtag(s, t):
        if t in ("script", "style"): s.skip -= 1
    def handle_data(s, d):
        if s.skip: return
        d = " ".join(d.replace("\xa0", " ").split())
        if d: s.tokens.append(d)

def parse(html):
    p = T(); p.feed(html)
    days, cur, lesson, expected = {}, None, None, 1
    for tok in p.tokens:
        if tok.startswith("©"):
            break
        m = DATE.match(tok)
        if m:
            cur = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
            days[cur] = []; lesson = None; expected = 1
            continue
        if cur is None:
            continue
        if expected <= 8 and tok == str(expected):
            lesson = {"n": expected, "name": "", "rooms": []}
            days[cur].append(lesson); expected += 1
        elif lesson is not None:
            if not lesson["name"]: lesson["name"] = tok
            else: lesson["rooms"].append(tok)
    out = {}
    for k, ls in days.items():
        out[k] = [{"n": x["n"], "name": x["name"], "room": " / ".join(x["rooms"])}
                  for x in ls if x["name"]]
    return out, p.tokens

if __name__ == "__main__":
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    days, tokens = parse(html)
    if not any(days.values()):
        print("Размер страницы:", len(html), "символов; текстовых фрагментов:", len(tokens))
        print("Первые фрагменты:", tokens[:60])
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
