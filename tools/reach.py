"""Read aggregate public release downloads and optional maintainer traffic via gh."""

import json
import subprocess
import sys


def fetch(endpoint, pages=False):
    cmd = ["gh", "api", "repos/TreyBros/Leveldesk" + endpoint]
    if pages:
        cmd += ["--paginate", "--slurp"]
    return json.loads(subprocess.check_output(cmd))


def main():
    releases = [
        r
        for page in fetch("/releases?per_page=100", True)
        for r in page
        if not r["draft"]
    ]
    total = 0
    for r in releases:
        for a in r["assets"]:
            if a["name"] in ("leveldesk.pyz", "Leveldesk.zip"):
                print(r["tag_name"], a["name"], a["download_count"])
                total += a["download_count"]
    print("Total installer and kit downloads", total)
    print("Stars", fetch("")["stargazers_count"])
    if "--traffic" in sys.argv:
        for section in ("views", "clones"):
            stats = fetch("/traffic/" + section)
            print("Last 14 days", section, stats["count"], "· unique", stats["uniques"])


if __name__ == "__main__":
    main()
