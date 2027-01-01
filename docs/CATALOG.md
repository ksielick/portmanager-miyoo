# Port Manager: catalog format and notes

Technical notes for `catalog.json` and how ports fit into Onion. For players: `../README.md`.
Plan: `PLAN.md`; decisions, findings and the state of the owner's card: `NOTES.md`.

## Rules

- **Everything goes to Onion's Ports list**: game in `Roms/PORTS/Games/<dir>/`, shortcut in
  `Roms/PORTS/Shortcuts/<Category>/<Name>.port`, picture in `Roms/PORTS/Imgs/<Name>.png`.
  Nothing in `App/`, even for ports whose own zips install there (miyoo64).
- **Copyrighted files (ROMs, game data) are never downloaded or hosted**: the player copies
  them; every entry says where to get them legally and where they go (`get`).
- Files the player added, changed or created (data, saves, settings) are never overwritten or
  deleted; replaced files are backed up first.
- **Only clean ports** (owner, 2026-10-19):
  - open source, with the source on GitHub (not only release zips);
  - native, with no Java emulation (FreeJ2ME) or other emulation or compatibility layer; an open
    rebuild of the game's own engine is fine (Risk of Rain on Butterscotch: owner, 2026-12-27);
  - preparing the player's own game files on a PC is fine (Zuma Deluxe's `Launcher.py`
    packs them and converts the music): Port Manager never installs game data anyway, and
    `get` describes the step. The port's program itself must come from a release Port
    Manager can install.
  Apps are out anyway (first rule).

## catalog.json

`catalog.schema.json` is the format as a JSON Schema (draft 7): allowed fields, categories,
layouts and statuses, and paths that stay inside the game folder. CI (`catalog.yml`) checks
`catalog.json` against it, plus unique ids and asset regexes that compile. Every device
fetches `catalog.json` from `main`, so a wrong field would reach every player.

`catalog.local.json` (git-ignored): entries for this card only, e.g. ports from private repos.
`src/build.sh` copies it from the repo root to `App/PortManager/` next to `catalog.json`.
Port Manager reads it after the catalog every time, and a local entry with the same `id`
replaces the catalog's. The catalog fetched from GitHub never touches it, and neither does
self-update. Same format and schema.

`sources`: other catalogs entries were checked against, by hand; Port Manager doesn't read it.
[MiyooMini-Ports][mmp] (MIT, 66 entries,
2026-10-17) already lists Miyoo Mini ports by their authors' `/releases` pages, with `name`,
`categories`, `status` (playable/experimental/prerelease/source-only), `assets` (free/owned),
`porter`, `image`, `notes`. It has no install data, so our entries add it, matched by repo.
Of its 66 entries ~55 have a release; asset formats vary (zip, 7z, tar, tar.gz, ipk) and many
releases carry builds for other systems (spruce, Allium, PortMaster), so each entry names its
asset by a regex.

`ports[]`:

