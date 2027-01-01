#!/usr/bin/env python3
"""New games in mr-finster/miyoo64's latest release, prepared as catalog entries.

    new_ports.py find <releases.json> [seen zips ...]
    new_ports.py add <releases.json> <out folder> <zip> ...

find prints the release's zips that no catalog entry takes (without European versions, the
all-in-one zip and those already seen). add puts them into catalog.json, the README's list and
docs/CATALOG.md's table, and writes to the out folder: body.md (text for the pull request),
title.txt, added.txt (one name a line) and scenarios/ (an emulator install of each game).

The facts come from the game's own miyoo/game.json at the release's tag and from its zip.
A game that doesn't look like the others is left out and named in body.md. Used by
.github/workflows/new-ports.yml; nothing reaches players before the owner merges.
"""

import io
import json
import os
import re
import shlex
import sys
import textwrap
import urllib.request
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPO = "mr-finster/miyoo64"
LEFT_OUT = re.compile(r"PAL-miyoo\.zip$|^Miyoo64-all-")

# game.json has no category. N64 games that have been, or may well be, ported; any other
# title gets GUESS and a warning in the pull request.
GUESS = "Action"
CATEGORIES = {
    "Racing": "1080 Snowboarding, 1080 TenEighty Snowboarding, Beetle Adventure Racing, Cruis'n Exotica, "
              "Cruis'n USA, Cruis'n World, Diddy Kong Racing, Episode I Racer, Excitebike 64, Extreme-G, Extreme-G 2, F-Zero X, "
              "Hot Wheels Turbo Racing, LEGO Racers, Mario Kart 64, Mickey's Speedway USA, Ridge Racer 64, "
              "San Francisco Rush, Rush 2, San Francisco Rush 2049, Snowboard Kids, Snowboard Kids 2, "
              "Star Wars Episode I Racer, Top Gear Rally, Wave Race 64, Wipeout 64",
    "FPS": "Doom 64, Duke Nukem 64, Duke Nukem Zero Hour, GoldenEye 007, Hexen, Perfect Dark, Quake, Quake 64, "
           "Quake II, The World Is Not Enough, Turok, Turok Dinosaur Hunter, Turok 2, Turok 2 Seeds of Evil, "
           "Turok 3, Turok Rage Wars",
    "Platform": "Banjo-Kazooie, Banjo-Tooie, Bomberman 64, Bomberman 64 The Second Attack, Bomberman Hero, "
                "Chameleon Twist, Chameleon Twist 2, Conker's Bad Fur Day, Donkey Kong 64, Earthworm Jim 3D, "
                "Gex 64, Glover, Kirby 64, Mischief Makers, Rayman 2, Rocket Robot on Wheels, "
                "Space Station Silicon Valley, Super Mario 64, Tonic Trouble, Yoshi's Story",
    "Action": "Battletanx, Blast Corps, Body Harvest, Castlevania, Castlevania Legacy of Darkness, Fighters Destiny, "
              "Goemon's Great Adventure, Jet Force Gemini, Killer Instinct Gold, Majora's Mask, Mega Man 64, "
              "Mortal Kombat 4, Mortal Kombat Trilogy, Mystical Ninja Starring Goemon, Ocarina of Time, "
              "Resident Evil 2, Shadow Man, Sin and Punishment, Star Fox 64, Star Wars Rogue Squadron, "
              "Star Wars Shadows of the Empire, Super Smash Bros, Winback",
    "RPG": "Aidyn Chronicles, Hybrid Heaven, Paper Mario, Quest 64",
    "Arcade": "Mario Party, Mario Party 2, Mario Party 3, Pokemon Stadium, Pokemon Stadium 2, Rampage World Tour",
    "Strategy": "Command & Conquer, Ogre Battle 64, StarCraft 64",
    "Simulation": "Aero Fighters Assault, Animal Forest, Dobutsu no Mori, Harvest Moon 64, Pilotwings 64, "
                  "Pokemon Snap",
    "Sports": "International Superstar Soccer 64, International Superstar Soccer 98, Kobe Bryant in NBA Courtside, "
              "Mario Golf, Mario Tennis, NBA Hangtime, NFL Blitz, Tony Hawk's Pro Skater, Tony Hawk's Pro Skater 2, "
              "Wayne Gretzky's 3D Hockey, WCW/nWo Revenge, WWF No Mercy",
    "Puzzle games": "Bust-A-Move 2, Bust-A-Move 99, Dr. Mario 64, Pokemon Puzzle League, Tetris 64, Tetrisphere, "
                    "The New Tetris, Wetrix",
}


