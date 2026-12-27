# HOI4 Mod Launcher

A lightweight alternative mod launcher for **Hearts of Iron IV**. Enable and
disable your mods from a clean parchment-styled interface with light and dark
themes, without the official Paradox launcher.

[![Download](https://img.shields.io/badge/download-latest%20release-blue)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)

**English** · [Español](README.es.md)

## Summary

**HOI4 Mod Launcher** is a lightweight, portable alternative to the Paradox
launcher for **Hearts of Iron IV**. Manage installed mods from a clean
interface with light and dark parchment themes: enable/disable and sort them,
save mod profiles, launch the game, track playtime and review the error log. It
is a single self-contained Windows executable — no Python install needed — and
stores its settings in `config.json` next to the exe.

---

## Download

Get **`HOI4.Mod.Launcher.exe`** from the
[latest release page](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
(Assets section). It is a single self-contained file — no Python install needed.

<details>
<summary>Direct download link</summary>

[**HOI4.Mod.Launcher.exe**](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest/download/HOI4.Mod.Launcher.exe)
(30.1 MB)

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
5. Pick the theme: **Pergamino Claro** (light, default) or **Pergamino Oscuro**
   (dark).
6. Click **Apply**.

---

## Features

- **Mod management** — scans your `mod` folder with thumbnails; enable/disable
  by clicking a row, checkbox or thumbnail; search, sort (alphabetical or
  recently played) and bulk enable/disable.
- **Right-click actions** — open the mod folder or `.mod` file, toggle it, or
  move it to the Recycle Bin with confirmation.
- **Profiles and details** — save, apply, overwrite and delete mod profiles;
  inspect version, supported game version, tags and replace paths.
- **Safe launching** — Save writes `dlc_load.json`, warns about unsaved changes,
  and Save & Launch starts HOI4; playtime and stats are tracked in Played.
  Saving preserves unknown keys, keeps a `.bak` backup and lets you disable
  installed DLCs from Settings.
- **History and errors** — Played records mods, playtime, sessions and the
  most-played mod; Errors reads, filters, groups and exports `error.log` with
  mod tags.
- **Interface** — English and Spanish, light and dark parchment themes
  (*Pergamino Claro* / *Pergamino Oscuro*), master-detail layout with a mod
  list on the left and details on the right, and a resizable window.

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

Any unknown keys already in `dlc_load.json` are preserved, and the previous
file is copied to `dlc_load.json.bak` before each save. To disable installed
DLCs, open **Settings**, select them in the DLC list, click **Apply** and then
**Save**.

That is the same file the game reads to decide which mods to load, so mods
behave exactly as if enabled from the official launcher. To return to vanilla,
delete `dlc_load.json`.

Launcher preferences (paths, language, theme), saved mod profiles, played-mods
history and playtime statistics are stored in `config.json` next to the
executable. Deleting it resets the launcher's settings and stats, not the game.

**Using with other launchers:** both write `dlc_load.json`, so avoid toggling
the same mods in both at once — the last program to save wins.

---

## Troubleshooting

- **No mods appear** — check the documents path in Settings and that your mods
  are in the `mod` folder; click **Refresh** after adding new ones.
- **"Game not found"** — set the game path in Settings to the folder containing
  `hoi4.exe`.
- **Antivirus deleted the exe** — see the SmartScreen note above.
- **Thumbnail missing** — some mods don't ship a `thumbnail.png`; a rounded
  placeholder with the mod's initials is shown instead.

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
