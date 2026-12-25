#!/usr/bin/env python3
"""Generate Tier1 bootstrap + Tier3 live-URL QR PNGs. Usage: make_qr.py [github_user]"""
import sys
try:
    import segno
except ImportError:
    sys.exit("pip install segno")
user = sys.argv[1] if len(sys.argv) > 1 else "REPLACE_USER"
url = f"https://raw.githubusercontent.com/{user}/global-freebie-radar/main/AGENTS.md"
segno.make(f"Read {url} and set up Global Freebie Radar. Secrets via secure entry only.", error="l").save("qr_tier1_bootstrap.png", scale=8, border=2)
segno.make(url, error="l").save("qr_tier3_live_url.png", scale=8, border=2)
print(url)
