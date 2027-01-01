# Notes: decisions, findings, the card's state

Newest first within each section. Plan: `PLAN.md`; catalog format: `CATALOG.md`.

## Handoff

The agent that ends a session rewrites this section (rules: the `handheld-ports` skill,
"Working alongside the other agent").

- Updated: 2027-01-01, claude (miyoo64 1.8.0: six new games, pull request #2)
- Branch: `main`
- In progress: nothing; v1.2.16 is the latest release and works on the console (owner, 2026-12-27)
- Uncommitted files left in the working tree: none
- Review wanted: nothing
- Next step: try the six games of 1.8.0 on the console (only installed in the emulator so far)

## miyoo64 1.8.0: the first real pull request (2027-01-01)

- The automation worked: 1.8.0 came out at 11:24 UTC, pull request #2 with Cruis'n USA, Pokemon Stadium,
  Episode I Racer, Rush 2, San Francisco Rush and StarCraft 64 was there at 11:51. What it got wrong, fixed:
  - "installing each new game: failed": the scenarios' names came after the options and argparse refused them,
    so nothing had run. All six install.
  - Episode I Racer was "Action", and three games lacked Beta: the author's table has longer names
    ("Star Wars Episode I: Racer", "Rush 2: Extreme Racing USA").
  - The name stays "Episode I Racer": the zip's picture has it, and Onion finds a picture by the name.
- Notes per game: every game also got the other games' "New: ..." bullets, and bullets for "<game>, and its
  European (PAL) version" were lost. Now games the changelog announces count as known names, and a bullet
  without a game in its lead goes only to those its text names.
- GitHub runs the schedule (:07, :37) only every 4 to 8 hours, so the texts no longer say "half hour".
- alondero has AeroGauge and Automobili Lamborghini in his own repos; not in the catalog.

## Updates and notes per game (2026-12-27, for v1.2.16)

- Owner: mr-finster's notes cover every game even when one was updated. The files say what changed:
  an unchanged game's zip is byte for byte the same in the next release (1.6.0 -> 1.6.1: 3 of 23
  changed; 1.5.1 -> 1.6.0: 5 of 21). 1.7.0 and 1.5.0 changed all of them.
- `tools/releases_index.py` adds to each file of a repo with several ports (now only miyoo64):
  - `same`: earlier releases with the same digest. A file put into a release over 10 minutes after
    it came out doesn't count: whoever has that release may have the file before it (1.6.1
    Majora's Mask, 1.4.8 five games).
  - `notes`: `[[tag, text], ...]`, from the `CHANGELOG.md` on the author's main branch, only for
    releases that changed the file; at most 5 releases, 4000 characters, 600 for a bullet. A bullet
    counts by the games named before its first colon or full stop, or by "<game> 1.2.3" anywhere;
    "Every game" and bullets that name none go to all; PAL ones to none. No changelog or another
    format: no `notes`, and Port Manager shows the release's own as before.
  - The list grew from 83 to 140 KB. v1.2.15 ignores the new fields.
