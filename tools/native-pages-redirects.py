"""Point the original Native project pages at the corresponding canonical reports."""
import json
from pathlib import Path
import sys
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent / "daily-performance"))
import state
sys.path.insert(0, str(Path(__file__).resolve().parent / "representative-performance"))
import publication

DESTINATIONS = {
    "index.html": "capabilities/",
    "dependencies/index.html": "dependencies/",
    "benchmarks/index.html": "benchmarks/",
    "benchmarks/representative.html": "benchmarks/application/",
    "benchmarks/trends.html": "benchmarks/trends.html",
    "benchmarks/weekly.html": "benchmarks/weekly.html",
    "benchmarks/comparison.html": "benchmarks/comparison.html",
}


def preserve_reports(root):
    # These snapshots are the public archive after the measurement schedules move.
    # The original Actions artifacts expire even when the archived site is still in use.
    for tier in ("daily", "weekly", "representative"):
        relative = f"benchmarks/{tier}-state.json"
        with urllib.request.urlopen("https://type-rb.github.io/type-rb-native/" + relative, timeout=30) as response:
            raw = response.read(8_000_001)
        if len(raw) > 8_000_000:
            raise ValueError(f"Archived {tier} state exceeds its limit")
        data = json.loads(raw)
        if tier == "representative":
            publication.validate(data)
        else:
            state.validate(data)
        expected_profile = "weekly" if tier == "weekly" else None
        if not data["latest"] or not data["history"]:
            raise ValueError(f"Missing archived {tier} measurements")
        if tier != "representative" and data["latest"].get("profile") != expected_profile:
            raise ValueError(f"Wrong archived measurement profile for {tier}")
        (root / relative).write_bytes(raw)


def write_redirects(root):
    for source, route in DESTINATIONS.items():
        page = root / source
        if not page.is_file():
            raise ValueError(f"Missing legacy page {source}")
        url = "https://type-rb.github.io/" + route
        page.write_text(f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Moved · TypeRB</title><link rel="canonical" href="{url}">
<script>location.replace(document.querySelector('link[rel="canonical"]').href + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0; url={url}">
</head><body><p>This report has moved to the <a href="{url}">official TypeRB site</a>.</p></body></html>
''')


if __name__ == "__main__":
    root = Path(sys.argv[1])
    preserve_reports(root)
    write_redirects(root)
