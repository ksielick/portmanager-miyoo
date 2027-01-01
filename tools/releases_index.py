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

A repository with several ports (miyoo64) releases them all together, changed or not. Each of
its files the catalog uses gets two more fields, when there is something to say:
  same   earlier releases that had this very file (SHA-256): no update for who has one of those
  notes  [[tag, text], ...], newest first: what CHANGELOG.md says about that game, only for the
         releases that changed its file
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

SELF = "ksielick/portmanager-miyoo"
API = "https://api.github.com/repos/"
RELEASE = ("tag_name", "name", "prerelease", "published_at", "body")
ASSET = ("name", "size", "digest", "url", "browser_download_url")


NOTES_TAGS, NOTES_SIZE, BULLET_SIZE = 5, 4000, 600  # kept for each file; the longest bullet


def get(path, base=API, parse=json.load):
    """The parsed answer, or None when GitHub says there is none (404)."""
    req = urllib.request.Request(base + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "portmanager-miyoo"})
    if base == API and os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return parse(r)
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


def bullets(changelog):
    """{tag: [(heading, bullet), ...]} from "## 1.7.0 (...)" sections; one release may have several"""
    out, tag, title, heading = {}, None, "", ""
    for line in changelog.splitlines():
        m = re.match(r"## v?(\d+(?:\.\d+)+)\b(.*)", line)
        if m:
            tag, title, heading = m.group(1), m.group(2), ""
            out.setdefault(tag, [])
        elif line.startswith("## "):
            tag = None
        elif not tag:
            continue
        elif line.startswith("#"):
            heading = line
        elif line.startswith("- "):
            out[tag].append([heading or title, line[2:].strip()])
        elif line.startswith("  ") and out[tag] and out[tag][-1][1]:
            out[tag][-1][1] += " " + line.strip()
        elif out[tag] and line.strip():
            out[tag].append(["", ""])  # a paragraph between the bullets ends the last one
    return out


def others(changelog):
    """Games the changelog announces ("- New: Rush 2: Extreme Racing USA (USA ROM), ..."), in the catalog or not"""
    return [m.group(1) for m in re.finditer(r"^- New: ([^(\n]+?)(?:: [^(\n]*)? \(", changelog, re.M)]


def about(game, games, heading, text):
    """2: the bullet is about this game, 1: about all of them, 0: about others"""
    for g in games:  # "Episode I: Racer" is "Episode I Racer", so that its colon doesn't end the lead
        text = re.sub(re.escape(g).replace("\\ ", ":?\\ "), lambda _: g, text)

    def named(where, version=""):
        return [g for g in games if re.search(r"(?<![A-Za-z])" + re.escape(g) + r"(?! PAL)(?![A-Za-z])" + version, where)]

    lead = re.split(r": |(?<=\d)\. |\)\. ", re.sub(r"^New: ", "", text), maxsplit=1)[0]
    if re.match(r"(For people who build|Not in this repository)", lead):
        return 0
    # "Paper Mario PAL 1.0.1" isn't about the American game, "Paper Mario 1.1.12, and its European (PAL) version" is
    pal = re.search(r"\bPAL\b|\bEuropean\b", lead)
    here = named(lead, r" \d+\.\d+" if pal else "")
    if "other than" in lead:
        return 0 if game in here else 1
    if game in here or game in named(text, r" \d+\.\d+\.\d+"):
        return 2
    if here or pal or text.startswith("New: "):
        return 0
    if re.match(r"(Every|Each|All)\b[^:.]*\bgames?\b", lead):
        return 1
    # no game in the lead: the heading's, else those the text names, else everyone's
    under = named(heading)
    if under:
        return 2 if game in under else 0
    return 1 if game in (named(text) or [game]) else 0


def plain(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "").replace("**", "")
    if len(text) > BULLET_SIZE:  # whole sentences, for a 640x480 screen
        cut = text[:BULLET_SIZE]
        end = max(m.end() for m in re.finditer(r"[^\d][.!?)](?= [A-Z])|^", cut))
        text = (cut[:end] if end > BULLET_SIZE // 3 else cut.rsplit(" ", 1)[0]) + " (...)"
    return text


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def per_game(repo, rel, names):
    """Adds `same` and `notes` to the files in names ({file: the game's name})"""
    if not any(a["digest"] for a in rel["assets"] if a["name"] in names):
        return
    history = [r for r in get(repo + "/releases?per_page=30") or [] if not r["draft"] and not r["prerelease"]]
    tags = [r["tag_name"] for r in history]
    if rel["tag_name"] not in tags:
        return
    history = history[tags.index(rel["tag_name"]):]
    text = get(f"{repo}/HEAD/CHANGELOG.md", "https://raw.githubusercontent.com/",
               lambda r: r.read().decode("utf-8", "replace"))
    log = bullets(text or "")
    # as the changelog has them: "Mario Kart 64", "GoldenEye" and "GoldenEye 007"
    short = {f: re.sub(r" \(.*\)$| 007$", "", n) for f, n in names.items()}
    games = list(dict.fromkeys(list(short.values()) + others(text or "")))
    for a in rel["assets"]:
        game = short.get(a["name"])
        if not game or not a["digest"]:
            continue
        files = [(r["tag_name"], r["published_at"], next((x for x in r["assets"] if x["name"] == a["name"]), None))
                 for r in history]
        # a file put into its release later: who has that release may have the one before it
        same = [t for t, out, x in files[1:] if x and x["digest"] == a["digest"]
                and (when(x["created_at"]) - when(out)).total_seconds() < 600]
        if same:
            a["same"] = same
        notes, size = [], 0
        for (tag, _, x), (_, _, before) in zip(files, files[1:] + [(None, None, None)]):
            if not x or len(notes) == NOTES_TAGS:
                break
            if before and before["digest"] == x["digest"]:
                continue
            ranked = sorted(((about(game, games, h, b), i, b)
                             for i, (h, b) in enumerate(log.get(tag.lstrip("v"), [])) if b), key=lambda r: (-r[0], r[1]))
            entry = "\n".join("- " + plain(b) for rank, _, b in ranked if rank)
            if not entry:
                continue
            if size + len(entry) > NOTES_SIZE:
                if notes:
                    break
                entry = entry[:NOTES_SIZE].rsplit("\n- ", 1)[0]
            size += len(entry)
            notes.append([tag, entry])
        if notes:
            a["notes"] = notes


def main():
    catalog, target = sys.argv[1:3]
    with open(catalog, encoding="utf-8") as f:
        ports = [p for p in json.load(f)["ports"] if p.get("repo") and p.get("asset")]
    repos = sorted({p["repo"] for p in ports} | {SELF})
    old = {}
    if len(sys.argv) > 3 and os.path.isfile(sys.argv[3]):
        try:
            with open(sys.argv[3], encoding="utf-8") as f:
                old = json.load(f)["repos"]
        except (ValueError, KeyError) as e:
            print(f"the previous file is not usable: {e}")

    def one(repo):
        try:
            rel = latest(repo)
            mine = [p for p in ports if p["repo"] == repo]
            if rel and len(mine) > 1:
                per_game(repo, rel, {a["name"]: p["name"] for a in rel["assets"] for p in mine
                                     if re.search(p["asset"], a["name"])})
            return repo, rel, None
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
