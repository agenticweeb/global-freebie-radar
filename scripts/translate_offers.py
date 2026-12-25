#!/usr/bin/env python3
"""Auto-translate canonical EN offers to ZH/JA/RU. Cache by source hash.
Providers: argos (offline, default in CI), libretranslate, mymemory.
Only new/changed fields hit the provider. Runtime reads i18n/cache/<lang>.json
and falls back to English when a cache entry is missing."""
import argparse, hashlib, json, os, pathlib, re, sys, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ("name", "value", "notes")

def source(o):
    return {"name": o["name"], "value": o.get("value_label", ""), "notes": o.get("notes", "")}

def digest(src):
    return hashlib.sha256("\0".join(src[f] for f in FIELDS).encode()).hexdigest()[:16]

class Argos:
    """Offline Argos Translate. CI installs argostranslate + language packs."""
    def __init__(self):
        try:  # Argos/Stanza packs predate torch 2.6 weights_only default
            import torch
            _load = torch.load
            torch.load = lambda *a, **k: _load(*a, **{**k, "weights_only": False})
        except Exception:
            pass
        import argostranslate.package, argostranslate.translate
        self.pkg, self.tr = argostranslate.package, argostranslate.translate
        self.ready = set()
    def _ensure(self, lang):
        if lang in self.ready: return
        installed = {(p.from_code, p.to_code) for p in self.pkg.get_installed_packages()}
        if ("en", lang) not in installed:
            self.pkg.update_package_index()
            avail = [p for p in self.pkg.get_available_packages() if p.from_code == "en" and p.to_code == lang]
            if not avail: raise RuntimeError(f"no Argos package en->{lang}")
            self.pkg.install_from_path(avail[0].download())
        self.ready.add(lang)
    def translate(self, text, lang):
        if not text: return text
        self._ensure(lang)
        return self.tr.translate(text, "en", lang)

class LibreTranslate:
    def __init__(self):
        self.url = os.environ.get("LIBRETRANSLATE_URL", "https://libretranslate.com/translate")
        self.key = os.environ.get("LIBRETRANSLATE_API_KEY", "")
    def translate(self, text, lang):
        if not text: return text
        body = json.dumps({"q": text, "source": "en", "target": lang, "format": "text",
                           **({"api_key": self.key} if self.key else {})}).encode()
        req = urllib.request.Request(self.url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["translatedText"]

class MyMemory:
    def translate(self, text, lang):
        if not text: return text
        q = urllib.parse.urlencode({"q": text, "langpair": f"en|{lang}"})
        with urllib.request.urlopen(f"https://api.mymemory.translated.net/get?{q}", timeout=30) as r:
            d = json.load(r)
        if str(d.get("responseStatus")) != "200":
            raise RuntimeError(f"MyMemory {d.get('responseStatus')}: {str(d.get('responseDetails'))[:120]}")
        return d["responseData"]["translatedText"]

PROVIDERS = {"argos": Argos, "libretranslate": LibreTranslate, "mymemory": MyMemory}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data/offers.json"))
    ap.add_argument("--cache-dir", default=str(ROOT / "i18n/cache"))
    ap.add_argument("--langs", default="zh,ja,ru")
    ap.add_argument("--provider", default=os.environ.get("TRANSLATE_PROVIDER", "argos"))
    ap.add_argument("--allow-fallback", action="store_true", help="keep EN/stale on provider failure")
    ap.add_argument("--embed", action="store_true", help="re-embed cache into index.html")
    a = ap.parse_args()
    data = json.load(open(a.data))
    offers = data["offers"] + data.get("dead_offers", [])
    cache_dir = pathlib.Path(a.cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    provider = None; total_new = 0
    for lang in a.langs.split(","):
        path = cache_dir / f"{lang}.json"
        cache = json.load(open(path)) if path.exists() else {"lang": lang, "entries": {}}
        entries, changed = {}, 0
        for o in offers:
            src, h = source(o), digest(source(o))
            old = cache["entries"].get(o["id"])
            if old and old.get("hash") == h:
                entries[o["id"]] = old; continue
            if provider is None: provider = PROVIDERS[a.provider]()
            try:
                entries[o["id"]] = {"hash": h, **{f: provider.translate(src[f], lang) for f in FIELDS}}
            except Exception as e:
                if not a.allow_fallback: raise
                print(f"WARN {lang} {o['id']}: {e}; keeping fallback", file=sys.stderr)
                entries[o["id"]] = old or {"hash": h, **src}
            changed += 1
        json.dump({"lang": lang, "entries": entries}, open(path, "w"), ensure_ascii=False, indent=1)
        print(f"{lang}: {len(entries)} entries, {changed} translated")
        total_new += changed
    if a.embed:
        idx = ROOT / "index.html"; s = idx.read_text()
        caches = {l: json.load(open(cache_dir / f"{l}.json"))["entries"] for l in ("zh", "ja", "ru")}
        s = re.sub(r"const EMBEDDED_CACHE=.*?;\nconst \$=",
                   "const EMBEDDED_CACHE=" + json.dumps(caches, ensure_ascii=False) + ";\nconst $=", s, flags=re.S)
        idx.write_text(s); print("embedded cache into index.html")
    print(f"done: {total_new} fields-sets translated via {a.provider}")

if __name__ == "__main__":
    main()
