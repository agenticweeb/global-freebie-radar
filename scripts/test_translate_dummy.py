#!/usr/bin/env python3
"""Prove a brand-new EN offer auto-translates with an empty cache."""
import json, pathlib, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    data = {"offers": [{"id": "dummy-test", "name": "Dummy free cloud hosting",
                        "value_label": "Free server for testing",
                        "notes": "No card required. Verify limits before signup."}],
            "dead_offers": []}
    (td / "offers.json").write_text(json.dumps(data))
    subprocess.run([sys.executable, str(root / "scripts/translate_offers.py"),
                    "--data", str(td / "offers.json"), "--cache-dir", str(td / "cache"),
                    "--langs", "ja", "--provider", "argos"], check=True)
    entry = json.load(open(td / "cache/ja.json"))["entries"]["dummy-test"]
    print("DUMMY_JA", json.dumps(entry, ensure_ascii=False))
    assert entry["name"] != data["offers"][0]["name"], "name not translated"
    assert any("\u3040" <= c <= "\u30ff" or "\u4e00" <= c <= "\u9fff" for c in entry["notes"]), "no Japanese in notes"
    print("dummy auto-translate PASS")
