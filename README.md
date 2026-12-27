# HOI4 Mod Launcher

A lightweight alternative mod launcher for **Hearts of Iron IV**. Enable and
disable your mods from a clean dark-themed interface, without the official
Paradox launcher.

[![Download](https://img.shields.io/badge/download-latest%20release-blue)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)

**English** · [Español](README.es.md)

## Summary

**HOI4 Mod Launcher** is a lightweight, portable alternative to the Paradox
launcher for **Hearts of Iron IV**. Manage installed mods from a clean dark
interface: enable/disable and sort them, save mod profiles, launch the game,
track playtime and review the error log. It is a single self-contained Windows
executable — no Python install needed — and stores its settings in
`config.json` next to the exe.

---

## Download

Get **`HOI4.Mod.Launcher.exe`** from the
[latest release page](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
(Assets section). It is a single self-contained file — no Python install needed.

<details>
<summary>Direct download link</summary>

[**HOI4.Mod.Launcher.exe**](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest/download/HOI4.Mod.Launcher.exe)
(29.1 MB)

</details>

**First launch (SmartScreen / antivirus):** the executable is not code-signed,
so Windows may show *"Windows protected your PC"* → **More info** → **Run
anyway**. Some antivirus tools flag PyInstaller bundles as false positives; add
an exclusion if it gets quarantined.

**Where to put it:** anywhere writable (Desktop, Documents). Avoid
`C:\Program Files`, since the launcher saves `config.json` next to the exe.

---

## Setup

Most installs work out of the box. To change something:

1. Open the launcher and click **Settings** (top-right).
2. Set the **HOI4 Documents path** (default:
   `Documents\Paradox Interactive\Hearts of Iron IV`).
3. Set the **Game path** — folder containing `hoi4.exe` or the full exe path.
   Common Steam locations are checked automatically.
4. Pick **English** or **Spanish**.
5. Click **Apply**.

---

## Features

- **Mod detection** — scans your HOI4 `mod` folder and lists every installed
  mod with its thumbnail.
- **Fast toggling** — click the checkbox, thumbnail, or row to enable/disable a
  mod.
- **Sorting** — order the mod list alphabetically or by recently played;
  sort the Played history by play date or alphabetically.
- **Search and bulk actions** — search mods by name and enable/disable every
  matching mod in one click.
- **Right-click menu** — right-click any mod to open its folder or `.mod`
  file, toggle it, or move it to the Recycle Bin (with confirmation).
- **Mod profiles** — save your current selection under a name (e.g.
  "Multiplayer", "Vanilla+") and apply it later with one click. Stored in
  `config.json`.
- **Mod details** — click any mod to see its version, supported game version,
  tags, and replace paths.
- **Save configuration** — writes your selection to `dlc_load.json` so the game
  loads those mods on startup. The Save button shows `*` while there are
  unsaved changes.
- **Save & Launch** — save the current selection and start the game in one
  click.
- **Unsaved-change protection** — warns before closing with unsaved changes,
  and offers to save first when launching.
- **Launch the game** — start HOI4 straight from the launcher.
- **Played mods history and playtime** — a second tab remembers every mod you
  launched with its last-played date, total playtime and session count, and
  shows overall stats: total playtime, sessions and most-played mod. Each
  game session is timed from launch until `hoi4.exe` exits.
- **Error log viewer** — a third tab reads `logs/error.log`, filters script,
  GFX or missing-asset errors, groups repeated lines with counters (most
  frequent first), tags each error with the mod it belongs to, and exports the
  current view to a text file.
- **Bilingual** — English and Spanish, switchable at any time.
- **Resizable layout** — drag the divider between the mod list and details
  panel.

---

## How it works

The launcher only **reads** your mod list and **writes one config file**. It
never modifies your saves or game files. The only time it touches your mods is
when you explicitly choose **Move to Recycle Bin**, which sends them to the
Windows Recycle Bin so they can be restored.

1. Scans `.mod` files in
   `Documents\Paradox Interactive\Hearts of Iron IV\mod\`.
2. You tick the mods you want.
3. **Save** writes them to `dlc_load.json`:

```json
{
  "enabled_mods": [
    "mod/The Fire Rises.mod",
    "mod/Another Mod.mod"
  ],
  "disabled_dlcs": []
}
```

That is the same file the game reads to decide which mods to load, so mods
behave exactly as if enabled from the official launcher. To return to vanilla,
delete `dlc_load.json`.

Launcher preferences (paths, language), saved mod profiles, played-mods history
and playtime statistics are stored in `config.json` next to the executable.
Deleting it resets the launcher's settings and stats, not the game.

**Using with other launchers:** both write `dlc_load.json`, so avoid toggling
the same mods in both at once — the last program to save wins.

---

## Troubleshooting

- **No mods appear** — check the documents path in Settings and that your mods
  are in the `mod` folder; click **Refresh** after adding new ones.
- **"Game not found"** — set the game path in Settings to the folder containing
  `hoi4.exe`.
- **Antivirus deleted the exe** — see the SmartScreen note above.
- **Thumbnail missing** — some mods don't ship a `thumbnail.png`; the name is
  shown without an image.

---

## Building from source

<details>
<summary>For developers</summary>

Requires Python 3.8+ and Pillow:

```
pip install Pillow
python hoi4_launcher.py
```

Build a standalone executable with **`build.bat`** (Windows), which installs
PyInstaller and outputs `dist/HOI4 Mod Launcher.exe`:

```
pyinstaller --onefile --noconsole --name "HOI4 Mod Launcher" \
    --icon assets/icon.ico \
    --add-data "assets/logo.png;assets" \
    --add-data "assets/icon.ico;assets" \
    --exclude-module unittest --exclude-module email \
    --exclude-module http --exclude-module xml --exclude-module pydoc \
    hoi4_launcher.py
```

When frozen, the app resolves its data directory from the executable's location
instead of `__file__`, so settings persist between runs. The header wordmark
lives in `assets/logo.png` and the square exe/window icon in `assets/icon.ico`;
both are bundled into the exe with `--add-data`.

</details>

---

## Contributing

Issues and pull requests are welcome. If you find a mod that doesn't display
correctly, please include the contents of its `.mod` file.

## License

Free to use and modify.