def plain(title):
    return re.sub(r"[^a-z0-9]", "", title.lower())


KNOWN = {plain(t): c for c, titles in CATEGORIES.items() for t in titles.split(",")}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "portmanager-miyoo"})
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def write(name, text):
    path = os.path.join(ROOT, name)
    with open(path, encoding="utf-8", newline="") as f:
        crlf = "\r\n" in f.read()
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace("\n", "\r\n") if crlf else text)


def ports():
    return json.loads(read("catalog.json"))["ports"]


def find(release, seen=()):
    taken = [re.compile(p["asset"]) for p in ports() if p["repo"] == REPO and p.get("asset")]
    return [a["name"] for a in release["assets"]
            if re.fullmatch(r"[A-Za-z0-9_.-]+-miyoo\.zip", a["name"]) and not LEFT_OUT.search(a["name"])
            and a["name"] not in seen and not any(t.search(a["name"]) for t in taken)]


class Source:
    """The author's repository at the release's tag"""

    def __init__(self, tag):
        if not re.fullmatch(r"[A-Za-z0-9._-]+", tag):
            raise ValueError(f"odd tag {tag!r}")
        self.raw = f"https://raw.githubusercontent.com/{REPO}/{tag}/"
        dirs = json.loads(get(f"https://api.github.com/repos/{REPO}/contents/?ref={tag}"))
        self.games = {}
        for d in dirs:
            if d["type"] != "dir" or d["name"].startswith((".", "kit-")) or d["name"] == "docs":
                continue
            try:
                g = json.loads(get(self.raw + d["name"] + "/miyoo/game.json"))
                self.games[g["folder"]] = g
            except (OSError, ValueError, KeyError):
                pass  # not a game
        self.readme = get(self.raw + "README.md").decode("utf-8", "replace")

    def beta(self, title):
        # his table can have a longer name: "Star Wars Episode I: Racer", "Rush 2: Extreme Racing USA"
        return any(plain(title) in plain(line.split("|")[1]) and re.search(r"\bBeta\b", line.split("|")[2])
                   for line in self.readme.splitlines() if re.match(r"\|[^|]+\|[^|]+\|", line))


