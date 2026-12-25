#!/usr/bin/env python3
"""HTTP-check every offer URL, stamp http_status/checked_at, mirror api/offers.json.
403 counts as live-but-bot-walled (official URL, automated check refused).
Exit 1 only if a URL is unreachable at network level."""
import concurrent.futures, datetime, json, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent

def check(url):
    err = None
    for method in ("HEAD", "GET", "GET"):  # last GET retries bot-wall disconnects
        try:
            req = urllib.request.Request(url, method=method,
                headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36 global-freebie-radar-check"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status
        except Exception as e:
            code = getattr(e, "code", None)
            if code and (method == "GET" or code not in (403, 405, 501)):
                return code
            err = e
    print(f"UNREACHABLE {url}: {err}", file=sys.stderr)
    return 0

def main():
    data = json.loads((ROOT / "data/offers.json").read_text())
    today = datetime.date.today().isoformat()
    items = data["offers"] + data["dead_offers"]
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        statuses = list(ex.map(lambda o: check(o["url"]), items))
    for o, s in zip(items, statuses):
        o["http_status"], o["checked_at"] = s, today
        print(s, o["id"], o["url"])
    data["checked_at"] = today
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    (ROOT / "data/offers.json").write_text(text)
    (ROOT / "api/offers.json").write_text(text)
    return 1 if 0 in statuses else 0

if __name__ == "__main__":
    sys.exit(main())