| field | meaning |
|---|---|
| `id` | unique, lowercase |
| `name` | display name = shortcut and picture file name |
| `category` | Shortcuts subfolder (see below) |
| `status` | optional: `playable`, `experimental` (runs, but rough) or `prerelease` (the author calls it a test version); the last two are shown on the game's page, all three in its details |
| `repo` | `owner/name` on GitHub; the latest release is used; the owner is shown as the port's author |
| `asset` | regex for the release file; `null` = no releases yet |
| `layout` | `sdcard-root`: the zip mirrors the card (`Roms/PORTS/...`); its shortcuts go to `category` (a `.notfound` one as `.port`, unless the zip has the `.port` too); `app-to-ports`: the zip has `App/<dir>/` (miyoo64), which goes to `Roms/PORTS/Games/<dir>/`, and its `App`-pointing shortcut is replaced by our own; a zip with no shortcut at all (OpenSWOS) gets one named after `name` in `category`, made from `shortcut`, and `App/<dir>/icon.png` as its picture (from v1.2.12) |
| `app` | optional, `app-to-ports` only: the zip's folder under `App/` when it isn't `dir`'s last part. For a second port of a game already in the catalog (miyoo64's Mario Kart 64 next to cacuracaptors'): its own `dir`, and the shortcut, picture and `GameName` go by `name`, so neither port touches the other's |
| `skip` | zip paths not installed (e.g. miyoo64's MinUI folders) |
| `dir` | the game folder on the card |
| `backup` | folders or files in `dir` copied into the backup before an update (saves, settings) |
| `nobackup` | files in those folders left out of a backup: what the game rebuilds from the ROM (miyoo64's packs, 11-53 MB each). `*.log` and `*.rejected` are always left out. |
| `data` | what the player supplies: `required`, `required_any`, `optional`, `forbidden` (paths in `dir`, case-insensitive, `*` allowed), `rom`, `disc`. Everything named in `required`, `required_any`, `optional`, `built` and `backup` is game data: "remove, keep data" never deletes it (since v1.2.5 also `optional`: list there what the game makes or unpacks on the card, e.g. OpenLara's `FMV/` and `savegame.dat`) |
| `shortcut` | for `app-to-ports`: `GameDataFile` and the script to run (`run` is required when the zip has no shortcut) |
| `get` | instructions for the player |

## Onion's Ports list (checked in OnionUI/Onion and OnionUI/Ports-Collection, 2026-10-17)

- The list is `Roms/PORTS/Shortcuts` (`Emu/PORTS/config.json`: extensions `port|miyoocmd`,
  pictures from `Roms/PORTS/Imgs`). **Subfolders are categories** in the menu.
- Onion's "Import ports" (`Emu/PORTS/import.sh`) checks each shortcut: `GameDataFile` (or
  `GameExecutable`) found within 2 levels of `Roms/PORTS/Games/<GameDir>` → `.port` (shown),
  else `.notfound` (hidden). A shortcut with a real data file as `GameDataFile` therefore
  shows up only once the player has copied the data. Several of today's ports name their own
  binary there (Hexen II, Tomb Raider, SkiFree, Mario Kart 64), so they always show.
- Onion's Ports Collection uses these category folders: Action, Arcade, FPS, Platform,
  Puzzle games, Racing, Reflex, and series folders like `FPS - Doom Collection (PrBoom)`.
  MiyooMini-Ports also has rpg, shooter, simulation, engine, app.

Categories (Onion's names, plus RPG; confirmed by the owner 2026-10-17; Sports added 2026-11-23):

| Category | Games |
|---|---|
| Racing | Mario Kart 64, Mario Kart 64 (mr-finster), Diddy Kong Racing, F-Zero X, Wave Race 64, Cruis'n USA, Episode I Racer, Rush 2, San Francisco Rush |
| FPS | Quake, Quake II, Doom 64, GoldenEye 007, Perfect Dark, Hexen II |
| Platform | Super Mario 64, Banjo-Kazooie, Kirby 64, Yoshi's Story, Tomb Raider, Cave Story (NXEngine), Prehistorik (1991), Spelunky Classic, Mr. Rescue |
| Action | Ocarina of Time, Zelda - Ocarina of Time (cacuracaptors), Majora's Mask, Mega Man 64, Star Fox 64, Super Smash Bros., Risk of Rain, C-Dogs, OpenTyrian |
| RPG | Fallout, Fallout 2, Paper Mario, Quest 64, Mines of Moria, Monk Tower |
| Arcade | 3D Pinball Space Cadet, Mario Party 3, SkiFree, Tennis Vs Zombies, Pokemon Stadium |
| Strategy | Plants vs. Zombies, StarCraft 64 |
| Simulation | Harvest Moon 64 (added with the owner's OK, 2026-10-20), Pilotwings 64, Pokemon Snap |
| Sports | Sensible World of Soccer (OpenSWOS; the category added with the owner's OK, 2026-11-23) |
| Puzzle games | Frozen Bubble, Panel Attack, Wizznic, Dinothawr, Zuma Deluxe, Dr. Mario 64, The New Tetris |
| Reflex | Hocoslamfy |

### Onion's Ports Collection (OnionUI/Ports-Collection, 2026-10-22)

- One release (v1.1.0, 2024-04) with one `.7z` per port in Onion's card layout
  (`Roms/PORTS/Games|Shortcuts|Imgs|Manuals`): `layout: sdcard-root`, `asset: ^<Name>\.7z$`,
  names exactly as Onion's (shortcut and picture file names), Onion's categories.
  `Manuals/` (PDFs) isn't installed (outside the Ports folders). Shortcuts are `.notfound`
  only, so they go in as `.port`.
- Same game folders as Onion's Package Manager, so a copy installed from there shows as
  installed, version unknown; installing over it keeps the player's files (`data.optional`).
- `launch_standalone.sh` runs a port with `HOME=<game folder>`: its saves are in there
  (`.config/`, `.hocoslamfy/`, Wizznic's `highscores/`, `settings.ini`). `launch_retroarch.sh`
  ports (Cave Story's `nxengine`, `dinothawr` cores, shipped with Onion's RetroArch) save in
  RetroArch's folders; Onion keeps per-game settings in `.game_config/`.
- First batch (owner, 2026-10-22): free, complete games with open engines. Left out for now:
  PyGame ports (need Python), and ports needing the player's game data (Doom, Duke, Quake,
  Diablo, Blood...): their required files to be taken from the owner's console.

## New miyoo64 games: a pull request by itself (2026-12-27)

`releases-index.yml` looks several times a day for zips in mr-finster/miyoo64's latest release that no
entry's `asset` takes (European versions and `Miyoo64-all` aside) and starts `new-ports.yml`. That
runs `tools/new_ports.py`, installs each new game in the emulator, runs the usual scenarios with the
new catalog, and opens a pull request. **Merging it publishes the games** (every device reads
`main`); closing it means they aren't offered again. One pull request is open at a time.

- From the author's `miyoo/game.json` and the zip: name, folder, ROM, SHA-1, size, and the copy of the
  ROM the game keeps (`built`, `nobackup`), found as `data/<x>.z64` in its program. Beta comes from
  the README's table.
- The category isn't in his files: a table of N64 titles in `new_ports.py`, else a guess that the
  pull request points out.
- A game that isn't laid out like the others is named in the pull request (or in an issue, when there
  is no other), not added.
- By hand: Actions > New games > Run workflow, with the zips' names.

## miyoo64 outside App/ (checked in its sources, 2026-10-17)

miyoo64's `launch.sh` starts with `cd "$(dirname "$0")"` and the games find `data/` next to
their executable (`/proc/self/exe`; `App/<Game>/data` is only the fallback when that fails),
so a game folder can move to `Roms/PORTS/Games/<dir>/` as it is, saves included. Its own
shortcuts (`forward.sh`) hard-code `/mnt/SDCARD/App/<dir>`, so we write ours:
`GameDir="<dir>"`, `GameDataFile="rom.z64"`, then `exec sh .../launch.sh`. Its
`app_config.json` is harmless outside `App/`. Done on the owner's Miyoo on 2026-10-17
(the owner's `update_miyoo64.sh` script); categories applied there too (`docs/NOTES.md`).

[mmp]: https://github.com/Producdevity/MiyooMini-Ports