def make(zip_name, data, source, others):
    """(catalog entry, things for the owner to check) from a game's zip and game.json"""
    def need(ok, what):
        if not ok:
            raise ValueError(what)

    z = zipfile.ZipFile(io.BytesIO(data))
    names = z.namelist()
    folders = {n.split("/")[1] for n in names if n.startswith("App/") and n.count("/") > 1}
    need(len(folders) == 1, f"its zip has {len(folders)} folders in App/, not one")
    folder = folders.pop()
    need(re.fullmatch(r"[A-Za-z0-9_-]+", folder), "its folder has an odd name")
    need(f"App/{folder}/launch.sh" in names, "its zip has no launch.sh")
    g = source.games.get(folder)
    need(g, f"no miyoo/game.json names the folder {folder}")
    pictures = [n for n in names if re.fullmatch(r"Roms/PORTS/Imgs/[^/]+\.png", n)]
    need(len(pictures) == 1, f"its zip has {len(pictures)} pictures for the Ports list, not one")
    name = pictures[0].split("/")[-1][:-4]  # the picture is found by the shortcut's name
    need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .,'&!+-]{0,60}", name), "its name has odd characters")
    rom = g["rom"]
    need(re.fullmatch(r"[0-9a-f]{40}", rom["sha1"]), "game.json has no SHA-1 of the ROM")
    need(isinstance(rom["size"], int) and rom["size"] % (1 << 20) == 0, "game.json has an odd ROM size")
    need(re.fullmatch(r"[A-Za-z0-9 .,:'&!()+-]+", rom["name"]), "game.json has an odd ROM name")
    need(re.fullmatch(r"[a-z0-9]+", g["id"]) and re.fullmatch(r"[A-Za-z0-9_]+", g["exe"]), "game.json has an odd id")
    need(f"App/{folder}/{g['exe']}" in names, f"its zip has no program {g['exe']}")

    check = []
    category = KNOWN.get(plain(name))
    if not category:
        category = GUESS
        check.append(f"**category**: {GUESS} is only a guess")

    d, app = folder, None
    if any(p["name"].lower() == name.lower() or p["dir"].split("/")[-1].lower() == folder.lower() for p in others):
        # a second port of a game in the list, as Mario Kart 64: its own name and folder
        app, d, name = folder, folder + "-mrfinster", name + " (mr-finster)"
        check.append("another port of this game is already in the list, so this one has its own name and folder")

    # most of his games copy a ROM that isn't in .z64 order to data/<something>.z64, a name that
    # is in the program; the copy makes rom.z64 unnecessary, and it stays out of backups
    made = sorted({m.decode() for m in re.findall(rb"\0(data/[a-z0-9_]+\.z64)\0", z.read(f"App/{folder}/{g['exe']}"))})
    if not made:
        check.append("**files the game makes from the ROM**: its program names no copy of the ROM in `data/`. If it makes "
                     "other files there, add them to `nobackup` (and to `data.built` when it then runs without `rom.z64`)")

    e = {"id": "miyoo64-" + folder.lower(), "name": name, "category": category}
    if source.beta(g["title"]):
        e["status"] = "prerelease"
    e.update({"repo": REPO, "asset": "^" + zip_name.replace(".", "\\.") + "$", "layout": "app-to-ports"})
    if app:
        e["app"] = app
    e.update({"skip": ["Emus/", "Apps/", "Roms/*(*)/"], "dir": "Roms/PORTS/Games/" + d, "backup": ["data/"]})
    if made:
        e["nobackup"] = made
    e["data"] = {"rom": {"system": "n64", "name": rom["name"], "formats": ["z64", "v64", "n64"], "dest": "rom.z64",
                         "sha1": rom["sha1"], "size": rom["size"]}}
    if made:
        e["data"]["built"] = made
    e["get"] = (f"{rom['name']} dump as rom.z64 (SHA-1: {rom['sha1']}, {rom['size'] >> 20} MB). Save as "
                f"Roms/PORTS/Games/{d}/rom.z64. Any .z64, .v64 or .n64 dump works.")
    e["shortcut"] = {"GameDataFile": "rom.z64", "run": "launch.sh"}
    need(all(e["id"] != p["id"] for p in others), f"the id {e['id']} is taken")
    return e, check


def add_to_catalog(e):
    """Among miyoo64's entries by id, the rest of the file's text untouched"""
    t = read("catalog.json")
    text = json.dumps(dict(e, nobackup="@NOB@") if "nobackup" in e else e, indent=2, ensure_ascii=False)
    text = text.replace('"@NOB@"', json.dumps(e.get("nobackup")))
    text = textwrap.indent(text, "    ")
    at = None
    for m in re.finditer(r'^    \{\n      "id": "(miyoo64-[^"]+)"', t, re.M):
        if m.group(1) > e["id"]:
            at = m.start()
            break
        at = t.index("\n    }", m.end()) + len("\n    }")
        at += 2 if t[at] == "," else 0
    if t[at - 1] == "\n":
        t = t[:at] + text + ",\n" + t[at:]
    else:  # after the file's last entry
        t = t[:at] + ",\n" + text + t[at:]
    json.loads(t)
    write("catalog.json", t)


def add_to_docs(e):
    t = read("README.md")
    a = t.index("\nRacing: ", t.index("## Ports")) + 1
    b = t.index("\n\n", a)
    groups = " ".join(t[a:b].split()).rstrip(".").split(" · ")
    for i, group in enumerate(groups):
        if group.startswith(e["category"] + ": "):
            groups[i] += ", " + e["name"]
            break
    else:
        groups.append(e["category"] + ": " + e["name"])
    lines = textwrap.fill(" · ".join(groups) + ".", 100, break_long_words=False, break_on_hyphens=False)
    write("README.md", t[:a] + lines + t[b:])

    t = read("docs/CATALOG.md")
    t, n = re.subn(r"^(\| " + re.escape(e["category"]) + r" \| .*?) \|$", lambda m: m.group(1) + ", " + e["name"] + " |",
                   t, count=1, flags=re.M)
    if n:
        write("docs/CATALOG.md", t)


