# AGENTS.md - Instructions for AI Agents in portmanager-miyoo

## Project overview

Port manager for the Miyoo Mini Plus (OnionOS), tests (public repo ksielick/portmanager-miyoo since 2026-10-17; commit as 153522713+ksielick@users.noreply.github.com, already set in the repo config).
Read `docs/NOTES.md` (decisions, findings, the card's state) and `docs/PLAN.md` first; keep
NOTES updated after each step. Catalog: `catalog.json`, format in `docs/CATALOG.md`.

- The owner's rules: Onion's Ports list only (never `App/`), thematic Shortcuts category
  folders, copyrighted files only through player instructions, a PC backup before changing
  the card.
- Project guideline (owner, 2026-10-20): Port Manager stays **light, clear and fast**.
  - Light: one small static binary (~550 KB), no new runtimes or helper programs, nothing left running.
  - Clear: simple screens in player terms, one status line and one bar, details in the log or under Select.
  - Fast: few network requests and card writes (the card is `dirsync`), throttled redraws; time big ports on the device.
  - Weigh every change against these three; say so when a feature would cost any of them.
- Device access and automated tools:
  - Deploy to device: `powershell -ExecutionPolicy Bypass -File tools/deploy_to_miyoo.ps1` (backs up `App/PortManager` to `backup/`, copies shortcuts/imgs to `\\192.168.0.246\Roms`, streams `App/PortManager` tar over SSH with chmod +x, removes old `portmaster`, clears `Shortcuts_cache*.db`).
  - Capture screenshot from device: `tools/screenshot_miyoo.bat` (double-click; saves to `screenshots/` and opens it) or `powershell -ExecutionPolicy Bypass -File tools/screenshot_miyoo.ps1 [out.png] [-Open]` (dumps `/dev/fb0`, converts with ffmpeg using pan offset).
  - Low-level tools (`mssh`/`mscp`, SMB share `\\192.168.0.246\Roms`) live in `G:\Emulacja\tools-miyoo\device\`.
- Repo files in English; chat with the owner in Polish.
- Shared Miyoo knowledge for all projects: the `handheld-ports` skill (`~/.claude/skills/handheld-ports/SKILL.md`: owner rules, device facts, shared tools) and its `notes/` folder (the full measured notes, the former `G:\Emulacja\miyoo.md`). Add cross-project findings there.

## Building Port Manager
To cross-compile the binary for the Miyoo Mini Plus:
```powershell
& "G:\Git\bin\sh.exe" -c "cd src && ./build.sh"
```
The cross-compiler is located at `G:\Emulacja\redriver2-miyoo\deps\arm-gnu-toolchain-13.3.rel1-mingw-w64-i686-arm-none-linux-gnueabihf\bin\arm-none-linux-gnueabihf-gcc.exe`. The build outputs `onion/App/PortManager/portmanager` (~550 KB static binary).

## Deployment to Miyoo Mini Plus
To deploy the latest version of Port Manager to the physical Miyoo device over LAN/Wi-Fi:
```powershell
powershell -ExecutionPolicy Bypass -File tools/deploy_to_miyoo.ps1
```
This automated script:
1. Verifies connectivity to the Miyoo Mini Plus at `192.168.0.246`.
2. Creates an automatic verified PC backup in `backup/<timestamp>-before-deploy/portmanager-backup.tar`.
3. Copies `~Port Manager.miyoocmd` and `~Port Manager.png` to `\\192.168.0.246\Roms` (or SSH fallback).
4. Streams `onion/App/PortManager/` tar over SSH into `/mnt/SDCARD/App/PortManager/`, sets `chmod +x` on binaries and scripts, and deletes any old `portmaster` binary.
5. Clears OnionOS list cache (`/mnt/SDCARD/Roms/PORTS/Shortcuts/*cache*.db`).

## Capturing Screenshot from Miyoo Mini Plus
To capture a real-time framebuffer screenshot from the device:
```powershell
powershell -ExecutionPolicy Bypass -File tools/screenshot_miyoo.ps1 [out.png]
```
This dumps `/dev/fb0`, queries the pan offset, and converts to PNG using `ffmpeg`.

## Project Guideline: Light, Clear, Fast
The owner's guideline (2026-10-20): Port Manager stays **light, clear and fast**.
- **Light:** one small static binary (~550 KB). No new runtimes or helper programs, and nothing left running after it exits.
- **Clear:** simple screens in player terms, with one status line and one bar. Details go to the log or under Select.
- **Fast:** few network requests and few card writes (the card is mounted `dirsync`, so each create, rename or delete costs a directory write). Throttle redraws, and time big ports on the device.
- Weigh every change against these three. Say so when a feature would cost any of them.

## UI Conventions & Architecture
1. **Inline Color Escapes**:
   - `src/gfx.h` defines `CLR_TEXT`, `CLR_DIM`, `CLR_ACCENT`, `CLR_GOOD`, `CLR_WARN`, `CLR_BAD` as control codes `\x01`..`\x06`.
   - `gfx_text()` switches color on the fly without incrementing `x` or visible column counters.
   - `lines_add()` tracks the active color code across line-wraps and ignores control bytes when measuring line width against `COLS` (37 cols).
2. **Details Screen (`details()`)**:
   - Header: title on left, port category on right in `C_DIM`.
   - Labels padded to 11 characters (`Installed: `, `Latest:    `, `Location:  `, `ROM:       `, `Files:     `, `Source:    `, `Instructions:`).
   - `Latest` highlighted in amber `CLR_WARN` if unchecked (`not checked (A:check)`) or update available (`%s (update available)`), and green `CLR_GOOD` if up-to-date.
   - Button mapping: `A` performs the primary action (`A:check` when unchecked or up-to-date, `A:update` / `A:install` when available); `Y` restores; `X` uninstalls; `Start` plays it (`pm_launch()`: Onion's `cmd_to_run.sh` + `/tmp/quick_switch`, the game on top of `Roms/recentlist.json`, then Port Manager exits; see NOTES "Start on a game's page").
3. **Download Progress Bar**:
   - ASCII progress bar (`[====>  ]  54%  1.0/1.8 MB`) appears as an inline line in the progress log right under `downloading ...`.
   - Updates in place via `Lines progress` and remains permanently in the scrollable log at 100% after download finishes.
4. **ROM & Built Game Data**:
   - Ports may define `built` in `data` (e.g. Mario Kart 64: `["dc_data/setup.ok", "dc_data/romdata.bin"]`).
   - If a port uncompresses/builds game assets and deletes `rom.z64` on first launch, `check_data()` checks if `built` files exist before reporting `p->rom` as missing.
   - Built folders (e.g. `dc_data/`) are protected as game data in `is_data_file()`.
5. **Lessons (2026-10-19)**:
   - The card is FAT: every file is `rwxrwxrwx`. Never use the exec bit to tell program from data. That once deleted F-Zero X's ROM and saves on "remove, keep data". In `is_data_file()` the catalog's data rules come before any guess about code.
   - Progress output: details go to the log only (`say_log`), and the screen shows one status line (`on_stage` + one bar). Nothing may draw after `gfx_close()`, so call `progress_stop()` first.
   - Releases (from v1.2.0, +0.0.1 each): bump `PM_VERSION` (`src/pm.h`) and `onion/App/PortManager/.pm_version`, write `docs/releases/<tag>.md` in plain language for players, then tag. The release workflow checks the tag and publishes that file as the notes.
   - Every feature has an emulator scenario (`miyoo/emu/scenarios/`). Add or extend one with each change. Setup and assertion directives are listed in `docs/NOTES.md`. The emulator runs only in CI here (no local Python/qemu), so read `contact.png` from the run's artifacts.
6. **Lessons (2026-10-20)**:
   - **Changing `catalog.json`** (an entry added, renamed, moved or removed):
     - update the README's "## Ports" list and the category table in `docs/CATALOG.md` in the same commit;
     - scenarios find a port in the All ports list with `goto <frame> "<name>"`, never by counted Downs, so new entries don't shift them.
   - **Scenarios must not pin an upstream version.** Assert what changed (e.g. "no longer the card's 1.1.2"), not "1.1.x": `update_port` broke when miyoo64 released 1.2.0.
   - **Every device fetches `catalog.json` from main.** An entry that needs new program code (a new field) goes public only with the release:
     - test it from `catalog.local.json` on the console;
     - run the emulator on a branch (`gh workflow run emu-test.yml --ref <branch>`);
     - push main and the tag together.
   - **The check page (Y) is ordered:** Port Manager, then the catalog, then the ports.
     - A stage label ending in `:` ("Catalog:") draws its bar on the same line.
     - `refresh_catalog()` reports what changed.
     - Port Manager starts without a `catalog.json` and downloads it, but a broken one still stops it.
   - **Self-update keeps the card's `catalog.json`.** The check after the restart downloads it. Releases before v1.2.3 still copy the zip's.
   - **Two ports of one game** use the `app` field: their own `dir`, and the shortcut, picture and `GameName` go by the entry's name. Only `app` entries are renamed, since zips' names don't always match the catalog's ("Super Smash Bros" vs "Super Smash Bros.").

## Commit Guidelines
- Commit as: `153522713+ksielick@users.noreply.github.com` (configured in repo config).
- Repo documentation and code in English; chat with owner in Polish.

## Keeping the rule files small
- Rule files (`AGENTS.md`, `.agents/rules/*.md`, the skill's `SKILL.md`) stay under 24,000 bytes (aim for 23,500: CRLF adds bytes); Antigravity truncates anything larger. Each project has one rule file, `AGENTS.md`, read by every agent; `CLAUDE.md` holds only the line `@AGENTS.md`, and there is no `GEMINI.md`. New detailed rules and lessons go into the right file of the `handheld-ports` skill (`notes/` or `ports/`), not into a rule file. Edit the skill only in `~/.claude/skills/handheld-ports`, then `git commit` in that folder: the commit refreshes Gemini's read-only copies (`~/.gemini/skills`, `~/.gemini/config/skills`).
