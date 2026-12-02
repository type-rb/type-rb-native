"""Point the original Native project pages at the corresponding canonical reports."""
from pathlib import Path
import sys

DESTINATIONS = {
    "index.html": "capabilities/",
    "dependencies/index.html": "dependencies/",
    "benchmarks/index.html": "benchmarks/",
    "benchmarks/representative.html": "benchmarks/application/",
    "benchmarks/trends.html": "benchmarks/trends.html",
    "benchmarks/weekly.html": "benchmarks/weekly.html",
    "benchmarks/comparison.html": "benchmarks/comparison.html",
}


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
    write_redirects(Path(sys.argv[1]))