def scenario(e, exe):
    d, short = e["dir"], f"Roms/PORTS/Shortcuts/{e['category']}/{e['name']}.port"
    game_name = shlex.quote(f'GameName="{e["name"]}"')
    return f"""# New game: {e['name']} installs from the list, with our shortcut and its picture, nothing outside the Ports folders
press 1 X        # all ports, A-Z
goto 2 "{e['name']}"
press 3 A        # details
press 4 A        # check
press 5 A        # install
press 6 A        # yes
press 7 B        # result
press 8 B        # details: ROM missing
press 9 B        # all ports
press 10 B       # exit
timeout 600
shots every:1
min_frames 5
assert_exists "{d}/{exe}"
assert_exists "{d}/launch.sh"
assert_exists "{d}/.pm_version"
assert_contains "{short}" 'GameDir="{d.split('/')[-1]}"'
assert_contains "{short}" {game_name}
assert_not_contains "{short}" /App/
assert_exists "Roms/PORTS/Imgs/{e['name']}.png"
assert_not_exists "App/{e.get('app') or d.split('/')[-1]}"
assert_not_exists Emus
assert_not_exists Apps
"""


def add(release, out, zips):
    os.makedirs(os.path.join(out, "scenarios"), exist_ok=True)
    source = Source(release["tag_name"])
    urls = {a["name"]: a["browser_download_url"] for a in release["assets"]}
    added, failed, rows, checks = [], [], [], []
    for name in zips:
        try:
            e, check = make(name, get(urls[name]), source, ports())
            exe = source.games[e.get("app") or e["dir"].split("/")[-1]]["exe"]
        except (ValueError, KeyError, OSError, zipfile.BadZipFile) as err:
            why = f"game.json has no {err}" if isinstance(err, KeyError) else str(err)
            failed.append(f"- `{name}`: {why}")
            continue
        add_to_catalog(e)
        add_to_docs(e)
        with open(os.path.join(out, "scenarios", "new_" + e["id"].split("-", 1)[1] + ".scn"), "w", newline="\n") as f:
            f.write(scenario(e, exe))
        added.append(e["name"])
        rom = e["data"]["rom"]
        rows.append(f"| {e['name']} | {e['category']} | {'Beta' if e.get('status') else ''} | {rom['name']} `{rom['sha1']}` |")
        checks += [f"- {e['name']}: {c}" for c in check]

    tag = release["tag_name"]
    body = [f"miyoo64 [{tag}](https://github.com/{REPO}/releases/tag/{tag}) has games that aren't in the catalog.", ""]
    if added:
        body += ["| Game | Category | Status | ROM |", "|---|---|---|---|"] + rows + [""]
        body += ["**Merge**: every player sees them after pressing Y. **Close**: they won't be offered again.", ""]
        body += ["### To check", ""] + checks
        body += ["- the category, in `catalog.json`, `README.md` and `docs/CATALOG.md`",
                 "- the ROM's version in `get`, when the game has more than one",
                 "- the games themselves: nothing here has been run on a console", ""]
    if failed:
        body += ["### Not prepared, add by hand if wanted", ""] + failed + [""]
    title = "New in miyoo64: " + (", ".join(added) if added else ", ".join(z[:-len("-miyoo.zip")] for z in zips))
    body.append("<!-- zips: " + " ".join(zips) + " -->")
    for name, text in (("body.md", "\n".join(body)), ("title.txt", title), ("added.txt", "\n".join(added))):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n" if text else "")
    print("\n".join(body))


def main():
    with open(sys.argv[2], encoding="utf-8") as f:
        release = json.load(f)["repos"][REPO]
    if sys.argv[1] == "find":
        print("\n".join(find(release, sys.argv[3:])))
    elif sys.argv[1] == "add":
        new = find(release)
        zips = [z for z in sys.argv[4:] if z in new]
        if not zips:
            raise SystemExit("none of these is a new game in the latest release")
        add(release, sys.argv[3], zips)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
