#!/usr/bin/env python3
"""The latest release of every port in catalog.json, and of Port Manager itself, in one file.

GitHub answers only 60 API requests an hour per home address, and a check used one for each
port's repository. .github/workflows/releases-index.yml runs this every 30 minutes with the
workflow's own token and puts the file on the `releases-index` branch; Port Manager downloads
that one file instead.

    GITHUB_TOKEN=... releases_index.py <catalog.json> <out.json> [previous.json]

A repository that can't be read now keeps its entry from the previous file. Repositories
without a release, or with files hosted elsewhere, are left out: Port Manager asks GitHub
about those itself. Exit code 1, and no file, when more than a third can't be read.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SELF = "ksielick/portmanager-miyoo"
API = "https://api.github.com/repos/"
RELEASE = ("tag_name", "name", "prerelease", "published_at", "body")
ASSET = ("name", "size", "digest", "url", "browser_download_url")


def get(path):
    """The parsed answer, or None when GitHub says there is none (404)."""
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "portmanager-miyoo"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == 2:
                raise
        except (OSError, ValueError):
            if attempt == 2:
                raise
        time.sleep(2 * (attempt + 1))


def latest(repo):
    """As Port Manager does it: the latest release, else the newest one that isn't a draft."""
    rel = get(repo + "/releases/latest")
    if rel is None:
        rel = next((r for r in get(repo + "/releases?per_page=5") or [] if not r.get("draft")), None)
    if rel is None:
        return None
    out = {k: rel.get(k) for k in RELEASE}
    out["assets"] = [{k: a.get(k) for k in ASSET} for a in rel["assets"] if a.get("state") == "uploaded"]
    base = f"https://github.com/{repo}/releases/download/".lower()
    if not all(a["browser_download_url"].lower().startswith(base) for a in out["assets"]):
        print(f"{repo}: its files are in another repository (renamed?), left out")
        return None
    return out


def main():
    catalog, target = sys.argv[1:3]
    with open(catalog, encoding="utf-8") as f:
        repos = sorted({p["repo"] for p in json.load(f)["ports"] if p.get("repo") and p.get("asset")} | {SELF})
    old = {}
    if len(sys.argv) > 3 and os.path.isfile(sys.argv[3]):
        try:
            with open(sys.argv[3], encoding="utf-8") as f:
                old = json.load(f)["repos"]
        except (ValueError, KeyError) as e:
            print(f"the previous file is not usable: {e}")

    def one(repo):
        try:
            return repo, latest(repo), None
        except Exception as e:  # any failure: this repository's old entry stays
            return repo, old.get(repo), f"{type(e).__name__}: {e}"

    found, failed = {}, 0
    with ThreadPoolExecutor(6) as pool:
        for repo, rel, err in pool.map(one, repos):
            if err:
                failed += 1
                print(f"{repo}: {err}" + (", the old entry stays" if rel else ""))
            if rel:
                found[repo] = rel
                if (old.get(repo) or {}).get("tag_name") != rel["tag_name"]:
                    print(f"{repo}: {rel['tag_name']}")
            elif not err:
                print(f"{repo}: no release")
    if failed * 3 > len(repos):
        print(f"{failed} of {len(repos)} repositories can't be read: nothing written")
        return 1
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"updated": int(time.time()), "repos": found}, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"{len(found)} of {len(repos)} repositories, {os.path.getsize(target)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