- Port Manager (`has_update()`, `port_notes()`): the installed file's digest is the second line of
  `.pm_version` (older versions read the first line only; `.miyoo64_version` stays one line, for
  miyoo64's own updater). Digests known: they decide. Not known: the version, then `same`. Without the
  list (GitHub's API) there is no `same`, so an old install can get an update that changes nothing.
- Emulator: `same_file`, `same_file_digest`, `new_file_same_release`, `notes_one_game`.

## New miyoo64 games come as a pull request (2026-12-27, workflows only)

- Owner: yes, with his approval. How it works: `docs/CATALOG.md`. Dr. Mario 64 had been out for three
  weeks before it was added by hand.
- `tools/new_ports.py` checked against the 24 hand-made entries: names, folders, ids, assets, categories,
  ROMs and `built` agree, except where an entry has hand-written facts: older games' packs
  (`nobackup`), Doom 64's converted files, wording of `get`, "Super Smash Bros.". For the games with
  other files than `data/<x>.z64` the pull request asks to check.
- Simulated with six games taken out of a copy of the catalog: all found again, put back in the same
  places, installed in the emulator.
- The job that handles the author's files has a read-only token; another one opens the pull request.
  That needs the repository setting "Allow GitHub Actions to create and approve pull requests";
  without it an issue with a link to open the pull request comes instead.
- Emulator: `goto <frame> "<name>"` in a scenario presses Down to that port, however many come before it;
  frames after it are written as if it were one press. Nine scenarios use it, so a new entry no longer
  breaks them.

## The release list: one download instead of an API request per repo (2026-12-27, for v1.2.15)

- Owner saw "GitHub's limit of 60 checks an hour is used up". GitHub counts requests without a token
  by public address, so everything at home shares them; a check of his 31 ports takes 16. That time
  emulator runs on the PC had used them up.
- `.github/workflows/releases-index.yml` (cron at :07 and :37, on a change of `catalog.json`, after
  our Release workflow) runs `tools/releases_index.py` with the workflow's token and force-pushes
  `releases.json` as the only commit of the `releases-index` branch. 25 repos, 83 KB, 2 s.
  - It is written each time, changed or not: `updated` tells Port Manager that the list is alive.
  - A repo that can't be read keeps its old entry; over a third failing publishes nothing.
  - GitHub turns schedules off after 60 days without activity in a repo; the last step enables the
    workflow again each time, which starts that count anew.
- Port Manager (`get_releases()` in `src/pm.c`): list first; the API for repos that aren't in it
  (private ones from `catalog.local.json`), or for all when the list is missing or over 24 h old.
  With no API requests left an old list is used anyway. One download serves a whole check (kept 60 s).
  - Only files under `https://github.com/<repo>/releases/download/` are taken from the list.
  - A download that fails or has the wrong checksum: the API is asked once, and if its file differs,
    the install starts again (`release_changed()`), for authors who replace a release's file.
  - Requests with a token no longer count against the 60 (they have their own limit).
  - "Older release" on a game's page still asks the API, one request.
- Emulator: `release_list*.scn` (6). The `curl` stub serves the scenario's own list and can say that the
  limit is used up; `{now}` in a `file` directive is the time. All 64 scenarios (50 in the repo) pass on
  the PC, with the real list and without any.
- v1.2.14 stayed published: its zip had a download we can't account for, so its number wasn't reused.

## miyoo64 1.7.0: nine new games; Zuma Deluxe and PvZ entries (2026-12-27, catalog only)

- mr-finster/miyoo64 1.7.0 (2026-12-27) has 24 US games. New in the catalog: Doom 64, Kirby 64,
  Mario Party 3, Mega Man 64, Pokemon Snap, Quest 64, Wave Race 64, Yoshi's Story, and Dr. Mario 64
  (out since 1.6.0, 2026-12-04). Same zip layout, so `app-to-ports` and the same `skip`.
  ROM hashes and sizes from each game's `miyoo/game.json` at the tag. `prerelease`: the author
  calls all nine Beta.
- `built` / `nobackup`: `data/<drm|k64|mp3|mm64|snap|q64|wr64|ys>.z64`, the copy a game makes when
  the ROM isn't `rom.z64`. Doom 64 converts the ROM into `data/doom64.wad|wmd|wsd|wdd` and
  `data/data.ok` instead.
- Yoshi's Story: the zip is `YoshiStory-miyoo.zip`, the folder `YoshisStory`.
- The six European (PAL) zips are still left out, as before.
- Zuma Deluxe has releases now (v1.0.1, 2026-10-30): `asset` set. The zip's stray
  `Imgs/cover.png` is skipped. The game packs the PC folders itself on first launch, so `get`
  no longer needs the PC converter. Status stays `experimental`: not tried on the console.
- Plants vs. Zombies: 1.2.0 (2026-11-23) renamed its zip to `PvZ_MiyooMiniPlus.zip` (no version),
  so Port Manager found "no matching file" since then. The pattern takes both names and leaves
  out 1.2.1's `PVZ.hotfix-binary.zip` (the full zip has the same binary, SHA-256 compared).
- All entries' patterns checked against the latest releases: one match each.
- The A-Z list has 52 entries: nine scenarios that walk it got new steps (F-Zero X 8, Frozen Bubble
  11, Hocoslamfy 15, Majora's Mask 17, Mario Kart 64 (mr-finster) 19, Panel Attack 27, Sensible
  World of Soccer 38, Zuma Deluxe 51).
- Emulator, on this PC in WSL1: all 44 scenarios pass, and so do 14 throwaway ones that install
  each new game, Zuma and PvZ. **The emulator does run locally**: Windows' `EMU=1 src/build.sh`,
  then `miyoo-emu.py run` in WSL with `--qemu` naming a wrapper for `qemu-arm -B 0x100000000`.
  - Work on a copy with LF line endings, on WSL's own disk.
  - `test_sd`'s `7z` calls itself forever when there is no `/usr/bin/7z`.
  - Without a token, GitHub's 60 requests an hour run out halfway through the full set.
    The console shares the home's public address, so this also blocks its own update check for up
    to an hour (happened 2026-12-27): run the set from saved API answers.
- Not run on the console yet.

### New ports by the catalog's authors (GitHub search, 2026-12-27)

- Added on the owner's word, all `sdcard-root`:
  - Spelunky Classic (snyderman3000/spelunky-onionOS, GPL-3.0; dbeef's Spelunky-PSP): free and
    complete, saves nothing (no file writes in Spelunky-PSP), so no `backup`.
  - Mr. Rescue (snyderman3000/mrrescue-mm-, MIT/zlib, LÖVE): free and complete, saves in `data/`.
  - Risk of Rain (Fnava1/risk-of-rain-miyoo, MIT, on Butterscotch, AGPL-3.0): an open rebuild of the
    GameMaker runtime. The owner accepts that as native (rule in `CATALOG.md`). Needs the player's
    `data.win` (or `Risk of Rain.exe`, from which it takes `data.win`) and the `.ogg` music. Saves:
    `Save.ini`, `Prefs.ini`, `autosave.state`. Its `launch.sh` clocks the Mini Plus at 1800 MHz while
    it runs and puts 1200 MHz back on exit.
- Don't fit: Gravity Circuit (snyderman3000, no source in the repo), PeggleMini (Fnava1: no licence,
  .NET runtime, assets from another repo's release), ZenoniaMini (Fnava1: no licence, wrapper around
  the Android game), Space Shooter (snyderman3000: an `App/` test project).
- Nothing new from cacuracaptors, sakya, mxmgorin, mehdisadeghi, gutospinelli.

## OpenSWOS v0.4.0 renamed its zip (2026-11-28, catalog)

- sakya/OpenSWOS v0.4.0 (2026-11-25) ships `OpenSWOS_0.4.0.zip` (32.4 MB) instead of
  `OpenSWOS_miyoo_<ver>.zip`: "the release has no matching file" (found by the emulator's
  `install_app_no_shortcut`). Same layout inside (only `App/OpenSWOS/`, same `launch.sh`).
  The pattern is now `^OpenSWOS_(miyoo_)?[0-9][0-9.]*\.zip$` (POSIX ERE, as `regcomp`):
  both names, not a future `OpenSWOS_<platform>_<ver>.zip`.

## A missing-data check in our shortcuts (2026-11-28, for v1.2.13)

- The owner started Sensible World of Soccer from Onion's Ports list: it flashed and went
  back to the menu. `conf/.swos/SWOS.log` ended with `[assets] no game data ... run OpenSWOS
  Setup` (no `assets/` on the card); Port Manager's page said "files missing", but the
  player starts games from Onion, where nothing said so.
- The shortcuts Port Manager writes (`shortcut_from()`, `app-to-ports` only: today just
  OpenSWOS) now test the catalog's `data.required` / `required_any` after the `cd` and, when
  any is missing, show Onion's `infoPanel` ("GAME FILES MISSING", the missing paths, "Port
  Manager: this game's page says how to get them.") and exit instead of starting the game.
  Patterns (`SOUND*.WAV`) go through `set --`; a path that can't be quoted safely is not
  tested (a `required_any` one counts as present, so it never blocks the game). Paths are cut
  at 40 characters (infoPanel: 42 columns, no wrap, 255 characters).
- Light/clear/fast: no new program (infoPanel is Onion's), a few lines in the shortcut, no
  extra card writes. `sdcard-root` ports keep the release's own shortcut, unchanged.
- A card's existing shortcut changes only when the game is installed or updated again.
- Tested on the PC: `pm.c` built on the host in WSL with a test `main`, the written shortcut
  run with and without the files (it shows the panel and exits 0, or starts `launch.sh`).
  Scenario `install_app_no_shortcut` asserts the test and `infoPanel` in the shortcut.
- On the device (2026-11-28): the branch's build deployed, SWOS updated v0.3.0 -> v0.4.0 from
  Port Manager (2 files replaced, the shortcut rewritten with the check). The shortcut run as
  Onion runs it (`/tmp/cmd_to_run.sh`, MainUI killed) showed the panel (Onion's look, title,
  "Missing: assets/ASSETS.ini", A OK / B CANCEL), SWOS.miyoo not started, exit 0, menu back.
  `sendkeys` A/B did **not** close infoPanel (it has event0 open; PM's list takes the same
  keys), so it was closed with `kill`; a real button press is still to be seen.
- Screenshots: Port Manager redraws late, so a fb0 dump right after `sendkeys` can show the
  screen before the key; wait ~2 s, or dump all three pages.

## Sensible World of Soccer (OpenSWOS): new entry and a Sports category (2026-11-23, for v1.2.12)

- sakya/OpenSWOS (GPL-3.0, a Miyoo port of benbaker76's OpenSWOS, SWOS rebuilt in C from the
  Amiga game). Releases v0.2.0 (2026-11-22) and v0.3.0 (2026-11-23): one asset
  `OpenSWOS_miyoo_<ver>.zip` (27.4 MB) made by `miyoo/miyoo_pack.sh`: only `App/OpenSWOS/`
  (`SWOS.miyoo`, `lib/miyoo/` SDL2, `launch.sh`, `icon.png`, `config.json`, the repo's own
  `data/`, `grafs*/`, `sound*/` ...). No status set: not tried on the console yet.
- `launch.sh` does `cd "$(dirname "$0")"`, `HOME=$PWD/conf`, `SWOS_ASSETS=$PWD/assets`: it runs
  from `Roms/PORTS/Games/OpenSWOS/` as it is. `layout: app-to-ports`, `backup: conf/`
  (`.swos/SWOS.ini`, saves), `data.required: assets/ASSETS.ini`, `data.optional: assets/`
  (the player's converted game files, kept on "remove, keep data").
- Needs the player's SWOS 96/97 (GOG PC or Amiga), converted on a PC with OpenSWOS Setup
  (open source, `packaging/setup`), as the clean-ports rule allows.
- Program change: the zip has no shortcut, and `app-to-ports` made ours only from the zip's
  template, so the game would have had no shortcut. Now with no template and `shortcut.run`
  set, `shortcut_from(p, NULL, ...)` writes one named after `name` (with `GameName`) in
  `Shortcuts/<category>/`, and `App/<dir>/icon.png` becomes `Imgs/<name>.png` (only with no
  template and no picture in the zip, so miyoo64's ports are unchanged).
  `GameDataFile="SWOS.miyoo"`: it always shows in Onion; the page tells what's missing.
- Category Sports (owner's OK, 2026-11-23): schema, README, CATALOG.md.
- A-Z list: "Sensible World of Soccer" lands between Quake II and SkiFree (index 29); the
  scenarios walk at most to Panel Attack (21); details_status's 3 R1 (13 rows each) still
  reach Zuma, the last (39). New scenario `install_app_no_shortcut`.
- Needs v1.2.12: older versions would install it without a shortcut, so main and the tag went
  out together (2026-11-23, on the owner's word).
- First emulator run failed: a new game folder is moved in whole (one rename), so
  `App/<dir>/icon.png` was gone when the picture was copied, and the install stopped before
  `.pm_version`. The icon is now copied to the work folder first.

## v1.2.11: curl for all downloads (2026-11-11)

- In 2026-11 the bundled wget (uclient-fetch on mbed TLS 2.2.1 from 2015) timed out on
  github.com release downloads (e.g. cacuracaptors' OoT 1.0.6, Port Manager self-update) while
  curl reached it cleanly in 0.24 s. RedOnion's OTA moved to curl for the same reason.
- `fetch_auth()` now defaults to `curl_bin()` (`-s -S -L -f --connect-timeout 15`) with a 60 s
  stall limit (`--speed-limit 1 --speed-time 60`) for downloads with known size, falling back to
  wget only if curl cannot be executed (exit code 126/127).
- `fetch_error` captures stderr from curl/wget into `pm_error` on failure ("download failed (%s)").
- Tested on device: cacuracaptors' Ocarina of Time updated 1.0.4 -> 1.0.6 (4.9 MB) in ~7 s,
  backup and installation verified.

## v1.2.10: catalog-only release (2026-11-06)

- No program change since v1.2.9: `PM_VERSION` 1.2.10 so the release zip carries the new
  catalog (Quake, Quake II, Banjo-Kazooie, Pilotwings 64, The New Tetris, cacuracaptors' OoT).
  Notes in `docs/releases/v1.2.10.md`. `version_cmp` compares number by number, so 1.2.10 > 1.2.9.

## Four new ports: Banjo-Kazooie, Pilotwings 64, The New Tetris, cacuracaptors' Ocarina of Time (2026-11-06, catalog only)

- miyoo64 1.4.7 (2026-11-06) has three games not yet in the catalog: `BanjoKazooie-miyoo.zip`,
  `Pilotwings64-miyoo.zip`, `NewTetris-miyoo.zip`. Same zip layout as the other miyoo64 games
  (checked in the zips), so `app-to-ports` with the same `skip`. ROMs from the author's README
  (USA, .z64 order): Banjo-Kazooie 1.0 `1fe16320...` (16 MB, not Rev A), Pilotwings 64
  `ec771aed...` (8 MB), The New Tetris `83fff25e...` (12 MB). Each game copies the ROM to
  `data/banjo.z64` / `pw64.z64` / `tnt.z64` on first start: in `built` (the port counts as ready
  without `rom.z64`) and `nobackup`. Saves in `data/` (`eeprom.bin`, `sram.bin`, states).
  Status `prerelease` (the author's README calls all three Beta). Categories: Platform,
  Simulation, Puzzle games.
- cacuracaptors/oot-miyoomini v1.0.0 (2026-11-04): an own OoT port with its own renderer, a
  separate entry `oot` next to miyoo64's (as with Mario Kart 64). `sdcard-root` zip
  (`Roms/PORTS/Games/ZeldaOoT/`, shortcut and picture "Zelda - Ocarina of Time", so no clash
  with miyoo64's "Ocarina of Time"). Needs the USA **Rev A (1.1)** ROM, SHA-1 `d3ecb253...`
  (32 MB; MD5 `721fdcc6...` as in zeldaret/oot's `baseroms/ntsc-1.1`), any file name, zipped
  too. It builds `oot.cart` (~73 MB) and can then drop the ROM: `built`. Optional Europe Rev A
  ROM gives `idiomas/de.oot` and `fr.oot` (`data.optional`, kept on "remove, keep data").
  Backup: `saves/`, `options.txt`. Its shortcut names the binary (`GameDataFile="oot"`), so it
  always shows. No licence file in the repo (as mk64-miyoomini, kept at the owner's word).
- A-Z: Banjo-Kazooie is 2nd and Pilotwings 64 sits before Plants vs. Zombies, so 8 emulator
  scenarios that walk the list with Down got one more Down (targets unchanged: Cave Story 3,
  F-Zero X 6, Frozen Bubble 9, Hocoslamfy 13, Majora's Mask 14, Mario Kart 64 (mr-finster) 16,
  Panel Attack 21). Zuma Deluxe is still last (`details_status`: 3x R1).
- All four SHA-1s checked against the owner's dumps in `G:\Emulacja\n64\` (2026-11-06). The
  Banjo-Kazooie, Pilotwings 64 and New Tetris dumps there are byte-swapped (v64 data named
  `.n64`); they match after `dd conv=swab`. miyoo64 takes any byte order.
- Not run on the device yet.

## Backups trimmed (2026-10-22, v1.2.9)

- On the owner's card the backups were ~1 GB (57 in `Backups/PortManager`, 184 MB more in
  `Backups/miyoo64` from the hand migration of 10-17): nothing ever removed them, and each
  miyoo64 update copied the whole `data/` folder (catalog `backup`), whose pack built from the
  ROM is 11-53 MB (`oot_psp_assets.bin`, `mm_pack.bin`, `sf64.rom`, `assets.bin`,
  `dkr_assets.bin`, `romdata.bin`, `hm64-pack.bin`), next to logs and `*.rejected` states.
- Owner's choices: new backups leave out the packs (new catalog field `nobackup`), logs and
  `*.rejected`. Restoring an older backup leaves the current pack; the game rebuilds it if it
  doesn't match (`mm_pack.id`, `oot_psp_assets.id` are left out too, so they always describe
  the pack on the card).
- **Nothing is removed without the player** (owner: "we promised the players' backups are
  safe"). An automatic "keep the 2 newest" was written and dropped before the release. Instead
  a **backups screen** under Select on the main list (`do_backups()`, `pm_backups_all()`):
  every backup in `Backups/PortManager` by game, newest first, also of removed games or games
  no longer in the catalog (then the id is shown), with its size and the total in the header;
  A compacts one, Y all (confirmed), X deletes one (confirmed). Compacting
  (`pm_backup_compact()`): a `.tar` is listed first (`tar -tf`) and left untouched when nothing
  is to leave out; else unpacked (`tar -xvf`, its lines drive the bar), the unneeded files
  deleted, packed again (`tar -cvf` into `.new`, renamed over). A folder backup (the first
  ones, 2026-10-17) is copied without the unneeded files, packed into `<folder>.tar`, and the
  folder removed. Unneeded: `*.log`, `*.rejected`, the port's `nobackup`, and in Port
  Manager's own backups `tokens.txt` and `log*.txt`. Stages "1/2 Unpacking" (or "1/2 Sorting
  files"), "2/2 Packing", the item's name in accent, "N/M" in the header for "all".
- Select used to install Port Manager's update when one was out; that update is the first
  step of Y anyway since v1.2.3, so Select is now always the backups (owner's choice). Footer:
  "A:info X:all Y:check Sel:backups" ("B: exit" dropped: B exits everywhere), with updates
  "A:info X:all Y:chk St:upd Sel:backups" (37 columns).
- **A backup is shown by the version it holds** (owner, 2026-10-23: "nazywamy backupy numerami
  nowej wersji; gracz chciałby wiedzieć, KTÓREJ wersji to jest backup"). The file name keeps
  `before-<new>` (the update it was made before; also what "Install an older version" makes,
  e.g. `before-1.2.0` holding 1.3.2), but screens and the restore message show the backup's own
  `.pm_version` (or `.miyoo64_version`). In a `.tar` it is found by reading the 512-byte headers
  and seeking over each file's data (`tar_version()`), a few reads even for 60 MB, so the
  screens stay instant; a backup without one shows `<new>`. Found on the owner's card: they
  restored "1.3.0" thinking it was 1.3.0, it held 1.2.0.
- miyoo64 save states are tied to the exact build: after an update the game refuses an older
  state ("another build ...") and keeps it as `state_quick.sav.rejected`; the in-game save
  (`eeprom.bin`) carries over. Install an older version never restores a backup: it installs
  the release and keeps the current saves.
- `Backups/miyoo64` (184 MB on the owner's card, from the hand migration before Port Manager)
  is outside Port Manager's folders and not shown.
- A `backup` entry that is a file (`tyrquake.opt`) was never backed up: only folders were.
- Port Manager's backup was the whole folder with `tokens.txt` (the owner's GitHub token was in
  10 backups) and `log.txt`: now a named list without them. The 10 backups on the owner's card
  were repacked without `tokens.txt` (each lost exactly that file).
- Scenarios: `backup_trim` (left out files logged, older backups kept), `backups_screen`
  (folder backups compacted into .tar without logs, pack, tokens.txt; one deleted),
  `self_update` (tokens.txt stays in place).

## Onion's Ports Collection, the .7z bar, GitHub's answers (2026-10-22, v1.2.8)

- Six ports from OnionUI/Ports-Collection in the catalog (C-Dogs, OpenTyrian, Cave Story
  (NXEngine), Hocoslamfy, Wizznic, Dinothawr); details in `CATALOG.md`. Each was installed by
  Port Manager on the owner's console over the copy from Onion's Package Manager (0-1 files
  replaced, versions set) and started with Start.
- Unpacking a `.7z` showed "0/1 files" for minutes (C-Dogs, 1300 entries), and a zip ended
  on "1/1" too: the callers wrapped `unpack()` in (0,1)/(1,1). Now `unpack()` reports itself:
  zip by files (directories not counted), `.7z` by `7z l -ba` (0.09 s for Wizznic's 557
  entries; attr `D....` = folder) and then `7z x -bsp1 -bso0`, read through a pipe
  (`run_read()`), whose "NN% <entries> - name" is scaled from entries to files. Checked on
  the device: Wizznic 8/496 ... 496/496 in ~22 s. Onion's 7z is 22.01, CI's p7zip 16.02.
- Over an installed copy every file is read to compare it (Wizznic: 13 s with the screen
  still on "2/3 Unpacking 100%"): now a "Checking files" stage with its own bar.
- "no release info" said nothing: Quake (TyrQuake-Miyoo) failed because the owner's
  fine-grained token didn't include the new private repo (404, like a missing repo). GitHub's
  error answer is now kept per repo and shown in player terms: no access for the token, not on
  GitHub / private without a token, wrong or expired token, the hourly limit. Testing a token
  on the device without showing it: `curl -s -o /dev/null -w "%{http_code}"` with the token in
  a shell variable; `tokens.txt` may have spaces around `=` (Port Manager trims them).
- **An update overwrote the player's data files when the release ships defaults**: the
  compare loop replaced every differing game file (after a backup), and `is_data_file()` only
  guarded removing. Ports Collection archives ship an empty `.hocoslamfy/highscore`, C-Dogs'
  `options.cnf`, Wizznic's `settings.ini` and `highscores/`. Found by `install_7z_over` in CI
  (the owner's own files were still identical to the archive's). Now what the catalog names as
  data (`catalog_data()`: ROM, required, required_any, optional, backup, built) is never
  overwritten ("kept your ..." in the log). Checked on the device: Hocoslamfy reinstalled,
  the owner's played highscore unchanged.
- Scenarios: `install_7z_over` (Hocoslamfy over a copy: backup, highscore and shortcut kept,
  no `Manuals/`), `release_not_found`; the A-Z Down counts moved by the new names
  (first_install, install_new_port, install_whole_folder, install_port_and_notfound,
  install_majoras_mask, install_mk64_two_ports).

## Start on a game's page (2026-10-22, v1.2.6 and v1.2.7)

- Onion's runtime (`.tmp_update/runtime.sh`) loops: MainUI, then `cmd_to_run.sh`, then
  `check_switcher`, which deletes `cmd_to_run.sh` unless `/tmp/quick_switch` exists. So Port
  Manager writes `.tmp_update/cmd_to_run.sh` with the line MainUI writes for a port
  (`LD_PRELOAD=/mnt/SDCARD/miyoo/app/../lib/libpadsp.so "/mnt/SDCARD/Emu/PORTS/launch.sh"
  "/mnt/SDCARD/Emu/PORTS/../../Roms/PORTS/Shortcuts/<cat>/<name>.port"`), touches
  `/tmp/quick_switch` and exits: the game starts without MainUI, MainUI comes back after it.
  The path has `/Roms/`, so Onion treats it as a game (playActivity, services stopped).
- MainUI is closed and takes no commands; only it writes the recent list, when the player picks
  a game. runtime.sh never adds to it (`check_hide_recents` only hides/restores it, and for
  `.miyoocmd` it even removes MainUI's line). So `pm_launch()` puts the game's line on top of
  `Roms/recentlist.json` itself (same format: label, rompath, imgpath, launch, `"type":5`), or
  of `recentlist-hidden.json` when only that exists (recents hidden: no `.showRecents` in
  `.tmp_update/config`). An older line of the game goes (matched by the rompath's
  `/Roms/PORTS/Shortcuts/<rel>"` end: MainUI also writes it as `/mnt/SDCARD/Roms/PORTS/...`);
  other lines are copied byte for byte (MainUI leaves odd bytes in App lines). Written to
  `<list>.pm_tmp`, then renamed.
- Checked on the device (Mario Kart 64 (mr-finster)): the game starts, its line on top, the
  other 10 lines identical; MainUI's Recents shows it and starts it from there; a second Start
  leaves one line; with recents hidden the line goes into `recentlist-hidden.json` and comes
  back when they are shown again. Scenarios `start_game`, `start_game_recent`,
  `start_game_recent_hidden` (`assert_contains` now takes `\n`).
- Testing a game over SSH: Onion stops dropbear when a game starts. Create
  `.tmp_update/config/.keepServicesAlive` for the test (Tweaks keeps it as
  `.keepServicesAlive_` when off) and delete it afterwards; quit the game with
  `kill $(pidof <exe>)`. MainUI needs a few seconds after a game before a screenshot shows it.

## Owner's decisions (2026-10-17)

- A port manager like PortMaster, but downloading every port from its **author's GitHub
  releases**, not from one repo of zips. This repo is for tests; public since 2026-10-17 (history rewritten to the noreply e-mail first).
- **Ports list only**: every port in `Roms/PORTS/Games` + `Roms/PORTS/Shortcuts`; nothing in
  Onion's Apps (`App/`). Port entries already in Apps were to be removed (done, see below).
- **Thematic category folders** in `Roms/PORTS/Shortcuts`: Onion's names plus RPG (mapping
  in `CATALOG.md`), confirmed and applied on the card.
- **Copyrighted files** (ROMs, game data): never downloaded or hosted; each entry gives the
  player instructions for adding them.
- Ports to cover first: miyoo64, all of
  cacuracaptors' ports; use Producdevity/MiyooMini-Ports as a source.
- Before changing the card: a **backup on the PC**.
- **The whole port manager is one C program** (owner, 2026-10-17: "cały w C", not a UI in C
  over shell scripts). The program itself is an app: **in Onion's Apps** (`App/PortManager`)
  and as `~Port manager` in the Ports list (owner) — the "never App/" rule is for the ports.
- Text pages scroll up/down instead of separate panels (owner).

## Emulator tests (2026-10-17, CI via GitHub Actions)

- **qemu-arm + emu_shim.c** ported from another of the owner's Miyoo projects into `miyoo/emu/`:
  - `src/gfx.c`: `gfx_flip()` now issues `ioctl(fb, FBIOPAN_DISPLAY, &var)` so `emu_shim.c` counts frames and can capture screenshots / dispatch input.
  - `src/util.c` and `src/pm.c`: `wget_bin()` dynamically resolves `wget` from `$PM_SD/.tmp_update/bin/wget`, `/mnt/SDCARD/.tmp_update/bin/wget`, or system `PATH`; `net_check` accepts `eth0` or `$PM_SD` when `wlan0` is not present (CI / emulator).
  - `src/build.sh`: uses `-D_FILE_OFFSET_BITS=64` so `readdir()` handles 64-bit inodes from 64-bit Linux hosts under `qemu-arm` without failing with `EOVERFLOW`. Supports `EMU=1` to compile `build/miyoo_emu/portmanager_emu` with `emu_shim.c`, `-Wl,--wrap=open,--wrap=open64,--wrap=ioctl,--wrap=read`, `-lm -lpthread`.
  - `emu_shim.c`: intercepts `read` on `/dev/input/event0` so when all scripted events are processed and the UI is idle waiting for input, it terminates cleanly (`_exit(0)`).
- **Mock SD card template** (`miyoo/emu/test_sd/`):
  - `.tmp_update/bin/`: host-forwarding wrappers for `wget`, `timeout` (translating `-t` flag for GNU coreutils), `nslookup`, `7z`.
  - Pre-installed test ports: Diddy Kong Racing (miyoo64 at 1.1.2, save data in `data/save.bin`), SkiFree (1.0.1, up to date), OpenLara (1.0.6, missing data), Fallout (unknown version, no `.pm_version`).
- **Scenarios** (`miyoo/emu/scenarios/`):
  - `start_list.scn`: verifies initial UI and installed port list.
  - `scroll_details.scn`: opens details and scrolls down.
  - `catalog.scn`: the full catalog, A-Z, then by category after Select.
  - `check_updates.scn`: queries GitHub API for updates.
  - `update_port.scn`: checks updates, confirms update with direct `Start` on check results screen (DKR 1.1.2 -> 1.1.3), verifies backup and `.pm_version`.
  - `fallout_install.scn`: tests Fallout unknown version flow (details, Y, `A: install` directly from check results screen, confirm, writes `.pm_version` `v1.2.0`).
  - `remove_delete_all.scn`: tests uninstalling a port and deleting all files/folder (SkiFree).
  - `remove_keep_data.scn`: tests uninstalling a port while keeping game data, ROMs, and saves (Fallout: removes shortcut and program files, retains `MASTER.DAT`, `CRITTER.DAT`, `data/`).
  - Added 2026-10-19 (owner: tests for every feature), 22 in all, all passing:
    `update_single` (details: check, update, installed files; data kept, backup before
    copying), `restore_backup` (files and version back), `delete_backup`, `older_release`
    (GitHub list, second release), `install_new_port` (F-Zero X from all ports, no backup),
    `remove_keep_data_rom` (miyoo64: `rom.z64`, `data/` stay), `remove_keep_data_videos`
    (OpenLara: `Tomb Raider 1/FMV/`, `savegame.dat`, music stay), `remove_cancel` (each step),
    `self_update` (old Port Manager updated first, backup, restart with --check),
    `self_update_later`, `start_check` (`--check`), `offline`, `broken_catalog`,
    `already_running`, `kept_shortcut` (the player's own shortcut kept).
  - Runner directives besides `press`/`shots`/...: `file <path> <text>` and `rm <path>` set
    the card up before the run (`app/...` = Port Manager's folder, `\n` in text, `{pid}` = a
    live pid), `offline` (wget/nslookup stubs fail), `assert_exists`/`assert_not_exists`
    (`*` globs), `assert_contains`/`assert_not_contains`, `assert_log`/`assert_log_not`/
    `assert_log_order a b c` on the log; quoted arguments may hold spaces. The test card is
    made 0777 like FAT.
  - Under the emulator the restart after a self-update is skipped (the downloaded binary is
    the device build, without the shim).
- **Workflow** (`.github/workflows/emu-test.yml`):
  - Automatically runs all scenarios on ubuntu-24.04 with qemu-user, toolchain caching, and uploads artifacts (screenshots, logs, and compiled binaries).

## ASCII Progress Bar & Download Size Display (2026-10-17 22:12)

- **Download size line in check results**:
  - `src/pm.c`: `pm_check()` now extracts the release asset's byte size (`p->asset_size`) and filename (`p->asset_name`) using the refactored `find_asset()` helper.
  - `src/main.c`: `do_check()` displays a dedicated line with the file size under the version update text:
    `Star Fox 64: 1.1.2 -> 1.1.3`
    `Download size: 1.8 MB`
  - In update all summary, size is shown next to each port: `  <Name>: <old> -> <new> (X.X MB)`.
- **ASCII download progress bar**:
  - Replaced graphical rect bar with a retro terminal ASCII bar:
    `[=============>          ]  54%` (rendered in `C_GOOD` green)
    `  1.0 / 1.8 MB` (in `C_TEXT` white)
  - Fits cleanly into the monospace font8x8 layout above the footer without overlapping.

## Details View Primary Action Button (2026-10-17 22:06)

- **`A` as primary action**:
  - In `details()`, `A` is now always mapped: triggers `do_check(p)` when unchecked or up to date (`A:check`), and triggers `do_update(p)` when an update or install is available (`A:update` / `A:install`).
  - Seamless `A -> A -> A` workflow: press `A` on the main list to open details, press `A` to check updates, and press `A` on the results page to install.
  - `Y` remains as a secondary check shortcut (`Y:check`). Footer hints are compact and fit within the screen width without clipping.

## Download Progress Bar & Auto-scroll (2026-10-17 21:55)

- **Download progress bar**:
  - `src/util.c`: `fetch()` now accepts `total_bytes` and runs `wget` in the background with `run_bg()`, polling `file_size(part)` every 60ms with non-blocking `waitpid(..., WNOHANG)`.
  - `src/main.c`: `download_progress()` callback displays a graphical progress bar (`C_SEL` container, `C_GOOD` fill) above the footer, with percentage and MB downloaded (`XXX%  X.X / X.X MB`).
  - Progress bar smoothly updates at 60ms intervals without freezing the screen.
- **Auto-scroll to bottom**:
  - `progress_draw()` maintains `top = progress.n > rows ? progress.n - rows : 0` so new messages automatically scroll into view.
  - `view_at()` supports `start_top = -1` (used by `progress_end()`), so when checking or updating finishes, the view starts scrolled all the way to the bottom displaying the final status (e.g. "Done: 1 updated.") without manual scrolling.

## Check Progress Clarity & Tools (2026-10-17 21:50)

- **Muted `scan: %d/%d` from UI**: `pm_scan()` now logs `--- scan: %d/%d ports installed` so it only writes to `log.txt` and is filtered out by `progress_sink()`.
- **Descriptive check progress**: `do_check()` now displays `Checking <Name>...` when checking a single port (e.g. `Checking Fallout 2...`), or `Checking installed ports...` when checking all ports.
- **Automated scripts**: `tools/deploy_to_miyoo.ps1` and `tools/screenshot_miyoo.ps1` added and documented in `AGENTS.md` and `CLAUDE.md`. Deployed to Miyoo.

## Deployment to Miyoo (2026-10-17 21:25)

- **Backup**: `backup/20261017-before-deploy/portmanager-backup.tar` (618 KB tar of `/mnt/SDCARD/App/PortManager`) and `~Port manager.miyoocmd` backed up on PC before updating.
- **Deployed files**:
  - `App/PortManager/`: updated `portmanager` (compiled C binary with uninstall support and portmanager-miyoo repo URL), `launch.sh`, `config.json`, `icon.png` (74x74 OnionOS transparent sticker), `catalog.json` (with PvZ and Zuma Deluxe). Removed old `portmaster` binary.
  - `Roms/PORTS/Shortcuts/~Port manager.miyoocmd` and `Roms/PORTS/Imgs/~Port manager.png`: updated over SMB.
  - Cleared `Roms/PORTS/Shortcuts/Shortcuts_cache*.db` to force OnionOS list reload.

## Port Uninstallation & OnionOS Icon (2026-10-17)

- **Uninstallation (`X` in port details)**:
  - First prompt: `Remove <Name>? / This will remove the port and its shortcut.` (`A: yes   B: no`).
  - Second prompt: `Keep game data in the folder? / (<dir>) / e.g. ROMs, saves, game data files.` (`A: keep   B: delete all`).
  - `keep_data = 0`: completely removes the game directory and shortcuts.
  - `keep_data = 1`: deletes executables (ELF binaries and scripts starting with `#!`), shared libraries (`.so`), metadata (`.pm_version`, `.miyoo64_version`, `.pm_manifest`), documentation, and shortcuts; preserves ROMs, save files, configurations, catalog-required data files, and `data/` subdirectories.
  - Cleans up empty parent shortcut directories and OnionOS cache DBs so the Ports list updates instantly.
- **OnionOS Icon**:
  - Pixel-perfect OnionOS squircle icon created with "PM" letters, cyan accent outline, and "PORT MANAGER" pill in `onion/App/PortManager/icon.png` (referenced in `config.json`) and `onion/Roms/PORTS/Imgs/~Port manager.png`.
- **Miyoo64 Exact ROM Requirements**:
  - Catalog updated with exact names, USA release versions, and SHA-1 checksums for all 10 supported N64 ports (Diddy Kong Racing, F-Zero X, GoldenEye 007, Ocarina of Time, Paper Mario, Perfect Dark, Star Fox 64, Super Mario 64, Super Smash Bros, Mario Kart 64).
- **Plants vs. Zombies (Fnava1/pvz-portable-miyoo-)**:
  - Added to catalog under `Strategy` category. Release `v1.0.1` (`PvZ_MiyooMiniPlus_v1.0.1.zip`).
  - Layout: `sdcard-root` (`Roms/PORTS/Games/Plants vs. Zombies`, `Roms/PORTS/Shortcuts/Strategy/Plants vs. Zombies.port`, `Roms/PORTS/Imgs/Plants vs. Zombies.png`).
  - Required data: `main.pak` (or converted `main_mmp.pak`). Saves backed up in `userdata/`.
- **Zuma Deluxe (Fnava1/zuma-deluxe-miyoo)**:
  - Added to catalog under `Puzzle games` category (`asset: null` pending author's tagged release).
  - Layout: `sdcard-root` (`Roms/PORTS/Games/Zuma Deluxe`, `Roms/PORTS/Shortcuts/Puzzle games/Zuma Deluxe.port`, `Roms/PORTS/Imgs/Zuma Deluxe.png`).
  - Required data: `main.pak` or loose folders (`levels/`, `images/`, `sounds/`, `fonts/`), optional `music/zuma.it`. Saves backed up in `userdata/`.

## The C program (2026-10-17, on the owner's card, works)

- Tested by the owner on the device, 2026-10-17 (binary of commit 8516430):
  - Paper Mario and Diddy Kong Racing 1.1.2 -> 1.1.3 through the manager: files equal to the
    release (md5 checked), only launch.sh, full_resolution and the shortcut replaced (`dkr` is
    the same in both releases), the owner's box art kept, `data/` in the backup, the game
    starts.
  - Fallout (installed before the manager, no `.pm_version`): the check used to say "up to
    date" (bug: an empty version compared as no update). Now the details say "yours unknown",
    A installs the release over it; files equal to the release stay, only the version
    (`v1.2.0`, the repo's tag) is written.
  - The result page of a check had only B, while its text said A: A/Start now work there.
- Still unknown version (installed without the manager): Hexen II, Tomb Raider,
  Mario Kart 64 (Y then A on their pages).
- On the card: `App/PortManager/` (portmanager,
  launch.sh, config.json, catalog.json) and `Roms/PORTS/Shortcuts/~Port manager.miyoocmd`.
  The shell version is removed from the card (`Games/PortManager`, the `~Port manager/`
  folder); its log is kept as `App/PortManager/log-shell-version.txt`. Ports cache cleared.

- `src/`: `main.c` (screens), `gfx.c` (fb0 + evdev + font8x8 x2: 38 columns), `pm.c` (the
  logic of the shell version, same rules), `util.c` (files, sha256, wget, run); vendored
  `cJSON` (MIT), `miniz` (MIT, zips), Brad Conte's `sha256` (public domain), `font8x8`
  (public domain). `src/build.sh` -> `onion/App/PortManager/portmanager` (static, ~550 KB).
  Only HTTPS goes outside: Onion's `wget` (no TLS library in the program yet); 7z/tar
  releases also through Onion's tools; nslookup/timeout for the DNS test.
- On the card: `App/PortManager/` (`portmanager`, `launch.sh`, `config.json` for Apps,
  `catalog.json`, `log.txt`) and `Roms/PORTS/Shortcuts/~Port manager.miyoocmd` -> its
  launch.sh. Work files and lock as before (`/mnt/SDCARD/.pm_work`).
- Screens: the installed ports by name (status on the right: version, `old>new` in purple,
  "files missing" in amber); A details (scrollable; category displayed in the header on the
  right; color-coded layout: Installed version, Latest version highlighted with amber for
  not-checked/updates or green for up-to-date, Location on SD card, ROM name & Game files status,
  Source repo, and Instructions; A checks when unchecked or updates/installs when available;
  Y also checks; X uninstalls; Start plays it when its game files are OK: Port Manager writes
  Onion's `.tmp_update/cmd_to_run.sh` and `/tmp/quick_switch`, exits, and Onion starts the port
  without MainUI; it also puts the game on top of Onion's recent list, see "Start on a game's
  page"), X all ports (by category, headings), Y check for updates
  (progress page with download size in MB/KB), Start update all,
  B back/exit. Held buttons repeat only for Up/Down/Left/Right/L1/R1.
- Inline download progress bar: during asset downloads, an ASCII progress bar (`[====>  ]  54%  1.0/1.8 MB`)
  appears as an inline line directly under the download announcement in the log, updates in place,
  and stays permanently at 100% in the scrollable log history after download completes.
- Built game data detection: added `built` array in `catalog.json` under `data` (e.g. Mario Kart 64:
  `dc_data/setup.ok`, `dc_data/romdata.bin`). If the original ROM (`rom.z64`) was unpacked and deleted
  by the port on first launch, `pm_scan()` verifies the built files and marks game files as `OK`
  rather than `missing`. `dc_data/` is also protected from removal during clean/updates.
- Inline color escapes in `gfx.h` / `gfx.c` (`CLR_TEXT`, `CLR_DIM`, `CLR_ACCENT`, `CLR_GOOD`,
  `CLR_WARN`, `CLR_BAD` as `\x01`..`\x06`), handled transparently by `gfx_text()` without
  advancing visible column counters; `lines_add()` tracks active color across word-wrapped lines.
- Manifest: sha256 now (the shell version's md5 manifests were never written: only dry runs).
- Deployed (above) but never run yet. No host compiler or WSL on the PC. To deploy again:
  copy `onion/App/PortManager` (+ the root `catalog.json`) and the .miyoocmd over SSH
  (`mscp`, one file per call; App/ isn't on the SMB share), then clear
  `Shortcuts_cache*.db`.
- Emulator tests: see "Emulator tests" above.

## The shell version (first, 2026-10-17; replaced by the C program, removed from the card)

- `onion/` mirrors the card: `Roms/PORTS/Games/PortManager/` (`pm.sh`, `menu.sh`, plus
  `catalog.json` copied from the repo root) and `Roms/PORTS/Shortcuts/~Port manager/~Refresh
  list.miyoocmd` (Onion runs `.miyoocmd` files as scripts; it builds the rest of the menu
  folder). Deployed by copying these over SMB, then `menu.sh build`.
- `pm.sh check` / `pm.sh update [id...]` (`PM_DRY=1` = plan only); refreshes `catalog.json`
  from raw.githubusercontent.com on each run (so push catalog changes before testing);
  working files in `/mnt/SDCARD/.pm_work`, backups in `Backups/PortManager/`, log in
  `PortManager/log.txt`; version in `<game>/.pm_version` (also `.miyoo64_version` when there),
  installed files' md5 in `<game>/.pm_manifest`.
- Update order (2026-10-19, owner's request): download -> extract -> work out which files
  change (unchanged ones and the player's own edits skipped) -> backup tar in
  `Backups/PortManager/` (no progress bar; if `tar` fails the update stops before any file
  is written) -> copy with a bar counting only the files actually replaced. Before, the tar
  was made after copying and the bar counted unchanged files too (0% -> 100% jump). On the
  progress page a log line arriving while a bar runs goes above the bar (fixed a stale
  `0/18` bar left behind by "saved ... to the backup").
- Progress screen (2026-10-19, owner: full details in the log, a simple screen, one bar):
  the port's name once (purple), then only lines worth reading (warnings, "Backup saved to Backups/PortManager",
  "v1 -> v2, N file(s) replaced"); the `<name>: ` prefix is cut on screen only. One status
  place under the lines: step label (`1/4 Downloading`, `2/4 Extracting`, `3/4 Backup`,
  `4/4 Copying`) and its bar, replaced step by step (`on_stage`, `say_log`/`say_screen` in
  `util.c`). Update all: `k/n` in the header's right corner.
- Self-update: compares the latest GitHub release tag of ksielick/portmanager-miyoo with
  `App/PortManager/.pm_version` (fallback `PM_VERSION`); the release workflow now writes the
  tag into `.pm_version` in the zip. v1.1.0 is the first release (the card still says 1.0.0,
  so it should offer the update: the first real test of self-update).
- Self-update first (2026-10-19, owner): Y checks Port Manager's own release alone
  (`pm_check_self`) before the ports; a newer one -> "A: update now / B: later"; after the
  update it restarts with `--check` and checks the ports at once. `pm_check` no longer
  fetches Port Manager's release. Releasing: bump `PM_VERSION` in `src/pm.h` to the tag first
  (the release workflow fails otherwise; with a mismatch the emulator scenarios would meet
  the self-update question).
- Check for updates: the status line shows the port whose release it is waiting for
  ("Checking Diddy Kong Racing", bar "2/5 ports"; "Updating the catalog" before). Releases
  go up by 0.0.1 (owner, 2026-10-19).
- Safety (owner, 2026-10-19, for 1.2.1):
  - **Free space** is checked before downloading (3x the download) and before the backup (the new
    files and the backup, exactly), with 8 MB to spare. A full card stops the update with nothing
    changed. Emulator: `env MIYOO_EMU_FREE_MB=<n>`.
  - **The guard (`util.c`):** every write (`copy_file`, `write_file`) and delete (`remove_tree`,
    `del_file`) is checked against the allowed folders, set in `pm_init`: `Roms/PORTS/Games`,
    `Roms/PORTS/Shortcuts`, `Roms/PORTS/Imgs`, `Backups/PortManager`, `.pm_work` and Port
    Manager's own folder.
    - Paths are resolved first (`..`, links), and the allowed folders themselves can't be removed.
    - A refused path is logged as `BLOCKED ...` and left untouched.
    - A restore checks the whole backup first.
    - The old miyoo64 `App/<game>` removal is now refused too: the owner's rule is the Ports
      list only.
  - Tests: `no_space`, `guard_restore` (28 scenarios in all).
- Owner's decisions, 2026-10-19 (afternoon):
  - **Releases:** v1.2.0 is the fresh start (v1.1.x releases and tags deleted); next v1.2.1, v1.2.2, ...
    An old release is deleted only after the new one is out.
  - **Release notes in plain language for players:** `docs/releases/<tag>.md`, which the release
    workflow publishes instead of the commit list. Changes are also reported to the owner in
    player terms.
  - **GitHub page:** README for players (install, making games appear, the copyright line).
    Developer notes are in `CATALOG.md`. Old workflow runs deleted; the two workflows stay.
- Self-update tested on the device by the owner, 2026-10-19: 1.0.0 -> v1.1.0 -> v1.1.1 over
  Wi-Fi, "works very well".
- F-Zero X ROM and saves lost (owner, 2026-10-19): the build on the card on 2026-10-17
  evening (efd46af) took any file with an exec bit for a program file, checked before the data
  rules; on FAT every file is rwxrwxrwx, so "remove, keep data" deleted all 12 files (3 program,
  `rom.z64`, 8 in `data/`). The exec-bit check went in 91dff62; now the catalog's data rules
  also come before any code guess, and the emulator makes the test card 0777 like FAT.
  Restored: `rom.z64` from `G:\Emulacja\n64\F-Zero X (USA).zip` (SHA-1 checked), `data/` from
  `G:\Emulacja\redriver2-miyoo\backup\20261017-before-pm-1.1.3\miyoo-sdcard.tar` (saves of
  2026-10-16 20:35); the folder before that in `backup/20261019-before-fzerox-restore/`.
  Hexen II, Tomb Raider (also removed keeping data) still have their data.
- Emulator scenarios `remove_*`: fixed quit frames dropped (the removal page draws more
  frames now and was cut off); they end when the scripted keys run out.
- The menu (owner, 2026-10-17: nothing checked at start, the installed ports listed, update
  checks for installed ports only, the whole catalog on request) is **a folder in Onion's
  Ports list**, `Shortcuts/~Port manager/`, built by `menu.sh build` (no network, ~4 s): one
  `.miyoocmd` per installed port, "<Name> (<version>)", which shows its details and
  game-file instructions (`pm.sh info`); `~Check for updates` (`pm.sh check`, network,
  catalog refreshed; afterwards `~Update all (N)` and `~Update <Name> <old> to <new>` appear,
  choosing one is the confirmation); `~Refresh list`; the subfolder `~All ports in the
  catalog` ("<Category> - <Name> (status)"). MainUI does the browsing and B; file names
  can't hold `: / \ * ? " < > |` (FAT). After a rebuild the `*_cache*.db` list caches go.
- Network test before check/update (`net_check`, ~1 s; owner asked for it after a "no
  connection?" list during an internet outage): Wi-Fi address on wlan0 (`ip -4 addr`), DNS
  (`timeout -t 5 nslookup`, once more on failure — the home router's DNS drops out now and
  then; without the timeout one lookup took 26 s), GitHub's `rate_limit` (free; 60 requests
  an hour without a token, each check takes one per repo = 7 now). One sentence comes back
  as `NONET <why>` and the menu shows only that. Release fetches are retried once, wget times
  out after 15 s. A run killed mid-way (e.g. its output cut by `head`) used to leave
  `.pm_work/lock`; the lock now holds the pid and a dead one is taken over.
- Texts (port details, check/update results) show in **pmview** (`src/pmview.c`, built by
  `src/build.sh` with the shared Arm toolchain, static, 342 KB): one scrollable page
  (owner: scroll up/down rather than separate panels), drawn straight to fb0's shown page
  (turned 180°) with font8x8 (public domain) at x2 = 38 columns, 17 lines; Up/Down a line,
  Left/Right or L1/R1 a page, A/B/Menu closes; scroll bar and "first-last/total". Tested on
  the device with MainUI paused, keys from `sendkeys` and screenshots by the shared tools'
  `miyoo/tools/mshot.sh`. menu.sh falls back to infoPanel panels (42 columns, 5 lines:
  infoPanel doesn't wrap and keeps 255 characters) when pmview is missing or fails.
- Why not a list dialog: Onion's `prompt` on this card **always exits with 136 (signal 8,
  SIGFPE)** — tested over SSH with MainUI paused (`kill -STOP`) and keys sent by Onion's
  `sendkeys <code> <value>` (A=57, B=29, Down=108): A, Down+A, B, with/without `-m`, 2 or 19
  items: all 136, so the choice can't be read (the first menu then opened an empty entry and
  B couldn't leave it). Careful with such tests: a run that hangs leaves MainUI stopped
  (`kill -CONT` it) and keys possibly held (`sendkeys 57 0 29 0 108 0`). `infoPanel`
  messages are cut at 255 characters, so longer texts go in several panels.
- Tested over SSH: `check` right for all installed entries: 98 s at first (jq takes ~0.5 s to
  start on the Miyoo and ran ~180 times), 8.6 s since jq runs once for the catalog and once per
  release, releases fetched in parallel (wget ~0.8 s each); dry run of 1.1.3 (all 9: 48 s with
  the downloads): 3 files each
  (`launch.sh`, the new `full_resolution`, our shortcut regenerated with the release's
  `FullResolution=1`), the user's pictures kept. Fixed: release info was cached across runs.
- PC backup before the first real update: `G:\Emulacja\redriver2-miyoo\backup\20261017-before-pm-1.1.3\miyoo-sdcard.tar`
  (md5 20bc3e88431424f1b50aad1b0746dbeb: Shortcuts, the 9 miyoo64 games' `data/`,
  `launch.sh`, `.miyoo64_version`).
- Next: the owner runs "~Port manager" from the Ports list (1.1.2 -> 1.1.3); then
  install of new ports, curl + CA bundle.

## The owner's card (2026-10-17)

- Ports list (`Roms/PORTS/Shortcuts/`), ours and the authors' ports:
  - Racing: Diddy Kong Racing, F-Zero X (miyoo64), Mario Kart 64 (mk64-miyoomini);
  - FPS: GoldenEye 007, Perfect Dark (miyoo64), Hexen II;
  - Platform: Super Mario 64 (miyoo64), Tomb Raider (OpenLara);
  - Action: Ocarina of Time, Star Fox 64, Super Smash Bros. (miyoo64);
  - RPG: Paper Mario (miyoo64), Fallout, Fallout 2.
  The same folders also hold Onion's Ports Collection games (Action, FPS, FPS - ...
  Collection, Platform, Puzzle games, Racing, Reflex). Not installed: 3D Pinball, SkiFree.
  Leftovers of Onion's import, left alone: `Action/Bomberman (mr.boom)` and `Action/Pong
  (Gong)` exist as both `.port` and `.notfound`.
- miyoo64 (all at 1.1.2): `Roms/PORTS/Games/<Name>/` for DiddyKongRacing, FZeroX, GoldenEye,
  OcarinaOfTime, PaperMario, PerfectDark, StarFox64, SuperMario64, SuperSmashBros; ROM as
  `rom.z64`, saves in `data/`. Updated with the shared tools' `update_miyoo64.sh`,
  which since 2026-10-17 installs there (never `App/`), writes the shortcut into the category
  folder when the game has none, and moves any game still in `App/`.
- `App/` now holds only Onion's own apps (240pSuite, AdvanceMENU, Clock, Tweaks, ...).
- The user's pictures in `Roms/PORTS/Imgs` (box covers) differ from the releases' and are
  kept by the updater.

### The move out of App/ (2026-10-17)

1. Backup to the PC: `G:\Emulacja\redriver2-miyoo\backup\20261017-before-ports\miyoo-sdcard.tar`
   (385 MB, md5 a51f15ee116d25a278619c10bae3afe8, checked after the copy): the 9
   `App/<miyoo64 game>/` folders (saves, ROMs), `Roms/PORTS/Shortcuts`, `Roms/PORTS/Imgs`,
   the 8 MinUI folders `Roms/<Game (X)>/`, `Roms/recentlist.json`, `Roms/favourite.json`.
   Made as a tar on the card, copied over SMB (68 s), deleted from the card.
2. `update_miyoo64.sh 1.1.2`: each game `App/<Name>` → `Roms/PORTS/Games/<Name>` (saves'
   sizes the same before and after), its `config.json` (the Apps entry) and old shortcut
   (pointing to `App/`) to `Backups/miyoo64/20261017-112542-before-1.1.2/` on the card, new
   shortcut in the category folder, Onion's recent list pointed at it.
3. The other 8 shortcuts from the Shortcuts root into categories, recent list updated (all 11
   entries checked: the files exist); the 8 MinUI folders `Roms/<Game (X)>/` (only empty
   `.pak` launchers, useless on Onion) moved to the same card backup; list cache reset.
4. Not yet checked by the owner: launching the moved games from the Ports list and their saves.

## Onion (checked in OnionUI/Onion, OnionUI/Ports-Collection and on the device, 2026-10-17)

- Ports list: `Emu/PORTS/config.json` — `rompath ../../Roms/PORTS/Shortcuts`, `imgpath
  ../../Roms/PORTS/Imgs`, extensions `port|miyoocmd`. Subfolders show as categories.
  `Emu/PORTS/launch.sh` does `cd "$(dirname "$1")"`, `chmod +x`, runs the `.port` itself.
- "Import ports" (`Emu/PORTS/import.sh`): for every `.port`/`.notfound` takes `GameDir`
  (else `RomDir`) under `Roms/PORTS/Games/`, and `GameDataFile` (else `GameExecutable`, else
  `RomFile`, else `<Core>_libretro.so`); `find <GameDir> -maxdepth 2 -iname <file>` found →
  `.port`, else `.notfound` (hidden). Ports Collection launchers call
  `/mnt/SDCARD/Emu/PORTS/launch_standalone.sh "$GameName" "$GameDir" "$GameExecutable" ...`.
- Ports Collection category folders: Action, Arcade, FPS, Platform, Puzzle games, Racing,
  Reflex, and series folders (`FPS - Doom Collection (PrBoom)`, `FPS - Duke Collection
  (eduke32)`, `FPS - Quake Collection (TyrQuake)`, `FPS - Wolfenstein Collection (ECWolf)`).
  Licensed data instructions there: `_required_files.txt` in each game folder.
- `/mnt/SDCARD/.tmp_update/script/reset_list.sh <dir>` resets a list's cursor and cache, but
  when `/tmp/state.json` doesn't exist it creates a 1-byte one: delete it afterwards. The
  Ports cache file was `Roms/PORTS/Shortcuts/Shortcuts_cache6.db`.
- Recent list `Roms/recentlist.json`: one JSON object per line, `"rompath":
  "/mnt/SDCARD/Emu/PORTS/../../Roms/PORTS/Shortcuts/<path>.port"` — moving a shortcut needs
  this path changed (`favourite.json` has the same format).
- Tools on the device (`/mnt/SDCARD/.tmp_update/bin/`): `wget` (HTTPS to api.github.com
  works), `jq`, `unzip`, `7z`, `sqlite3`, `openssl`, `infoPanel`, `prompt`; `curl` fails on
  HTTPS (no CA bundle, error 60). No Python.
- Private repos from the device (checked 2026-10-17, no token tried yet): Onion's `wget` is a
  17 KB uclient-fetch-like tool — options `-q -O -P -T`, `--user/--password` (HTTP Basic),
  `--ca-certificate`, `--no-check-certificate`; **no custom headers**. There is no CA store
  (`/etc/ssl/certs` missing), yet it fetched api.github.com: it probably doesn't verify the
  server (to check before sending a token through it). A private repo answers 404 without
  auth. GitHub's API takes Basic auth with the token as password, so wget could list private
  releases, but downloading a private release asset needs `Accept: application/octet-stream`
  on `/repos/{o}/{r}/releases/assets/{id}` (then a redirect to a signed URL), which wget can't
  send. **Plan: curl with a CA bundle shipped in the app** (`--cacert cacert.pem`, ~220 KB):
  `-H "Authorization: Bearer <token>"`, `-H "Accept: application/octet-stream"`, `-L` (curl
  doesn't forward the token to the redirect's other host). Token on the card: readable by
  anyone on the LAN (SSH root without password, open SMB share), so a fine-grained token,
  only the needed repos, Contents read-only, with an expiry — or public release repos.

## miyoo64 (mr-finster/miyoo64, checked in its sources, 2026-10-17)

- Release zips: `App/<Name>/` (binary, `recipes.bin`, `launch.sh`, `config.json`, `icon.png`),
  Onion shortcut + picture under `Roms/PORTS/`, MinUI folders (`Emus/`, `Apps/`,
  `Roms/<Game (X)>/`); since 1.1.1 also `Miyoo64-all-miyoo.zip` (all games, skipped).
  Assets have GitHub's sha256 `digest`.
- Movable: `launch.sh` does `cd "$(dirname "$0")"`, the games find `data/` next to their
  executable (`/proc/self/exe`; `/mnt/SDCARD/App/<Game>/data` only as a fallback). Its
  shortcuts (`miyoo/templates/forward.sh`) hard-code `/mnt/SDCARD/App/<Name>` and name
  `launch.sh` as `GameDataFile`, so ours replace them (`GameDataFile="rom.z64"`).
- Its MarioKart64 is a different port from mk64-miyoomini (the one on the card); both would
  use `Roms/PORTS/Games/MarioKart64`: don't install it.

## cacuracaptors' ports (checked 2026-10-17)

All are forks with releases (one zip each, mirroring the card: `Roms/PORTS/Games/<dir>/`,
`Shortcuts/<Name>.port` in the root, `Imgs/<Name>.png`); version in the asset name; **no
`digest`** on the assets; no game data in the zips (several bundle their own SDL2/GLES libs).

| Port | Repo | Latest | Game folder | Player supplies |
|---|---|---|---|---|
| Hexen II | uhexen2-miyoomini | v1.0.0 | Hexen2 | GOG `data1/` (+ music) |
| SkiFree | skifree-miyoomini | v1.0.1 | SkiFree | nothing |
| Tomb Raider | OpenLara-miyoomini | v1.0.6 | OpenLara | GOG `GAME.GOG` (+ mp3s); first start unpacks it to `DATA/`, `FMV/` and deletes it |
| 3D Pinball Space Cadet | spacecadetpinball-miyoomini | v1.4.0 | Pinball | `PINBALL.DAT`, `FONT.DAT`, `SOUND*.WAV` (+ `PINBALL.MID`) |
| Fallout | fallout1-ce-miyoomini | v1.2.0 | Fallout | `MASTER.DAT`, `CRITTER.DAT`, `data/`; no PC `fallout.cfg` |
| Fallout 2 | fallout2-ce-miyoomini | v1.2.0 | Fallout 2 | `master.dat`, `critter.dat`, `data/`; no PC `fallout2.cfg` |
| Mario Kart 64 | mk64-miyoomini | v1.1.5 | MarioKart64 | Mario Kart 64 (USA) ROM |

Their `GameDataFile`: Fallout/Fallout 2 `master.dat`, Pinball `PINBALL.DAT` (real checks);
Hexen II, Tomb Raider, SkiFree, Mario Kart 64 name the binary (always "found").
`MiyooMini-Ports` in their account is a fork of Producdevity's catalog (they add their
entries there).

## MiyooMini-Ports (Producdevity, MIT, checked 2026-10-17)

`ports.json` (+ `ports.schema.json`, `porters.json`, a website built from them): 66 entries,
fields `name`, `categories` (app, arcade, engine, fps, platform, puzzle, racing, reflex, rpg,
shooter, simulation), `status` (playable 51, experimental 11, prerelease 3, source-only 1),
`assets` (free 43, owned 23), `porter`, `upstream` (the `/releases` page), `image`, `notes`.
All upstreams are on GitHub. Latest releases: ~55 have one, ~10 none (404). Asset formats:
mostly zip, also 7z, tar, tar.gz, ipk, AppImage; many releases ship builds for other systems
(spruce, Allium, CrossMix, PortMaster, Android) beside the Onion one, some with `.sha256`
files. 34 entries are apps, not games (they install into Onion's Apps by nature).

## Local catalog, schema, status and author (2026-10-19, released in v1.2.2)

- Kept local at first, released in v1.2.2 with the five new ports moved into `catalog.json`.
- `catalog.local.json` (repo root, git-ignored; `src/build.sh` copies it to
  `App/PortManager/`) holds the entries whose repos aren't public yet. They were
  taken out of `catalog.json`.
  - Port Manager reads it after the catalog on every load. An entry with a catalog id replaces
    that entry.
  - The catalog refresh from GitHub and self-update never touch it.
  - Until this code is released, a self-update to the GitHub version drops support for it.
- `catalog.schema.json` (draft 7) is checked in CI by `.github/workflows/catalog.yml`
  (ajv-cli, unique ids, asset regexes compile). Locally there's no node or python: a small
  Rust checker was built in the session's scratchpad (jsonschema crate). Both catalogs pass,
  and wrong categories and layouts are caught.
- `status` (playable / experimental / prerelease, from MiyooMini-Ports) is set on the 8 ports
  that list has.
  - The game page shows a warning line for experimental and prerelease.
  - The details page (Select) shows `Port by: <repo owner>` and `Status:`.
- `sources` in `catalog.json` no longer claims Port Manager reads it (it never did).
- New rule from the owner: only clean ports. That means open source with the source on GitHub,
  native, with no Java or other emulation layer
  (docs/CATALOG.md, Rules).
  - All current entries have their source on GitHub.
  - Zuma's main route is a PC converter (Launcher.py). Copying main.pak by hand also works.
  - Owner, later the same day: preparing the player's own game files on a PC does **not**
    rule a port out, since Port Manager never installs game data anyway. Zuma stays. Only the
    port's program itself has to come from an installable release.
- Tested on the device (screenshots): Zuma's page shows "Experimental: it runs, but rough.",
  its details "Port by: Fnava1" and "Status: experimental" (yellow); Tomb Raider's details
  "Port by: cacuracaptors", "Status: playable" (green). A full check (Y) fetches the GitHub
  catalog, which has no `status` yet, so the lines vanish until it is pushed.
  - Fixed in Zuma's details (checked on the device): "Latest: not checked (A:check)" with no releases (A does
    nothing there) now reads "no releases yet" (no longer repeated after Source), and "Files: OK
    (none required)" ignored `required_any`, now "not found yet".

## All ports: A-Z by default, Select for categories (2026-10-19, released in v1.2.2)

- Owner: All ports (X) is now one A-Z list, no headings; Select switches to the old view by
  category and back. The selected port stays selected; the choice lasts until Port Manager
  closes (`g_by_category` in `src/main.c`). Footer "A: details  Sel: categories  B: back" /
  "Sel: A-Z". README's key table says so.
- Emulator scenarios: `catalog.scn` now also presses Select twice; `install_new_port.scn`
  reaches F-Zero X with 2 Downs (3rd in A-Z of the 18-entry catalog.json).
- Tested on the device (screenshots): both views and the switch back, same port kept.
  Onion's `sendkeys 97` needs the button held ~0.3 s: with 0.1 s Select is often lost (also
  on a game's page), the other buttons aren't.

## Five new ports (local catalog), .notfound shortcuts, one-step install (2026-10-19, released in v1.2.2)

- From the MiyooMini-Ports list, checked against the clean-ports rule (source on GitHub,
  open licence, native) and added to `catalog.local.json` (not public yet), all `playable`:
  - Frozen Bubble (mehdisadeghi/frozen-bubble-onion, GPL-2.0), Puzzle games, 3300 files;
  - Panel Attack (snyderman3000/panelattack-miyoo, MIT; LÖVE 11.5 built for ARM, the game's
    own engine, not emulation), Puzzle games;
  - Tennis Vs Zombies (gutospinelli/TennisVsZombies-MiyooMini, code MIT, the author's own
    assets), Arcade; its zip has the shortcut three times, `skip` drops the one in
    `Shortcuts/`, the one in `Roms/PORTS/` is outside what Port Manager installs;
  - Mines of Moria (mxmgorin/moria-handheld, GPL-3.0) and Monk Tower
    (mxmgorin/monktower-handheld, MIT), RPG (their zips say Action).
  - Left out for now: Petals Around the Rose (schizophreek/petals, MIT, C): its zip is an
    App (files at the root, `config.json`), so it needs a new layout.
- Installed from Port Manager on the device, each started from Onion's Ports list
  (`Emu/PORTS/launch.sh <shortcut>`): all five reach their title screens; audioserver is back
  after each.
- Release shortcuts shipped as `.notfound` (Frozen Bubble has only that) now go in as
  `.port`; when the zip has both (Panel Attack), only the `.port` is used.
- **The card is mounted `dirsync`** (Onion): every create/rename/delete is a synchronous
  directory write. 200 `mv` on the card: 3.5 s. So copying from `.pm_work/stage` was a second
  slow pass (owner: unpacking and copying should be one step):
  - files are now moved (`move_file` in `src/util.c`: rename, or copy + delete across
    filesystems), within the guard;
  - a **new game folder is moved in whole** (one rename) after the files the catalog doesn't
    install are deleted from it (`prune_cb`);
  - the progress bar redraws at most 4 times a second (every redraw waits for the panel).
  - Panel Attack, 1247 files, after the download: unpack 23.5 s + install 29.6 s before;
    19.7 s + 3.1 s now (0.5 s of it the move, the rest reading files for the manifest).
  - Updates still move file by file: v0.9.3 -> v0.9.2 -> v0.9.3, 249 files each way, ~8 s,
    with a backup before each.
  - Steps on screen: `1/3 Downloading`, `2/3 Unpacking`, `Backup` (only when something is
    replaced), `3/3 Installing`. Log: "unpacking...", "installing files..." (the emulator
    scenario `update_single` expects the new line).
  - Seen, not changed: files a newer release no longer has stay in the folder (v0.9.2 left 76).

## Removing a port: plain screen, colours, progress bar (2026-10-19, released in v1.2.2)

- Owner: the removal screen showed log lines ("(keep_data=0)", full paths). Now, like an
  install: the game's name (accent), "Shortcut removed from the Ports list.", a
  `Removing files` bar counting files (`remove_game_folder` in `src/pm.c`, file by file for
  the bar, then `remove_tree`; with "keep data" the program files are counted), the green
  "100% done" bar and a green result: "Removed, with its game folder." or "Removed. Your game
  files stay in: <dir>" (only if the folder is really still there, `pm_folder_kept`). The
  details stay in the log.
- Tested on the device with Frozen Bubble (3300 files, the owner's choice; reinstalled after).

## Two new miyoo64 games: Majora's Mask, Harvest Moon 64 (2026-10-20, catalog only, on main the same day)

- miyoo64 1.2.0 (2026-10-19) added `MajorasMask-miyoo.zip` and `HarvestMoon64-miyoo.zip`.
  Same zip layout as Ocarina of Time (`App/<dir>/`, Onion shortcut, MinUI/Apps folders that
  `skip` leaves out), so both use `app-to-ports` and the same fields. ROMs from the author's
  README (USA dumps): Majora's Mask SHA-1 `d6133ace...` (32 MB), Harvest Moon 64 `90631460...`
  (16 MB).
- Status: Majora's Mask `prerelease` (the author calls it Beta), Harvest Moon 64 `playable`.
- Category: Harvest Moon 64 goes to a new `Simulation` folder (owner's OK, 2026-10-20; added
  to the schema's enum and CATALOG.md).
- A-Z list: Harvest Moon 64 and Majora's Mask sort before Panel Attack, so
  `install_port_and_notfound` needs 14 Downs (was 12). New emulator scenario
  `install_majoras_mask` (9 Downs): installs it, checks our shortcut in Action points at the
  Ports folder, no `App/`, `Emus/` or `Apps/` left, no ROM.
- No program change: the owner installs them on the Miyoo after the catalog update from main.

## The update check, step by step (2026-10-20, released in v1.2.3)

- Owner (screenshot of the Y page): it showed catalog.local.json lines and "catalog updated"
  between the ports. Now, in order, as the owner asked: Port Manager first, then the catalog,
  then the ports.
  - First line: "Port Manager: up to date (v...)", "... is available" (green, Select updates
    it) or "updated to v..." after the restart. The old block at the bottom is gone.
  - The catalog: one line, "Catalog:" with its bar on the same line (a stage label ending in
    ':' draws inline, percentage only), then "Catalog: 2 new, 3 updated, 1 removed" or
    "up to date" (`catalog_changes` in `src/pm.c` compares entries by id with `cJSON_Compare`).
  - Then "Checking installed ports..." with the per-repo bar, and the update list.
  - catalog.local.json lines ("replaces an earlier entry", "N entries") go to the log only.
- Owner: after Port Manager updates itself, it restarts before the catalog and ports are
  checked. That was already so (`--check`); now the self-update no longer copies the zip's
  catalog.json over the card's, so the check after the restart downloads it and says what
  changed. The zip still carries it for a first install.
- No catalog.json on the card: Port Manager starts anyway (local entries only) and runs the
  check at once, Port Manager first. Before, it stopped with "missing or broken"; a broken
  file still does (`broken_catalog`).
- Emulator: `no_catalog`, `catalog_changes` (an older two-entry catalog: "1 updated,
  1 removed").

## Mario Kart 64: two ports side by side (2026-10-20, released in v1.2.4)

- miyoo64 1.2.0 ships its own `MarioKart64-miyoo.zip` (`App/MarioKart64/`). The catalog
  already had cacuracaptors' mk64-miyoomini (`mk64`, `Roms/PORTS/Games/MarioKart64`, the one on
  the owner's card). Same folder, shortcut and picture names. Owner: cacuracaptors' port is
  technically better, keep both as separate games.
- New optional catalog field `app` (app-to-ports): the zip's folder under `App/` when it isn't
  `dir`'s last part. Entry `miyoo64-mariokart64`, "Mario Kart 64 (mr-finster)", dir
  `MarioKart64-mrfinster`. With `app`, the shortcut (`<name>.port`), the picture
  (`Imgs/<name>.png`) and `GameName` go by the entry's name, and our shortcut is looked up by
  `dir`'s GameDir (before: by the App folder's name, the same thing for every other entry).
  Only entries with `app` are renamed: miyoo64's zip calls Smash Bros. "Super Smash Bros"
  (no dot) while the catalog has "Super Smash Bros.".
- Its saves: `data/` and `eeprom.bin`; game data built from the ROM: `assets.bin` (its
  README_MIYOO). The ROM stays.
- cacuracaptors' repo has no licence file (seen 2026-10-20); kept at the owner's word.
- A-Z: "Mario Kart 64 (mr-finster)" is 11th, Panel Attack 15th (`install_port_and_notfound`:
  14 Downs). Emulator scenario `install_mk64_two_ports`: a fake cacuracaptors install stays
  untouched (shortcut, picture, files) next to the new one.

## Device tests and the owner's card (2026-10-20)

- v1.2.3, on the owner's Mini Plus (updated through Port Manager's self-update, then
  `catalog.json` deleted): Port Manager started without a catalog, ran the check at once and
  showed "Port Manager: up to date (v1.2.3)", "Catalog:" with its bar, "Catalog: 25 new",
  then 8 repos checked. Start to result ~11 s, the catalog ~1 s. Filmed by dumping fb0 every
  0.5 s on the device (how: auto-memory, device testing).
- v1.2.4 (dev build deployed before the release): "Mario Kart 64 (mr-finster)" installed next
  to cacuracaptors' Mario Kart 64; theirs (folder, shortcut, picture) untouched, nothing in
  `App/`. Screenshots in `screenshots/mk64-*.png`.
- The card now:
  - Majora's Mask and Harvest Moon 64 installed (the owner, 1.2.0), with ROMs added from
    `G:\Emulacja\n64\` (SHA-1 checked on the device). Harvest Moon's dump was a byte-swapped
    v64 named `.n64`, converted to z64 with `dd conv=swab`. Not started yet.
  - Mario Kart 64 (mr-finster) installed, with `rom.z64` from `G:\Emulacja\n64\`
    (already z64, SHA-1 checked on the device). Not started yet.
  - The other miyoo64 games updated to 1.2.0 by the owner.
  - `App/PortManager/catalog.local.json` on the card still has 8 entries (5 copies of entries
    now public, plus the mk64 one); the PC copy has the 3 private ones. The next deploy fixes it.
  - PC backup of the deleted catalog: `backup/20261020-before-catalog-delete/catalog.json`.

## Prehistorik (1991): prehistorik-miyoo in the catalog (2026-11-06, catalog only, on main the same day)

- ksielick/prehistorik-miyoo: the Miyoo port of Olduvai (ksokolowski/olduvai) under its own name
  (Olduvai's name and logo are its author's marks). sdcard-root zip `Prehistorik-Miyoo-<ver>.zip`,
  Platform, playable; `backup: conf/` (play.json, quicksave); game files required in `game/`.
  Its shortcut names the program as `GameDataFile`, so it always shows; the launcher takes the
  files from `Roms/DOS/Prehistorik (1991).zip` and the DOS box art when they are on the card.
- Tried first from `catalog.local.json` with the repo private (token `ksielick/*`): the owner
  installed v0.9.11-1 and updated to v0.9.11-2 with Port Manager, both fine. Then the repo went
  public and the entry moved here; the local copies (PC, card) lost it.
- No new fields: no Port Manager release needed. A-Z list: it lands between Plants vs. Zombies
  and Quake (index 26); the scenarios walk at most to Panel Attack (22), unchanged.

