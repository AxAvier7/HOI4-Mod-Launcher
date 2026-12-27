#!/usr/bin/env python3
"""HOI4 Mod Launcher - Alternativo"""

import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageTk

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

CONFIG_PATH = BASE_DIR / "config.json"


def resource_path(*parts):
    """Path to a bundled data file, both from source and from a frozen exe."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = BASE_DIR
    return base.joinpath(*parts)


DEFAULT_DOCS = Path.home() / "Documents" / "Paradox Interactive" / "Hearts of Iron IV"
MOD_DIR_NAME = "mod"
JSON_NAME = "dlc_load.json"
THUMBS_DIR_NAME = "thumbs"
LOG_DIR_NAME = "logs"
LOG_FILE_NAME = "error.log"

MAX_LOG_LINES = 5000
MAX_LOG_BYTES = 5 * 1024 * 1024

THUMB_SIZE = 36
BIG_THUMB_SIZE = 76
PLAYTIME_POLL_INTERVAL = 1.0
DEFAULT_THEME = "parchment_light"

THEMES = {
    "parchment_light": {
        "name": {"es": "Pergamino Claro", "en": "Light Parchment"},
        "bg": "#EFE8D8",
        "panel": "#F8F3E7",
        "field": "#F4ECDD",
        "row": "#F6F0E3",
        "button": "#DDD0B5",
        "button_active": "#D0C0A2",
        "border": "#C4B494",
        "accent": "#9B2C2C",
        "accent_active": "#7F2020",
        "accent2": "#B7791F",
        "text": "#2B241C",
        "muted": "#6E6253",
        "selected": "#F3E2B8",
        "tab_inactive": "#F4EDDD",
        "on_accent": "#FFF8EC",
        "log_bg": "#F4ECDD",
        "log_text": "#2B241C",
        "log_err": "#9B2C2C",
        "log_warn": "#8A5A12",
        "log_mod": "#2F5D8A",
        "log_count": "#9B2C2C",
    },
    "parchment_dark": {
        "name": {"es": "Pergamino Oscuro", "en": "Dark Parchment"},
        "bg": "#17130F",
        "panel": "#211C16",
        "field": "#1B1611",
        "row": "#1D1813",
        "button": "#2E2720",
        "button_active": "#3C3328",
        "border": "#443A2D",
        "accent": "#D14B42",
        "accent_active": "#B53A32",
        "accent2": "#D6A243",
        "text": "#F0E6D2",
        "muted": "#A99B86",
        "selected": "#3B2C1C",
        "tab_inactive": "#1E1914",
        "on_accent": "#FFF8EC",
        "log_bg": "#120F0C",
        "log_text": "#E8DFCE",
        "log_err": "#F27D72",
        "log_warn": "#E3B55C",
        "log_mod": "#8FB8E8",
        "log_count": "#E58B7F",
    },
}


def _hex_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def _mix_hex(a, b, t):
    ca, cb = _hex_rgb(a), _hex_rgb(b)
    c = tuple(round(ca[i] * (1 - t) + cb[i] * t) for i in range(3))
    return "#%02x%02x%02x" % c


def _initials(name):
    words = [w for w in re.split(r"[^A-Za-z0-9]+", name or "") if w]
    if not words:
        return "?"
    if len(words) == 1:
        return words[0][:2].upper()
    return "".join(w[0] for w in words[:3]).upper()

LOCALES = {
    "es": {
        "settings": "Configuración",
        "save": "Guardar",
        "refresh": "Actualizar",
        "launch_game": "Lanzar Juego",
        "save_launch": "Guardar y lanzar",
        "unsaved_title": "Cambios sin guardar",
        "unsaved_close_msg": "Tienes cambios sin guardar.\n¿Cerrar de todas formas?",
        "unsaved_launch_msg": "Tienes cambios sin guardar.\n\nSi: guardar y lanzar\nNo: lanzar sin guardar\nCancelar: volver",
        "mods_enabled": "Mods habilitados",
        "saved_title": "Guardado",
        "saved_msg": "Configuracion guardada.\n{0} mod(s) habilitado(s).",
        "dlcs_label": "DLCs desactivados (clic para marcar):",
        "dlcs_hint": "Marca los DLCs que quieras desactivar. Pulsa Aplicar y luego Guardar.",
        "dlcs_none": "No se encontraron DLCs en la carpeta del juego.",
        "error_title": "Error",
        "save_error": "No se pudo guardar:\n{0}",
        "launch_error": "No se pudo lanzar el juego:\n{0}",
        "game_not_found_title": "Juego no encontrado",
        "game_not_found_msg": "No se encontro hoi4.exe.\nConfigura la ruta del juego en Configuracion.",
        "docs_path_label": "Ruta documentos HOI4:",
        "game_path_label": "Ruta del juego (carpeta o exe):",
        "browse": "Examinar...",
        "browse_docs_title": "Seleccionar carpeta de documentos HOI4",
        "browse_game_title": "Seleccionar carpeta del juego HOI4",
        "apply": "Aplicar",
        "cancel": "Cancelar",
        "language": "Idioma:",
        "theme": "Tema:",
        "version": "Versión",
        "supported": "Soportado",
        "replace_paths": "Reemplaza rutas",
        "tags": "Tags",
        "file_label": "Archivo",
        "selected_mod": "Seleccionado",
        "playtime_label": "Tiempo jugado",
        "more_paths": "...+{0} más",
        "search_placeholder": "Buscar mods...",
        "select_hint": "Selecciona un mod",
        "no_mods": "No se encontraron mods en la carpeta mod.",
        "no_mods_detail": "Haz clic en Actualizar despues de anyadir mods.",
        "tab_mods": "Mods",
        "tab_played": "Jugados",
        "no_played": "Aun no has jugado ningun mod.",
        "no_played_detail": "Los mods que habilites y lances apareceran aqui.",
        "played_at": "Jugado",
        "clear_history": "Limpiar historial",
        "stats_none": "Aún no hay tiempo de juego registrado.",
        "stats_summary": "Tiempo total: {0}  |  Sesiones: {1}  |  Más jugado: {2} ({3})",
        "stats_summary_simple": "Tiempo total: {0}  |  Sesiones: {1}",
        "stats_in_progress": "En curso",
        "stats_active_suffix": "  |  En curso: {0}",
        "duration_label": "Duración",
        "duration_none": "Sin registrar",
        "sessions_label": "Sesiones",
        "tab_logs": "Errores",
        "log_reload": "Recargar",
        "log_open_folder": "Abrir carpeta",
        "log_filter_hint": "Filtrar:",
        "log_no_file": "No se encontro error.log.",
        "log_no_file_detail": "Lanza el juego al menos una vez y pulsa Recargar.\nRuta: {0}",
        "log_empty": "El registro esta vacio.",
        "log_read_error": "No se pudo leer el registro.",
        "log_stats": "{0} lineas | {1} | modificado {2}",
        "log_filtered": "{0} de {1} lineas",
        "log_stats_grouped": "{0} lineas ({1} grupos) | {2} | modificado {3}",
        "log_filtered_grouped": "{0} de {1} lineas ({2} grupos)",
        "log_export": "Exportar...",
        "log_group": "Agrupar repetidos",
        "log_export_title": "Exportar registro",
        "log_export_default": "error_filtrado.txt",
        "log_export_empty": "No hay lineas para exportar.",
        "log_export_done": "Registro exportado:\n{0}\n({1} lineas)",
        "sort_label": "Ordenar:",
        "sort_alpha": "Alfabético (A-Z)",
        "sort_played": "Jugados recientemente",
        "sort_recent": "Recientes primero",
        "search_label": "Buscar:",
        "enable_all": "Activar todos",
        "disable_all": "Desactivar todos",
        "no_match": "Ningun mod coincide con el filtro.",
        "profiles": "Perfiles:",
        "profile_apply": "Aplicar",
        "profile_save": "Guardar...",
        "profile_update": "Sobrescribir",
        "profile_delete": "Eliminar",
        "profile_save_title": "Guardar perfil",
        "profile_name_prompt": "Nombre del perfil:",
        "profile_overwrite_title": "Sobrescribir perfil",
        "profile_overwrite_msg": "Ya existe el perfil '{0}'.\n¿Sobrescribirlo?",
        "profile_delete_title": "Eliminar perfil",
        "profile_delete_msg": "¿Eliminar el perfil '{0}'?",
        "profile_select_title": "Perfiles",
        "profile_select_msg": "Selecciona un perfil primero.",
        "profile_applied_title": "Perfil aplicado",
        "profile_applied_msg": "Se aplico el perfil '{0}', pero {1} mod(s) del perfil no estan instalados.",
        "ctx_open_folder": "Abrir en carpeta",
        "ctx_open_mod_file": "Abrir archivo .mod",
        "ctx_enable": "Activar mod",
        "ctx_disable": "Desactivar mod",
        "ctx_delete": "Enviar a la papelera...",
        "mod_folder_missing": "No se encontro la carpeta o archivo:\n{0}",
        "delete_title": "Enviar a la papelera",
        "delete_confirm_folder": "¿Enviar el mod '{0}' a la papelera de reciclaje?\n\nSe enviaran:\n- {1}\n- {2}\n\nPodras restaurarlos desde la papelera de reciclaje.",
        "delete_confirm_file": "¿Enviar el mod '{0}' a la papelera de reciclaje?\n\nSe enviara:\n- {1}\n\nLa carpeta del mod no esta dentro de la carpeta mod y no se tocara.\nPodras restaurarlo desde la papelera de reciclaje.",
        "delete_error": "No se pudo enviar todo a la papelera:\n{0}",
    },
    "en": {
        "settings": "Settings",
        "save": "Save",
        "refresh": "Refresh",
        "launch_game": "Launch Game",
        "save_launch": "Save & Launch",
        "unsaved_title": "Unsaved changes",
        "unsaved_close_msg": "You have unsaved changes.\nClose anyway?",
        "unsaved_launch_msg": "You have unsaved changes.\n\nYes: save and launch\nNo: launch without saving\nCancel: go back",
        "mods_enabled": "Mods enabled",
        "saved_title": "Saved",
        "saved_msg": "Configuration saved.\n{0} mod(s) enabled.",
        "dlcs_label": "Disabled DLCs (click to select):",
        "dlcs_hint": "Select the DLCs to disable. Click Apply, then Save.",
        "dlcs_none": "No DLCs found in the game folder.",
        "error_title": "Error",
        "save_error": "Could not save:\n{0}",
        "launch_error": "Could not launch the game:\n{0}",
        "game_not_found_title": "Game not found",
        "game_not_found_msg": "hoi4.exe not found.\nConfigure the game path in Settings.",
        "docs_path_label": "HOI4 Documents path:",
        "game_path_label": "Game path (folder or exe):",
        "browse": "Browse...",
        "browse_docs_title": "Select HOI4 documents folder",
        "browse_game_title": "Select HOI4 game folder",
        "apply": "Apply",
        "cancel": "Cancel",
        "language": "Language:",
        "theme": "Theme:",
        "version": "Version",
        "supported": "Supported",
        "replace_paths": "Replace paths",
        "tags": "Tags",
        "file_label": "File",
        "selected_mod": "Selected",
        "playtime_label": "Playtime",
        "more_paths": "...+{0} more",
        "search_placeholder": "Search mods...",
        "select_hint": "Select a mod",
        "no_mods": "No mods found in mod folder.",
        "no_mods_detail": "Click Refresh after adding mods.",
        "tab_mods": "Mods",
        "tab_played": "Played",
        "no_played": "You haven't played any mod yet.",
        "no_played_detail": "Mods you enable and launch will appear here.",
        "played_at": "Played",
        "clear_history": "Clear history",
        "stats_none": "No playtime recorded yet.",
        "stats_summary": "Total playtime: {0}  |  Sessions: {1}  |  Most played: {2} ({3})",
        "stats_summary_simple": "Total playtime: {0}  |  Sessions: {1}",
        "stats_in_progress": "In progress",
        "stats_active_suffix": "  |  In progress: {0}",
        "duration_label": "Duration",
        "duration_none": "Not recorded",
        "sessions_label": "Sessions",
        "tab_logs": "Errors",
        "log_reload": "Reload",
        "log_open_folder": "Open folder",
        "log_filter_hint": "Filter:",
        "log_no_file": "error.log not found.",
        "log_no_file_detail": "Run the game at least once, then click Reload.\nPath: {0}",
        "log_empty": "The log is empty.",
        "log_read_error": "Could not read the log.",
        "log_stats": "{0} lines | {1} | modified {2}",
        "log_filtered": "{0} of {1} lines",
        "log_stats_grouped": "{0} lines ({1} groups) | {2} | modified {3}",
        "log_filtered_grouped": "{0} of {1} lines ({2} groups)",
        "log_export": "Export...",
        "log_group": "Group repeats",
        "log_export_title": "Export log",
        "log_export_default": "filtered_errors.txt",
        "log_export_empty": "No lines to export.",
        "log_export_done": "Log exported:\n{0}\n({1} lines)",
        "sort_label": "Sort:",
        "sort_alpha": "Alphabetical (A-Z)",
        "sort_played": "Recently played",
        "sort_recent": "Most recent first",
        "search_label": "Search:",
        "enable_all": "Enable all",
        "disable_all": "Disable all",
        "no_match": "No mods match the filter.",
        "profiles": "Profiles:",
        "profile_apply": "Apply",
        "profile_save": "Save...",
        "profile_update": "Overwrite",
        "profile_delete": "Delete",
        "profile_save_title": "Save profile",
        "profile_name_prompt": "Profile name:",
        "profile_overwrite_title": "Overwrite profile",
        "profile_overwrite_msg": "Profile '{0}' already exists.\nOverwrite it?",
        "profile_delete_title": "Delete profile",
        "profile_delete_msg": "Delete profile '{0}'?",
        "profile_select_title": "Profiles",
        "profile_select_msg": "Select a profile first.",
        "profile_applied_title": "Profile applied",
        "profile_applied_msg": "Profile '{0}' applied, but {1} mod(s) in it are not installed.",
        "ctx_open_folder": "Open in folder",
        "ctx_open_mod_file": "Open .mod file",
        "ctx_enable": "Enable mod",
        "ctx_disable": "Disable mod",
        "ctx_delete": "Move to Recycle Bin...",
        "mod_folder_missing": "Folder or file not found:\n{0}",
        "delete_title": "Move to Recycle Bin",
        "delete_confirm_folder": "Move mod '{0}' to the Recycle Bin?\n\nThese will be moved:\n- {1}\n- {2}\n\nYou can restore them from the Recycle Bin.",
        "delete_confirm_file": "Move mod '{0}' to the Recycle Bin?\n\nThis will be moved:\n- {1}\n\nThe mod folder is outside the mod directory and will not be touched.\nYou can restore it from the Recycle Bin.",
        "delete_error": "Could not move everything to the Recycle Bin:\n{0}",
    },
}


def load_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def load_dlc_load(path):
    """Reads dlc_load.json as a dict, returning {} if missing or invalid."""
    path = Path(path)
    if not path.is_file():
        return {}
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def dlc_string_list(value):
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item]


def _dlc_entry_norm(value):
    text = str(value).strip().replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    return text.casefold()


def dlc_entry_matches(entry, key):
    norm_entry = _dlc_entry_norm(entry)
    norm_key = _dlc_entry_norm(key)
    if not norm_entry or not norm_key:
        return False
    if norm_entry == norm_key:
        return True
    return norm_entry.rsplit("/", 1)[-1] == norm_key.rsplit("/", 1)[-1]


def dedupe_dlc_entries(entries):
    result = []
    seen = set()
    for entry in entries:
        norm = _dlc_entry_norm(entry)
        if not norm or norm in seen:
            continue
        seen.add(norm)
        result.append(entry)
    return result


def write_dlc_load(path, enabled_mods, disabled_dlcs):
    """Safely writes dlc_load.json.

    Keeps unknown top-level keys from the existing file, copies the previous
    file to a .bak backup, and replaces the file atomically via a temp file.
    """
    path = Path(path)
    data = load_dlc_load(path)
    data["enabled_mods"] = list(enabled_mods)
    data["disabled_dlcs"] = list(disabled_dlcs)

    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".bak"))

    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp",
                                    dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def scan_dlcs(game_dir):
    """Finds DLC descriptors in the game's dlc folder."""
    if not game_dir:
        return []
    dlc_dir = Path(game_dir) / "dlc"
    if not dlc_dir.is_dir():
        return []
    found = []
    for path in sorted(dlc_dir.glob("*.dlc"), key=lambda p: p.name.casefold()):
        name = path.stem
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            match = re.search(r'^\s*name\s*=\s*"([^"]*)"', text, re.M)
            if match and match.group(1).strip():
                name = match.group(1).strip()
        except Exception:
            pass
        found.append({"key": f"dlc/{path.name}", "name": name})
    found.sort(key=lambda d: (d["name"].casefold(), d["key"].casefold()))
    return found


def clean_path(p):
    """Strip quotes and whitespace from a path string."""
    return p.strip().strip('"').strip("'")


def parse_mod_file(filepath):
    info = {
        "name": filepath.stem,
        "version": "",
        "supported_version": "",
        "path": "",
        "tags": [],
        "replace_paths": [],
        "filepath": str(filepath),
    }
    try:
        text = filepath.read_text(encoding="utf-8-sig")
    except Exception:
        return info

    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        if line.startswith("tags") and "=" in line:
            tag_lines = []
            if "{" in line:
                content = line.split("{", 1)[1]
                if "}" in content:
                    content = content.split("}")[0]
                    for t in content.split('"'):
                        t = t.strip()
                        if t:
                            tag_lines.append(t)
                else:
                    i += 1
                    while i < len(lines):
                        tl = lines[i].strip()
                        if "}" in tl:
                            content = tl.split("}")[0]
                            for t in content.split('"'):
                                t = t.strip()
                                if t:
                                    tag_lines.append(t)
                            break
                        for t in tl.split('"'):
                            t = t.strip()
                            if t:
                                tag_lines.append(t)
                        i += 1
            info["tags"] = tag_lines
            i += 1
            continue

        if "=" in line:
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"')
            if key.startswith("replace_path"):
                info["replace_paths"].append(val)
            elif key in ("name", "version", "supported_version", "path"):
                info[key] = val
        i += 1

    return info


def scan_mods(mod_dir):
    mods = []
    if not mod_dir.exists():
        return mods
    for f in sorted(mod_dir.glob("*.mod")):
        info = parse_mod_file(f)
        info["key"] = "mod/" + f.name
        info["thumbnail"] = _find_thumbnail(mod_dir, info)
        mods.append(info)
    return mods


def _find_thumbnail(mod_dir, info):
    mod_folder = info.get("path", "").rstrip("/")
    if not mod_folder:
        mod_folder = f"mod/{info['name']}"
    for ext in ("thumbnail.png", "thumbnail.jpg", "thumbnail.gif"):
        p = mod_dir.parent / mod_folder / ext
        if p.exists():
            return str(p)
    return None


def _thumb_file_name(key, src_path):
    """Builds a safe, collision-free filename for a cached thumbnail."""
    ext = Path(src_path).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"):
        ext = ".png"
    digest = hashlib.sha1(key.encode("utf-8", "replace")).hexdigest()[:12]
    return f"{digest}{ext}"


def _format_time(ts):
    try:
        return time.strftime("%Y-%m-%d %H:%M", time.localtime(float(ts)))
    except Exception:
        return ""


def _format_duration(seconds):
    try:
        total = max(0, int(round(float(seconds))))
    except (TypeError, ValueError):
        return ""
    if total < 60:
        return f"{total}s"
    minutes = total // 60
    if minutes < 60:
        secs = total % 60
        return f"{minutes}m {secs:02d}s" if secs else f"{minutes}m"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}h {minutes:02d}m" if minutes else f"{hours}h"
    days, hours = divmod(hours, 24)
    return f"{days}d {hours}h" if hours else f"{days}d"


def send_to_recycle_bin(paths):
    """Moves files/folders to the Windows Recycle Bin.

    Returns a list of error messages; an empty list means success.
    """
    items = []
    seen = set()
    for raw in paths:
        if not raw:
            continue
        p = Path(raw)
        if not p.exists():
            continue
        resolved = str(p.resolve())
        key = os.path.normcase(resolved)
        if key in seen:
            continue
        seen.add(key)
        items.append(resolved)
    if not items:
        return []
    if os.name != "nt":
        return ["Moving items to the Recycle Bin is only supported on Windows."]
    try:
        import ctypes
        from ctypes import wintypes

        class SHFILEOPSTRUCTW(ctypes.Structure):
            _fields_ = [
                ("hwnd", wintypes.HWND),
                ("wFunc", wintypes.UINT),
                ("pFrom", wintypes.LPCWSTR),
                ("pTo", wintypes.LPCWSTR),
                ("fFlags", wintypes.WORD),
                ("fAnyOperationsAborted", wintypes.BOOL),
                ("hNameMappings", ctypes.c_void_p),
                ("lpszProgressTitle", wintypes.LPCWSTR),
            ]

        FO_DELETE = 3
        FOF_SILENT = 0x0004
        FOF_NOCONFIRMATION = 0x0010
        FOF_ALLOWUNDO = 0x0040
        FOF_NOERRORUI = 0x0400

        path_list = "\0".join(items) + "\0\0"
        from_buf = ctypes.create_unicode_buffer(path_list)
        op = SHFILEOPSTRUCTW()
        op.hwnd = None
        op.wFunc = FO_DELETE
        op.pFrom = ctypes.cast(from_buf, wintypes.LPCWSTR)
        op.pTo = None
        op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI
        result = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
        if result != 0:
            return [f"SHFileOperationW failed (error {result})"]
        if op.fAnyOperationsAborted:
            return ["The recycle operation was aborted."]
        return []
    except Exception as e:
        return [str(e)]


def _on_wheel(event):
    if event.num == 4:
        return -1
    if event.num == 5:
        return 1
    delta = event.delta
    if abs(delta) >= 120:
        return int(-1 * (delta / 120))
    return -1 if delta > 0 else 1


class ModLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("HOI4 Mod Launcher")
        self.root.geometry("1180x720")
        self.root.minsize(980, 620)
        self._set_window_icon()

        self.config = load_config()
        self.lang = self.config.get("language", "es")
        theme = self.config.get("theme")
        self.theme_key = theme if theme in THEMES else DEFAULT_THEME
        self.pal = THEMES[self.theme_key]
        self.root.configure(bg=self.pal["bg"])
        self.docs_path = Path(self.config.get("docs_path", str(DEFAULT_DOCS)))
        self.game_path = self.config.get("game_path", "")
        self.mod_dir = self.docs_path / MOD_DIR_NAME
        self.dlc_path = self.docs_path / JSON_NAME
        self.logs_path = self.docs_path / LOG_DIR_NAME / LOG_FILE_NAME

        self.mods = []
        self.enabled_vars = {}
        self._saved_mods = set()
        self.disabled_dlcs = []
        self._saved_disabled_dlcs = []
        self.current_detail_idx = None
        self._thumb_cache = {}
        self._played_thumb_cache = {}
        self._mod_row_widgets = {}
        self._played_row_widgets = []
        self._list_canvases = []
        self.active_tab = "mods"
        self._logo_photo = None
        self.thumbs_dir = BASE_DIR / THUMBS_DIR_NAME

        profiles = self.config.get("profiles")
        if not isinstance(profiles, dict):
            profiles = {}
        self.profiles = {
            str(name): [str(k) for k in keys]
            for name, keys in profiles.items() if isinstance(keys, list)
        }
        self.config["profiles"] = self.profiles

        self.played_items = []
        self.played_thumb_refs = []
        self.current_played_idx = None
        self._played_loaded = False
        self._active_sessions = []
        self._config_lock = threading.RLock()
        self._session_events = queue.Queue()

        self._log_raw = ""
        self._log_loaded = False
        self._log_display_lines = []

        self.config_window = None
        sort_mods = self.config.get("sort_mods")
        self.mods_sort_mode = sort_mods if sort_mods in ("alpha", "played") else "alpha"
        sort_played = self.config.get("sort_played")
        self.played_sort_mode = sort_played if sort_played in ("recent", "alpha") else "recent"

        self._build_ui()
        self._load_mods()
        self._update_played_stats()
        self._poll_session_events()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def t(self, key):
        return LOCALES.get(self.lang, LOCALES["es"]).get(key, key)

    def _on_wheel(self, event):
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        while widget is not None:
            if isinstance(widget, tk.Canvas) and widget in self._list_canvases:
                if widget.winfo_ismapped():
                    widget.yview_scroll(_on_wheel(event), "units")
                return "break"
            try:
                widget = widget.master
            except Exception:
                return None
        return None

    def _set_window_icon(self):
        ico = resource_path("assets", "icon.ico")
        try:
            if ico.is_file():
                self.root.iconbitmap(default=str(ico))
        except Exception:
            pass

    @staticmethod
    def _ui_font_file(bold=True):
        windir = os.environ.get("WINDIR", r"C:\Windows")
        names = ["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
        for name in names:
            path = Path(windir) / "Fonts" / name
            if path.is_file():
                return str(path)
        return None

    def _pil_font(self, px, bold=True):
        path = self._ui_font_file(bold)
        if path:
            try:
                return ImageFont.truetype(path, max(6, int(px)))
            except Exception:
                pass
        return ImageFont.load_default()

    def _make_badge(self, size=46):
        pal = self.pal
        scale = 4
        s = size * scale
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, s - 1, s - 1), radius=round(s * 0.23),
                            fill=pal["accent"])
        f_big = self._pil_font(s * 0.33, True)
        f_small = self._pil_font(s * 0.082, True)
        d.text((s / 2, s * 0.38), "HOI4", font=f_big, fill=pal["on_accent"], anchor="mm")
        line_y = s * 0.61
        d.line([(s * 0.2, line_y), (s * 0.8, line_y)], fill=pal["on_accent"],
               width=max(1, round(s * 0.022)))
        d.text((s / 2, s * 0.77), "MOD LAUNCHER", font=f_small,
               fill=pal["on_accent"], anchor="mm")
        img = img.resize((size, size), Image.LANCZOS)
        return ImageTk.PhotoImage(img)

    def _button(self, parent, text, command, kind="secondary", size=10, px=13, py=7):
        pal = self.pal
        if kind == "primary":
            bg, fg = pal["accent"], pal["on_accent"]
            active_bg, active_fg = pal["accent_active"], pal["on_accent"]
            border = pal["accent"]
        elif kind == "ghost":
            bg, fg = pal["bg"], pal["muted"]
            active_bg, active_fg = pal["panel"], pal["text"]
            border = pal["border"]
        else:
            bg, fg = pal["button"], pal["text"]
            active_bg, active_fg = pal["button_active"], pal["text"]
            border = pal["border"]
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=active_bg, activeforeground=active_fg,
                         disabledforeground=pal["muted"],
                         font=("Segoe UI", size, "bold"), relief="flat", bd=0,
                         highlightthickness=1, highlightbackground=border,
                         highlightcolor=border, padx=px, pady=py,
                         cursor="hand2", takefocus=0)

    def _styled_entry(self, parent, var, width=20, font_size=10, pady=6,
                      bg=None, holder_bg=None):
        pal = self.pal
        bg = bg or pal["field"]
        parent_bg = holder_bg or parent.cget("bg")
        holder = tk.Frame(parent, bg=bg, highlightthickness=1,
                          highlightbackground=pal["border"],
                          highlightcolor=pal["accent"], bd=0)
        entry = tk.Entry(holder, textvariable=var, bg=bg, fg=pal["text"],
                         insertbackground=pal["text"], relief="flat", bd=0,
                         highlightthickness=0, font=("Segoe UI", font_size),
                         width=width)
        entry.pack(fill="both", expand=True, padx=8, pady=pady)

        def on_focus_in(_e):
            holder.configure(highlightbackground=pal["accent"])

        def on_focus_out(_e):
            holder.configure(highlightbackground=pal["border"])

        entry.bind("<FocusIn>", on_focus_in, add="+")
        entry.bind("<FocusOut>", on_focus_out, add="+")
        holder.bind("<Button-1>", lambda e: entry.focus_set())
        holder._parent_bg = parent_bg
        return holder, entry

    def _search_entry(self, parent, var, placeholder, width=20):
        pal = self.pal
        holder, entry = self._styled_entry(parent, var, width=width, pady=5)
        placeholder_lbl = tk.Label(holder, text=placeholder, bg=pal["field"],
                                   fg=pal["muted"], font=("Segoe UI", 10),
                                   bd=0, cursor="xterm")
        placeholder_lbl.bind("<Button-1>", lambda e: entry.focus_set())

        def update_placeholder(_e=None):
            try:
                focused = entry.focus_get() == entry
            except Exception:
                focused = False
            if var.get() or focused:
                placeholder_lbl.place_forget()
            else:
                placeholder_lbl.place(x=10, rely=0.5, anchor="w")

        var.trace_add("write", lambda *a: update_placeholder())
        entry.bind("<FocusIn>", lambda e: update_placeholder(), add="+")
        entry.bind("<FocusOut>", lambda e: update_placeholder(), add="+")
        self._search_placeholder = placeholder_lbl
        self._update_search_placeholder = update_placeholder
        update_placeholder()
        return holder, entry

    def _draw_checkbox(self, canvas, checked, bg):
        pal = self.pal
        canvas.delete("all")
        canvas.configure(bg=bg)
        s = 20
        if checked:
            canvas.create_rectangle(2, 2, s - 2, s - 2, fill=pal["accent"],
                                    outline=pal["accent"], width=1)
            canvas.create_line(6, 10, 9, 13, 14, 7, fill=pal["on_accent"],
                               width=2, capstyle="round", joinstyle="round")
        else:
            canvas.create_rectangle(2, 2, s - 2, s - 2, fill=bg,
                                    outline=pal["border"], width=2)

    def _make_check(self, parent, var, command, bg=None):
        bg = bg or self.pal["panel"]
        canvas = tk.Canvas(parent, width=20, height=20, bg=bg,
                           highlightthickness=0, bd=0, cursor="hand2")
        def toggle(_e=None):
            var.set(not var.get())
            self._draw_checkbox(canvas, var.get(), bg)
            if command:
                command()
        canvas.bind("<Button-1>", toggle)
        self._draw_checkbox(canvas, var.get(), bg)
        return canvas

    def _styled_checkbox(self, parent, text, var, command, bg=None, font_size=9):
        pal = self.pal
        bg = bg or pal["panel"]
        frame = tk.Frame(parent, bg=bg, cursor="hand2")
        canvas = self._make_check(frame, var, command, bg=bg)
        canvas.pack(side="left")
        label = tk.Label(frame, text=text, bg=bg, fg=pal["text"],
                         font=("Segoe UI", font_size))
        label.pack(side="left", padx=(6, 0))
        for w in (frame, label):
            w.bind("<Button-1>", lambda e: canvas.event_generate("<Button-1>", x=2, y=2))
        return frame, canvas, label

    def _make_thumb_photo(self, thumb_path, size, bg, name):
        pal = self.pal
        base = Image.new("RGB", (size, size), bg)
        img = None
        if thumb_path:
            try:
                img = Image.open(thumb_path).convert("RGB")
            except Exception:
                img = None
        if img is not None:
            try:
                img = ImageOps.fit(img, (size, size), Image.LANCZOS)
            except Exception:
                img = img.resize((size, size), Image.LANCZOS)
        else:
            fill = _mix_hex(pal["button"], pal["panel"], 0.25)
            img = Image.new("RGB", (size, size), fill)
            d = ImageDraw.Draw(img)
            fnt = self._pil_font(max(9, int(size * 0.34)), True)
            d.text((size / 2, size / 2), _initials(name), font=fnt,
                   fill=pal["text"], anchor="mm")
        radius = max(4, round(size * 0.18))
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1),
                                               radius=radius, fill=255)
        base.paste(img, (0, 0), mask)
        ImageDraw.Draw(base).rounded_rectangle(
            (0, 0, size - 1, size - 1), radius=radius,
            outline=_mix_hex(pal["border"], pal["panel"], 0.25), width=1)
        return ImageTk.PhotoImage(base)

    def _get_mod_thumb(self, idx, size, bg):
        key = (idx, size, bg)
        if key not in self._thumb_cache:
            mod = self.mods[idx]
            self._thumb_cache[key] = self._make_thumb_photo(
                mod.get("thumbnail"), size, bg, mod.get("name", ""))
        return self._thumb_cache[key]

    def _get_played_thumb(self, idx, size, bg, thumb_path, name):
        key = (idx, size, bg, thumb_path or "", name)
        if key not in self._played_thumb_cache:
            self._played_thumb_cache[key] = self._make_thumb_photo(
                thumb_path, size, bg, name)
        return self._played_thumb_cache[key]

    def _configure_ttk(self):
        pal = self.pal
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Theme.TCombobox", fieldbackground=pal["field"],
                        background=pal["button"], foreground=pal["text"],
                        arrowcolor=pal["muted"], bordercolor=pal["border"],
                        lightcolor=pal["button"], darkcolor=pal["button"],
                        selectbackground=pal["field"], selectforeground=pal["text"],
                        padding=(8, 5))
        style.map("Theme.TCombobox",
                  fieldbackground=[("readonly", pal["field"]), ("disabled", pal["panel"])],
                  foreground=[("readonly", pal["text"]), ("disabled", pal["muted"])],
                  selectbackground=[("readonly", pal["field"])],
                  selectforeground=[("readonly", pal["text"])],
                  background=[("readonly", pal["button"]),
                              ("active", pal["button_active"]),
                              ("disabled", pal["panel"])],
                  arrowcolor=[("readonly", pal["muted"])],
                  bordercolor=[("focus", pal["accent"])])
        for orient in ("Vertical", "Horizontal"):
            style.configure(f"{orient}.TScrollbar", background=pal["button"],
                            troughcolor=pal["panel"], bordercolor=pal["panel"],
                            arrowcolor=pal["muted"], lightcolor=pal["button"],
                            darkcolor=pal["button"], relief="flat")
            style.map(f"{orient}.TScrollbar",
                      background=[("active", pal["button_active"])])
        self.root.option_add("*TCombobox*Listbox.background", pal["field"])
        self.root.option_add("*TCombobox*Listbox.foreground", pal["text"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", pal["selected"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", pal["text"])
        self.root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))

    def _panel_card(self, parent):
        return tk.Frame(parent, bg=self.pal["panel"], highlightthickness=1,
                        highlightbackground=self.pal["border"], bd=0)

    def _build_ui(self):
        pal = self.pal
        self.root.configure(bg=pal["bg"])
        self._list_canvases = []
        self._mod_row_widgets = {}
        self._played_row_widgets = []
        self._thumb_cache.clear()
        self._played_thumb_cache.clear()
        self._configure_ttk()

        self._build_header()
        self._build_tab_bar()

        self.page_host = tk.Frame(self.root, bg=pal["bg"])
        self.pages = {
            "mods": tk.Frame(self.page_host, bg=pal["bg"]),
            "played": tk.Frame(self.page_host, bg=pal["bg"]),
            "logs": tk.Frame(self.page_host, bg=pal["bg"]),
        }
        self._build_mods_page(self.pages["mods"])
        self._build_played_page(self.pages["played"])
        self._build_logs_page(self.pages["logs"])

        self._build_bottom_bar()
        self.page_host.pack(fill="both", expand=True)

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.bind_all(seq, self._on_wheel)

        self._mod_menu = tk.Menu(self.root, tearoff=0, bg=pal["panel"],
                                 fg=pal["text"], activebackground=pal["accent"],
                                 activeforeground=pal["on_accent"],
                                 activeborderwidth=0, bd=0, font=("Segoe UI", 10))
        self._refresh_sort_controls()
        if self.active_tab not in self.pages:
            self.active_tab = "mods"
        self._show_tab(self.active_tab)

    def _build_header(self):
        pal = self.pal
        header = tk.Frame(self.root, bg=pal["bg"])
        header.pack(fill="x", padx=18, pady=(12, 8))
        self._logo_photo = self._make_badge(46)
        tk.Label(header, image=self._logo_photo, bg=pal["bg"], bd=0).pack(side="left")
        word = tk.Frame(header, bg=pal["bg"])
        word.pack(side="left", padx=(10, 0))
        tk.Label(word, text="HOI4", bg=pal["bg"], fg=pal["text"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(word, text="M O D   L A U N C H E R", bg=pal["bg"], fg=pal["muted"],
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        settings_wrap = tk.Frame(header, bg=pal["border"], bd=0)
        settings_wrap.pack(side="right")
        self.btn_settings = self._button(settings_wrap, self.t("settings"),
                                         self._open_config, kind="ghost", size=9,
                                         px=13, py=6)
        self.btn_settings.configure(highlightthickness=0)
        self.btn_settings.pack(padx=1, pady=1)

    def _build_tab_bar(self):
        pal = self.pal
        bar = tk.Frame(self.root, bg=pal["bg"])
        bar.pack(fill="x", padx=18, pady=(2, 10))
        self.tab_buttons = {}
        self.tab_underlines = {}
        for name, key in (("mods", "tab_mods"), ("played", "tab_played"), ("logs", "tab_logs")):
            holder = tk.Frame(bar, bg=pal["bg"])
            holder.pack(side="left", padx=(0, 8))
            btn = tk.Button(holder, text=self.t(key),
                            command=lambda n=name: self._show_tab(n),
                            relief="flat", bd=0, highlightthickness=0,
                            font=("Segoe UI", 10, "bold"), padx=18, pady=7,
                            cursor="hand2", takefocus=0)
            btn.pack(fill="x")
            underline = tk.Frame(holder, height=3)
            underline.pack(fill="x")
            self.tab_buttons[name] = btn
            self.tab_underlines[name] = underline
        self._style_tabs()

    def _style_tabs(self):
        pal = self.pal
        active = getattr(self, "active_tab", "mods")
        for name, btn in getattr(self, "tab_buttons", {}).items():
            if name == active:
                btn.configure(bg=pal["button"], fg=pal["text"],
                              activebackground=pal["button"],
                              activeforeground=pal["text"])
                self.tab_underlines[name].configure(bg=pal["accent"])
            else:
                btn.configure(bg=pal["tab_inactive"], fg=pal["muted"],
                              activebackground=pal["selected"],
                              activeforeground=pal["text"])
                self.tab_underlines[name].configure(bg=pal["tab_inactive"])

    def _show_tab(self, name):
        if name not in getattr(self, "pages", {}):
            name = "mods"
        self.active_tab = name
        for page in self.pages.values():
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)
        self._style_tabs()
        self._on_tab_selected(name)

    def _build_bottom_bar(self):
        pal = self.pal
        bottom = tk.Frame(self.root, bg=pal["bg"])
        bottom.pack(side="bottom", fill="x", padx=18, pady=(6, 12))
        tk.Frame(bottom, bg=pal["border"], height=1).pack(fill="x", pady=(0, 10))
        row = tk.Frame(bottom, bg=pal["bg"])
        row.pack(fill="x")
        self.btn_save = self._button(row, self.t("save"), self._save, size=10, px=22, py=8)
        self.btn_save.pack(side="left", padx=(0, 8))
        self.btn_save_launch = self._button(row, self.t("save_launch"),
                                            self._save_and_launch, kind="primary",
                                            size=10, px=22, py=8)
        self.btn_save_launch.pack(side="left", padx=(0, 8))
        self.btn_refresh = self._button(row, self.t("refresh"), self._load_mods,
                                        size=10, px=18, py=8)
        self.btn_refresh.pack(side="left", padx=(0, 8))
        self.btn_launch = self._button(row, self.t("launch_game"), self._launch_game,
                                       size=10, px=18, py=8)
        self.btn_launch.pack(side="left")
        self.status_var = tk.StringVar(value=f"{self.t('mods_enabled')}: 0 / 0")
        tk.Label(row, textvariable=self.status_var, bg=pal["bg"], fg=pal["muted"],
                 font=("Segoe UI", 9)).pack(side="right")

    def _build_mods_page(self, page):
        pal = self.pal
        page.grid_columnconfigure(0, weight=72, minsize=600)
        page.grid_columnconfigure(1, weight=28, minsize=290)
        page.grid_rowconfigure(0, weight=1)
        left = self._panel_card(page)
        left.grid(row=0, column=0, sticky="nsew", padx=(18, 8), pady=(0, 4))
        right = self._build_detail_card(page)
        right["frame"].grid(row=0, column=1, sticky="nsew", padx=(8, 18), pady=(0, 4))
        self.main_panel = right
        self._set_detail_placeholder(right, self.t("select_hint"))

        bar = tk.Frame(left, bg=pal["panel"])
        bar.pack(fill="x", padx=14, pady=(12, 8))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._on_filter_change())
        search_holder, self.search_entry = self._search_entry(
            bar, self.search_var, self.t("search_placeholder"), width=18)
        search_holder.pack(side="left")
        self.mods_sort_var = tk.StringVar()
        self.mods_sort_combo = ttk.Combobox(bar, textvariable=self.mods_sort_var,
                                            state="readonly", width=24,
                                            style="Theme.TCombobox", font=("Segoe UI", 9))
        self.mods_sort_combo.pack(side="left", padx=(8, 0), ipady=2)
        self.mods_sort_combo.bind("<<ComboboxSelected>>", self._on_mods_sort_change)
        self.btn_disable_all = self._button(bar, self.t("disable_all"),
                                            lambda: self._set_all_enabled(False),
                                            size=9, px=10, py=6)
        self.btn_disable_all.pack(side="right")
        self.btn_enable_all = self._button(bar, self.t("enable_all"),
                                           lambda: self._set_all_enabled(True),
                                           size=9, px=10, py=6)
        self.btn_enable_all.pack(side="right", padx=(0, 6))

        pbar = tk.Frame(left, bg=pal["panel"])
        pbar.pack(side="bottom", fill="x", padx=14, pady=(4, 12))
        self.profile_label = tk.Label(pbar, text=self.t("profiles"), bg=pal["panel"],
                                      fg=pal["text"], font=("Segoe UI", 9, "bold"))
        self.profile_label.pack(side="left")
        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(pbar, textvariable=self.profile_var,
                                          state="readonly", width=15,
                                          style="Theme.TCombobox", font=("Segoe UI", 9))
        self.profile_combo.pack(side="left", padx=(6, 8), ipady=1)
        self.btn_profile_apply = self._button(pbar, self.t("profile_apply"),
                                              self._apply_profile, size=9, px=9, py=5)
        self.btn_profile_apply.pack(side="left", padx=(0, 5))
        self.btn_profile_save = self._button(pbar, self.t("profile_save"),
                                             self._save_profile_dialog, size=9, px=9, py=5)
        self.btn_profile_save.pack(side="left", padx=(0, 5))
        self.btn_profile_update = self._button(pbar, self.t("profile_update"),
                                               self._update_profile, size=9, px=9, py=5)
        self.btn_profile_update.pack(side="left", padx=(0, 5))
        self.btn_profile_delete = self._button(pbar, self.t("profile_delete"),
                                               self._delete_profile, size=9, px=9, py=5)
        self.btn_profile_delete.pack(side="left")

        list_wrap = tk.Frame(left, bg=pal["panel"])
        list_wrap.pack(fill="both", expand=True, padx=(10, 4), pady=(0, 2))
        canvas = tk.Canvas(list_wrap, bg=pal["panel"], highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(list_wrap, orient="vertical", command=canvas.yview,
                                  style="Vertical.TScrollbar")
        mod_frame = tk.Frame(canvas, bg=pal["panel"])
        mod_frame.bind("<Configure>",
                       lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=mod_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>",
                    lambda e, c=canvas, cw=canvas_window: c.itemconfig(cw, width=e.width))
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._list_canvases.append(canvas)
        self.main_panel.update({"canvas": canvas, "mod_frame": mod_frame})
        self._refresh_profile_controls()

    def _build_detail_card(self, parent):
        pal = self.pal
        card = self._panel_card(parent)
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(4, weight=1)

        header = tk.Frame(card, bg=pal["panel"])
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 12))
        thumb = tk.Label(header, bg=pal["panel"], bd=0)
        thumb.pack(side="left", anchor="n")
        info = tk.Frame(header, bg=pal["panel"])
        info.pack(side="left", fill="x", expand=True, padx=(12, 0))
        title = tk.Label(info, text=self.t("select_hint"), bg=pal["panel"],
                         fg=pal["text"], font=("Segoe UI", 13, "bold"),
                         anchor="w", justify="left")
        title.pack(fill="x", anchor="w")
        sub1 = tk.Label(info, text="", bg=pal["panel"], fg=pal["muted"],
                        font=("Segoe UI", 9), anchor="w", justify="left")
        sub2 = tk.Label(info, text="", bg=pal["panel"], fg=pal["muted"],
                        font=("Segoe UI", 9), anchor="w", justify="left")
        sub1.pack(fill="x", pady=(6, 0))
        sub2.pack(fill="x")

        tk.Frame(card, bg=pal["border"], height=1).grid(
            row=1, column=0, sticky="ew", padx=18)
        info_frame = tk.Frame(card, bg=pal["panel"])
        info_frame.grid(row=2, column=0, sticky="ew", padx=18, pady=(12, 0))
        info_frame.grid_columnconfigure(1, weight=1)
        paths_frame = tk.Frame(card, bg=pal["panel"])
        paths_frame.grid(row=3, column=0, sticky="ew", padx=18, pady=(12, 0))

        footer = tk.Frame(card, bg=pal["panel"])
        footer.grid(row=6, column=0, sticky="ew")
        tk.Frame(footer, bg=pal["border"], height=1).pack(fill="x", padx=18, pady=(8, 10))
        stats_row = tk.Frame(footer, bg=pal["panel"])
        stats_row.pack(fill="x", padx=18, pady=(0, 16))
        col1 = tk.Frame(stats_row, bg=pal["panel"])
        col1.pack(side="left", fill="x", expand=True)
        cap1 = tk.Label(col1, text=self.t("playtime_label"), bg=pal["panel"],
                        fg=pal["muted"], font=("Segoe UI", 8), anchor="w")
        cap1.pack(fill="x", anchor="w")
        val1 = tk.Label(col1, text="", bg=pal["panel"], fg=pal["accent"],
                        font=("Segoe UI", 13, "bold"), anchor="w")
        val1.pack(fill="x", anchor="w", pady=(2, 0))
        col2 = tk.Frame(stats_row, bg=pal["panel"])
        col2.pack(side="left", fill="x", expand=True)
        cap2 = tk.Label(col2, text=self.t("sessions_label"), bg=pal["panel"],
                        fg=pal["muted"], font=("Segoe UI", 8), anchor="w")
        cap2.pack(fill="x", anchor="w")
        val2 = tk.Label(col2, text="", bg=pal["panel"], fg=pal["text"],
                        font=("Segoe UI", 13, "bold"), anchor="w")
        val2.pack(fill="x", anchor="w", pady=(2, 0))

        panel = {
            "frame": card, "thumb": thumb, "title": title, "sub1": sub1, "sub2": sub2,
            "info_frame": info_frame, "paths_frame": paths_frame,
            "footer": footer, "stat_duration": val1, "stat_sessions": val2,
            "stat_duration_caption": cap1, "stat_sessions_caption": cap2,
            "thumb_cache": {}, "wrap_labels": [],
        }

        def on_resize(event):
            title_wrap = max(100, event.width - 36 - BIG_THUMB_SIZE - 12 - 6)
            title.configure(wraplength=title_wrap)
            sub1.configure(wraplength=title_wrap)
            sub2.configure(wraplength=title_wrap)
            for lbl, offset in panel.get("wrap_labels", []):
                lbl.configure(wraplength=max(80, event.width - offset))

        panel["on_resize"] = on_resize
        card.bind("<Configure>", on_resize, add="+")
        return panel

    def _set_detail_placeholder(self, panel, title, info=""):
        self._set_detail(panel, title, sub_lines=[], info_rows=[], replace_paths=[],
                         thumb_path=None, name="?", stats=None, placeholder_info=info)

    def _set_detail(self, panel, title, sub_lines=None, info_rows=None,
                    replace_paths=None, thumb_path=None, name="",
                    stats=None, placeholder_info=""):
        pal = self.pal
        panel["title"].configure(text=title)
        subs = list(sub_lines or [])
        for key, line in (("sub1", subs[0] if len(subs) > 0 else ""),
                          ("sub2", subs[1] if len(subs) > 1 else "")):
            lbl = panel[key]
            if line:
                lbl.configure(text=line)
                if key == "sub1":
                    lbl.pack(fill="x", pady=(6, 0))
                else:
                    lbl.pack(fill="x")
            else:
                lbl.pack_forget()

        bg = pal["panel"]
        tkey = (thumb_path or "", name, BIG_THUMB_SIZE, bg)
        pic = panel["thumb_cache"].get(tkey)
        if pic is None:
            pic = self._make_thumb_photo(thumb_path, BIG_THUMB_SIZE, bg, name)
            panel["thumb_cache"].clear()
            panel["thumb_cache"][tkey] = pic
        panel["thumb"].configure(image=pic)
        panel["thumb"].image = pic

        info_frame = panel["info_frame"]
        for w in info_frame.winfo_children():
            w.destroy()
        panel["wrap_labels"] = []
        if placeholder_info:
            lbl = tk.Label(info_frame, text=placeholder_info, bg=pal["panel"],
                           fg=pal["muted"], font=("Segoe UI", 9), anchor="nw",
                           justify="left")
            lbl.grid(row=0, column=0, columnspan=2, sticky="w")
            panel["wrap_labels"].append((lbl, 40))
        else:
            for r, (key, val) in enumerate(list(info_rows or [])):
                tk.Label(info_frame, text=key, bg=pal["panel"], fg=pal["muted"],
                         font=("Segoe UI", 9, "bold"), anchor="nw",
                         justify="left").grid(row=r, column=0, sticky="nw",
                                             padx=(0, 14), pady=2)
                v = tk.Label(info_frame, text=val, bg=pal["panel"], fg=pal["text"],
                             font=("Segoe UI", 9), anchor="nw", justify="left")
                v.grid(row=r, column=1, sticky="nw", pady=2)
                panel["wrap_labels"].append((v, 36 + 84))

        pf = panel["paths_frame"]
        for w in pf.winfo_children():
            w.destroy()
        paths = list(replace_paths or [])
        if paths:
            tk.Label(pf, text=f"{self.t('replace_paths')} ({len(paths)}):",
                     bg=pal["panel"], fg=pal["text"],
                     font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
            shown = paths[:8]
            lines = ["  " + p for p in shown]
            if len(paths) > len(shown):
                lines.append("  " + self.t("more_paths").format(len(paths) - len(shown)))
            plabel = tk.Label(pf, text="\n".join(lines), bg=pal["panel"],
                              fg=pal["muted"], font=("Segoe UI", 9),
                              anchor="nw", justify="left")
            plabel.pack(fill="x", pady=(6, 0))
            panel["wrap_labels"].append((plabel, 36 + 6))
            pf.grid()
        else:
            pf.grid_remove()

        if stats is not None:
            panel["stat_duration"].configure(text=stats[0])
            panel["stat_sessions"].configure(text=stats[1])
            panel["footer"].grid()
        else:
            panel["footer"].grid_remove()

        try:
            width = panel["frame"].winfo_width()
            if width > 1:
                panel["on_resize"](type("E", (), {"width": width})())
        except Exception:
            pass

    def _build_played_page(self, page):
        pal = self.pal
        page.grid_columnconfigure(0, weight=72, minsize=600)
        page.grid_columnconfigure(1, weight=28, minsize=290)
        page.grid_rowconfigure(2, weight=1)

        top = tk.Frame(page, bg=pal["bg"])
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=18, pady=(0, 4))
        self.btn_clear_history = self._button(top, self.t("clear_history"),
                                              self._clear_history, size=9, px=12, py=6)
        self.btn_clear_history.pack(side="left")
        self.played_sort_var = tk.StringVar()
        self.played_sort_combo = ttk.Combobox(top, textvariable=self.played_sort_var,
                                              state="readonly", width=19,
                                              style="Theme.TCombobox", font=("Segoe UI", 9))
        self.played_sort_combo.pack(side="right", ipady=1)
        self.played_sort_combo.bind("<<ComboboxSelected>>", self._on_played_sort_change)
        self.played_sort_label = tk.Label(top, text=self.t("sort_label"), bg=pal["bg"],
                                          fg=pal["muted"], font=("Segoe UI", 9))
        self.played_sort_label.pack(side="right", padx=(0, 6))

        self.played_stats_label = tk.Label(page, text="", bg=pal["bg"], fg=pal["muted"],
                                           font=("Segoe UI", 9), anchor="w",
                                           justify="left")
        self.played_stats_label.grid(row=1, column=0, columnspan=2, sticky="ew",
                                     padx=20, pady=(0, 8))

        left = self._panel_card(page)
        left.grid(row=2, column=0, sticky="nsew", padx=(18, 8), pady=(0, 4))
        right = self._build_detail_card(page)
        right["frame"].grid(row=2, column=1, sticky="nsew", padx=(8, 18), pady=(0, 4))
        self.played_panel = right
        self._set_detail_placeholder(right, self.t("select_hint"))

        list_wrap = tk.Frame(left, bg=pal["panel"])
        list_wrap.pack(fill="both", expand=True, padx=6, pady=8)
        canvas = tk.Canvas(list_wrap, bg=pal["panel"], highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(list_wrap, orient="vertical", command=canvas.yview,
                                  style="Vertical.TScrollbar")
        mod_frame = tk.Frame(canvas, bg=pal["panel"])
        mod_frame.bind("<Configure>",
                       lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=mod_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>",
                    lambda e, c=canvas, cw=canvas_window: c.itemconfig(cw, width=e.width))
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._list_canvases.append(canvas)
        self.played_panel.update({"canvas": canvas, "mod_frame": mod_frame})

    def _build_logs_page(self, page):
        pal = self.pal
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(0, weight=1)
        card = self._panel_card(page)
        card.grid(row=0, column=0, sticky="nsew", padx=18, pady=(0, 4))

        top = tk.Frame(card, bg=pal["panel"])
        top.pack(fill="x", padx=14, pady=(12, 8))
        self.btn_log_reload = self._button(top, self.t("log_reload"), self._load_log,
                                           size=9, px=10, py=6)
        self.btn_log_reload.pack(side="left", padx=(0, 6))
        self.btn_log_folder = self._button(top, self.t("log_open_folder"),
                                           self._open_log_folder, size=9, px=10, py=6)
        self.btn_log_folder.pack(side="left", padx=(0, 6))
        self.btn_log_export = self._button(top, self.t("log_export"), self._export_log,
                                           size=9, px=10, py=6)
        self.btn_log_export.pack(side="left", padx=(0, 8))
        self.log_group_var = tk.BooleanVar(value=True)
        group_frame, self.log_group_check, self.log_group_label = self._styled_checkbox(
            top, self.t("log_group"), self.log_group_var, self._render_log,
            bg=pal["panel"], font_size=9)
        group_frame.pack(side="left", padx=(4, 0))

        self.log_filter_var = tk.StringVar()
        self.log_filter_var.trace_add("write", lambda *a: self._render_log())
        filter_holder, self.log_filter_entry = self._styled_entry(
            top, self.log_filter_var, width=20, font_size=9, pady=5)
        filter_holder.pack(side="right")
        self.log_filter_label = tk.Label(top, text=self.t("log_filter_hint"),
                                         bg=pal["panel"], fg=pal["muted"],
                                         font=("Segoe UI", 9))
        self.log_filter_label.pack(side="right", padx=(0, 6))

        wrap = tk.Frame(card, bg=pal["panel"])
        wrap.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        self.log_text = tk.Text(wrap, bg=pal["log_bg"], fg=pal["log_text"],
                                insertbackground=pal["text"],
                                selectbackground=pal["selected"],
                                selectforeground=pal["text"],
                                font=("Consolas", 9), wrap="none", state="disabled",
                                relief="flat", bd=0, highlightthickness=0,
                                padx=10, pady=8)
        yscroll = ttk.Scrollbar(wrap, orient="vertical", command=self.log_text.yview,
                                style="Vertical.TScrollbar")
        xscroll = ttk.Scrollbar(wrap, orient="horizontal", command=self.log_text.xview,
                                style="Horizontal.TScrollbar")
        self.log_text.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.log_text.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        self.log_text.tag_configure("err", foreground=pal["log_err"])
        self.log_text.tag_configure("warn", foreground=pal["log_warn"])
        self.log_text.tag_configure("mod", foreground=pal["log_mod"])
        self.log_text.tag_configure("count", foreground=pal["log_count"])
        self.log_text.tag_raise("mod")
        self.log_text.tag_raise("count")
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.log_text.bind(seq, self._scroll_log, add="+")

        self.log_status = tk.Label(card, text="", bg=pal["panel"], fg=pal["muted"],
                                   font=("Segoe UI", 9), anchor="w")
        self.log_status.pack(fill="x", padx=14, pady=(0, 10))

    def _refresh_profile_controls(self):
        names = list(self.profiles.keys())
        self.profile_combo["values"] = names
        self.profile_combo.config(state="readonly" if names else "disabled")
        if names:
            if self.profile_var.get() not in names:
                self.profile_var.set(names[0])
            state = "normal"
        else:
            self.profile_var.set("")
            state = "disabled"
        for btn in (self.btn_profile_apply, self.btn_profile_update, self.btn_profile_delete):
            btn.config(state=state)

    def _get_selected_profile(self):
        name = self.profile_var.get()
        return name if name in self.profiles else None

    def _store_current_profile(self, name):
        self.profiles[name] = [
            self.mods[idx]["key"]
            for idx, var in sorted(self.enabled_vars.items()) if var.get()
        ]
        self.config["profiles"] = self.profiles
        try:
            save_config(self.config)
        except Exception as e:
            messagebox.showerror(self.t("error_title"), self.t("save_error").format(e))
            return False
        self._refresh_profile_controls()
        self.profile_var.set(name)
        return True

    def _apply_profile(self):
        name = self._get_selected_profile()
        if not name:
            messagebox.showwarning(self.t("profile_select_title"), self.t("profile_select_msg"))
            return
        keys = set(self.profiles.get(name, []))
        for idx, var in self.enabled_vars.items():
            var.set(self.mods[idx]["key"] in keys)
        self._update_status()
        installed = {mod["key"] for mod in self.mods}
        missing = [k for k in keys if k not in installed]
        if missing:
            messagebox.showinfo(self.t("profile_applied_title"),
                                self.t("profile_applied_msg").format(name, len(missing)))

    def _prompt_profile_name(self):
        pal = self.pal
        dialog = tk.Toplevel(self.root)
        dialog.title(self.t("profile_save_title"))
        dialog.configure(bg=pal["bg"])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        width, height = 500, 250
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + max(0, (self.root.winfo_width() - width) // 2)
        y = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - height) // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")

        result = {"name": None}
        name_var = tk.StringVar()

        def confirm(_event=None):
            result["name"] = name_var.get()
            dialog.destroy()

        def cancel(_event=None):
            dialog.destroy()

        body = tk.Frame(dialog, bg=pal["bg"])
        body.pack(fill="both", expand=True, padx=26, pady=(24, 20))

        tk.Label(body, text=self.t("profile_name_prompt"), bg=pal["bg"],
                 fg=pal["text"], font=("Segoe UI", 13, "bold")).pack(anchor="w")
        entry_holder, entry = self._styled_entry(body, name_var, width=40,
                                                 font_size=14, pady=8)
        entry_holder.pack(fill="x", pady=(12, 22))

        buttons = tk.Frame(body, bg=pal["bg"])
        buttons.pack(side="bottom", fill="x")
        save_btn = self._button(buttons, self.t("save"), confirm, kind="primary",
                                size=11, px=28, py=10)
        save_btn.pack(side="right")
        cancel_btn = self._button(buttons, self.t("cancel"), cancel,
                                  size=11, px=24, py=10)
        cancel_btn.pack(side="right", padx=(0, 10))

        dialog.protocol("WM_DELETE_WINDOW", cancel)
        dialog.bind("<Return>", confirm)
        dialog.bind("<Escape>", cancel)
        dialog.grab_set()
        entry.focus_set()
        dialog.wait_window()
        return result["name"]

    def _save_profile_dialog(self):
        name = self._prompt_profile_name()
        if name is None:
            return
        name = name.strip()
        if not name:
            return
        if name in self.profiles:
            if not messagebox.askyesno(self.t("profile_overwrite_title"),
                                       self.t("profile_overwrite_msg").format(name)):
                return
        self._store_current_profile(name)

    def _update_profile(self):
        name = self._get_selected_profile()
        if not name:
            messagebox.showwarning(self.t("profile_select_title"), self.t("profile_select_msg"))
            return
        if not messagebox.askyesno(self.t("profile_overwrite_title"),
                                   self.t("profile_overwrite_msg").format(name)):
            return
        self._store_current_profile(name)

    def _delete_profile(self):
        name = self._get_selected_profile()
        if not name:
            messagebox.showwarning(self.t("profile_select_title"), self.t("profile_select_msg"))
            return
        if not messagebox.askyesno(self.t("profile_delete_title"),
                                   self.t("profile_delete_msg").format(name)):
            return
        self.profiles.pop(name, None)
        self.config["profiles"] = self.profiles
        try:
            save_config(self.config)
        except Exception as e:
            messagebox.showerror(self.t("error_title"), self.t("save_error").format(e))
            return
        self._refresh_profile_controls()

    def _on_mods_sort_change(self, event=None):
        mode = "played" if self.mods_sort_combo.current() == 1 else "alpha"
        if mode == self.mods_sort_mode:
            return
        self.mods_sort_mode = mode
        self.config["sort_mods"] = mode
        try:
            save_config(self.config)
        except Exception:
            pass
        self._render_mod_rows(reset_scroll=True)

    def _on_played_sort_change(self, event=None):
        mode = "alpha" if self.played_sort_combo.current() == 1 else "recent"
        if mode == self.played_sort_mode:
            return
        self.played_sort_mode = mode
        self.config["sort_played"] = mode
        try:
            save_config(self.config)
        except Exception:
            pass
        self._reload_played_preserving_selection()

    def _refresh_sort_controls(self):
        prefix = self.t("sort_label") + " "
        self.mods_sort_combo["values"] = [prefix + self.t("sort_alpha"),
                                          prefix + self.t("sort_played")]
        self.mods_sort_var.set(prefix + (self.t("sort_played") if self.mods_sort_mode == "played"
                                         else self.t("sort_alpha")))
        self.played_sort_combo["values"] = [self.t("sort_recent"), self.t("sort_alpha")]
        self.played_sort_var.set(self.t("sort_alpha") if self.played_sort_mode == "alpha"
                                 else self.t("sort_recent"))

    @staticmethod
    def _entry_duration(entry):
        try:
            return max(0.0, float(entry.get("duration", 0) or 0))
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def _entry_sessions(entry):
        try:
            return max(0, int(entry.get("sessions", 0) or 0))
        except (TypeError, ValueError):
            return 0

    def _entry_is_active(self, entry):
        with self._config_lock:
            active = list(self._active_sessions)
        for session in active:
            if any(e is entry for e in session.get("entries", [])):
                return True
        return False

    def _played_stats_text(self):
        with self._config_lock:
            active_count = len(self._active_sessions)
        sessions = [s for s in self.config.get("play_sessions", []) if isinstance(s, dict)]
        total = sum(self._entry_duration(s) for s in sessions)
        count = len(sessions)
        if count == 0 and active_count == 0:
            return self.t("stats_none")
        top = None
        for entry in self._history():
            if not isinstance(entry, dict):
                continue
            dur = self._entry_duration(entry)
            if dur <= 0:
                continue
            name = entry.get("name") or os.path.splitext(entry.get("key", ""))[0]
            if top is None or dur > top[0] or (
                    dur == top[0] and name.casefold() < top[1].casefold()):
                top = (dur, name)
        if top:
            text = self.t("stats_summary").format(
                _format_duration(total), count, top[1], _format_duration(top[0]))
        else:
            text = self.t("stats_summary_simple").format(_format_duration(total), count)
        if active_count:
            text += self.t("stats_active_suffix").format(active_count)
        return text

    def _update_played_stats(self):
        label = getattr(self, "played_stats_label", None)
        if label is None:
            return
        try:
            label.config(text=self._played_stats_text())
        except Exception:
            pass

    def _reset_played_detail(self):
        self.current_played_idx = None
        self._set_detail_placeholder(self.played_panel, self.t("select_hint"))

    def _reload_played_preserving_selection(self):
        sel_key = sel_ts = None
        if self.current_played_idx is not None \
                and 0 <= self.current_played_idx < len(self.played_items):
            entry = self.played_items[self.current_played_idx][0]
            sel_key, sel_ts = entry.get("key"), entry.get("timestamp")
        self._load_played()
        self._played_loaded = True
        if not self.played_items:
            return
        if sel_key is not None:
            for i, (entry, _mod, _thumb) in enumerate(self.played_items):
                if entry.get("key") == sel_key and entry.get("timestamp") == sel_ts:
                    self._select_played(i)
                    return
        self._reset_played_detail()

    def _refresh_after_play(self, preserve_selection=False):
        on_played = getattr(self, "active_tab", "mods") == "played"
        if on_played:
            if preserve_selection:
                self._reload_played_preserving_selection()
            else:
                self._load_played()
                self._played_loaded = True
        else:
            self._played_loaded = False
            self._update_played_stats()
        if self.mods_sort_mode == "played":
            self._render_mod_rows()
        if self.current_detail_idx is not None and 0 <= self.current_detail_idx < len(self.mods):
            self._select_mod(self.current_detail_idx)

    def _poll_session_events(self):
        updated = False
        try:
            while True:
                self._session_events.get_nowait()
                updated = True
        except queue.Empty:
            pass
        if updated:
            self._refresh_after_play(preserve_selection=True)
        try:
            self.root.after(500, self._poll_session_events)
        except Exception:
            pass

    def _on_filter_change(self):
        self._render_mod_rows(reset_scroll=True)

    @staticmethod
    def _entry_timestamp(entry):
        try:
            return float(entry.get("timestamp", 0) or 0)
        except (TypeError, ValueError):
            return 0.0

    def _mod_history_timestamps(self):
        stamps = {}
        for entry in self.config.get("play_history", []):
            if not isinstance(entry, dict):
                continue
            key = entry.get("key")
            if not key:
                continue
            ts = self._entry_timestamp(entry)
            if ts > stamps.get(key, 0.0):
                stamps[key] = ts
        return stamps

    def _sorted_mod_indices(self, indices):
        if self.mods_sort_mode == "played":
            stamps = self._mod_history_timestamps()

            def key(idx):
                mod = self.mods[idx]
                ts = stamps.get(os.path.basename(mod["filepath"]), 0.0)
                return (0 if ts > 0 else 1, -ts, mod["name"].casefold(), idx)
            return sorted(indices, key=key)
        return sorted(indices, key=lambda idx: (self.mods[idx]["name"].casefold(), idx))

    def _visible_mod_indices(self):
        query = self.search_var.get().strip().lower()
        visible = []
        for idx, mod in enumerate(self.mods):
            if query and query not in mod["name"].lower() \
                    and query not in os.path.basename(mod["filepath"]).lower():
                continue
            visible.append(idx)
        return self._sorted_mod_indices(visible)

    def _set_all_enabled(self, value):
        visible = self._visible_mod_indices()
        for idx in visible:
            self.enabled_vars[idx].set(value)
        for idx in visible:
            if idx in self._mod_row_widgets:
                self._style_mod_row(idx)
        self._update_status()

    @staticmethod
    def _mod_subtitle(mod):
        parts = []
        ver = (mod.get("version") or "").strip()
        if ver:
            if not ver.lower().startswith("v"):
                ver = "v" + ver
            parts.append(ver)
        tags = [str(t).strip() for t in mod.get("tags", []) if str(t).strip()]
        if tags:
            parts.append(", ".join(tags[:2]))
        if not parts:
            parts.append(Path(mod["filepath"]).stem)
        return "  ·  ".join(parts)

    def _style_mod_row(self, idx):
        widgets = self._mod_row_widgets.get(idx)
        if not widgets or idx >= len(self.mods):
            return
        pal = self.pal
        selected = idx == self.current_detail_idx
        bg = pal["selected"] if selected else pal["row"]
        border = pal["accent"] if selected else bg
        widgets["frame"].configure(bg=bg, highlightbackground=border)
        for key in ("thumb", "text", "name", "sub", "status"):
            widgets[key].configure(bg=bg)
        widgets["name"].configure(fg=pal["text"])
        widgets["sub"].configure(fg=pal["muted"])
        if selected:
            widgets["status"].configure(text=self.t("selected_mod"), fg=pal["accent"])
        elif self.mods[idx].get("tags"):
            widgets["status"].configure(text=self.t("tags"), fg=pal["muted"])
        else:
            widgets["status"].configure(text="", fg=pal["muted"])
        pic = self._get_mod_thumb(idx, THUMB_SIZE, bg)
        widgets["thumb"].configure(image=pic)
        widgets["thumb"].image = pic
        widgets["check"].configure(bg=bg)
        self._draw_checkbox(widgets["check"], self.enabled_vars[idx].get(), bg)

    def _render_mod_rows(self, reset_scroll=False):
        pal = self.pal
        frame = self.main_panel["mod_frame"]
        for w in frame.winfo_children():
            w.destroy()
        self._mod_row_widgets = {}

        if not self.mods:
            tk.Label(frame, text=self.t("no_mods"), bg=pal["panel"], fg=pal["muted"],
                     font=("Segoe UI", 11), pady=30).pack(fill="x")
            self._set_detail_placeholder(self.main_panel, self.t("no_mods"),
                                         self.t("no_mods_detail"))
            self._update_status()
            return

        visible = self._visible_mod_indices()
        if not visible:
            tk.Label(frame, text=self.t("no_match"), bg=pal["panel"], fg=pal["muted"],
                     font=("Segoe UI", 10), pady=20).pack(fill="x")

        for idx in visible:
            mod = self.mods[idx]
            row_bg = pal["row"]
            row = tk.Frame(frame, bg=row_bg, highlightthickness=1,
                           highlightbackground=row_bg, bd=0, cursor="hand2")
            row.pack(fill="x", padx=10, pady=3)

            thumb = tk.Label(row, bg=row_bg, bd=0, cursor="hand2")
            thumb.pack(side="left", padx=(9, 10), pady=5)
            check = tk.Canvas(row, width=20, height=20, bg=row_bg,
                              highlightthickness=0, bd=0, cursor="hand2")
            check.pack(side="left", padx=(0, 10))
            text_frame = tk.Frame(row, bg=row_bg)
            text_frame.pack(side="left", fill="x", expand=True)
            name_lbl = tk.Label(text_frame, text=mod["name"], bg=row_bg,
                                fg=pal["text"], font=("Segoe UI", 10, "bold"),
                                anchor="w", cursor="hand2")
            name_lbl.pack(fill="x", anchor="w")
            sub_lbl = tk.Label(text_frame, text=self._mod_subtitle(mod), bg=row_bg,
                               fg=pal["muted"], font=("Segoe UI", 8), anchor="w")
            sub_lbl.pack(fill="x", anchor="w")
            status_lbl = tk.Label(row, text="", bg=row_bg, fg=pal["muted"],
                                  font=("Segoe UI", 8, "bold"), anchor="e")
            status_lbl.pack(side="right", padx=(8, 12))

            def toggle_and_select(_event, i=idx):
                self._toggle_mod(i)

            def show_context(event, i=idx):
                self._select_mod(i)
                self._show_mod_menu(event, i)
                return "break"

            for w in (row, thumb, check, text_frame, name_lbl, sub_lbl, status_lbl):
                w.bind("<Button-1>", toggle_and_select)
                w.bind("<Button-3>", show_context)

            self._mod_row_widgets[idx] = {
                "frame": row, "thumb": thumb, "check": check,
                "text": text_frame, "name": name_lbl, "sub": sub_lbl,
                "status": status_lbl,
            }
            self._style_mod_row(idx)

        if reset_scroll:
            self.main_panel["canvas"].yview_moveto(0)

    def _toggle_mod(self, idx):
        var = self.enabled_vars.get(idx)
        if var is None:
            return
        var.set(not var.get())
        self._update_status()
        if idx in self._mod_row_widgets:
            self._style_mod_row(idx)
        self._select_mod(idx)

    def _populate_mod_menu(self, idx):
        menu = self._mod_menu
        menu.delete(0, "end")
        menu.add_command(label=self.t("ctx_open_folder"),
                         command=lambda: self._open_mod_folder(idx))
        menu.add_command(label=self.t("ctx_open_mod_file"),
                         command=lambda: self._open_mod_file(idx))
        menu.add_separator()
        if self.enabled_vars[idx].get():
            menu.add_command(label=self.t("ctx_disable"),
                             command=lambda: self._toggle_mod(idx))
        else:
            menu.add_command(label=self.t("ctx_enable"),
                             command=lambda: self._toggle_mod(idx))
        menu.add_separator()
        menu.add_command(label=self.t("ctx_delete"),
                         command=lambda: self._delete_mod(idx))

    def _show_mod_menu(self, event, idx):
        if not (0 <= idx < len(self.mods)):
            return
        self._populate_mod_menu(idx)
        try:
            self._mod_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self._mod_menu.grab_release()

    def _mod_folder_path(self, mod):
        raw = (mod.get("path") or "").strip().strip('"').strip("'")
        if raw:
            p = Path(raw)
            if not p.is_absolute():
                p = self.docs_path / raw
            return p
        return self.mod_dir / Path(mod["filepath"]).stem

    @staticmethod
    def _is_inside(child, parent):
        try:
            child_r = child.resolve()
            parent_r = parent.resolve()
            return child_r != parent_r and parent_r in child_r.parents
        except Exception:
            return False

    def _open_mod_folder(self, idx):
        if not (0 <= idx < len(self.mods)):
            return
        folder = self._mod_folder_path(self.mods[idx])
        try:
            if folder.is_dir():
                os.startfile(str(folder))
                return
            mod_file = Path(self.mods[idx]["filepath"])
            if mod_file.is_file():
                subprocess.Popen(["explorer", "/select,", str(mod_file)])
                return
            messagebox.showwarning(self.t("error_title"),
                                   self.t("mod_folder_missing").format(folder))
        except Exception as e:
            messagebox.showerror(self.t("error_title"), str(e))

    def _open_mod_file(self, idx):
        if not (0 <= idx < len(self.mods)):
            return
        mod_file = Path(self.mods[idx]["filepath"])
        if not mod_file.is_file():
            messagebox.showwarning(self.t("error_title"),
                                   self.t("mod_folder_missing").format(mod_file))
            return
        try:
            os.startfile(str(mod_file))
        except Exception as e:
            messagebox.showerror(self.t("error_title"), str(e))

    def _delete_mod(self, idx):
        if not (0 <= idx < len(self.mods)):
            return
        mod = self.mods[idx]
        mod_file = Path(mod["filepath"])
        folder = self._mod_folder_path(mod)
        delete_folder = folder.is_dir() and self._is_inside(folder, self.mod_dir)
        if delete_folder:
            msg = self.t("delete_confirm_folder").format(mod["name"], mod_file.name, str(folder))
        else:
            msg = self.t("delete_confirm_file").format(mod["name"], mod_file.name)
        if not messagebox.askyesno(self.t("delete_title"), msg, parent=self.root):
            return

        selected = self._current_selection() if self._is_dirty() else None
        targets = []
        if delete_folder:
            targets.append(folder)
        if mod_file.exists():
            targets.append(mod_file)
        errors = send_to_recycle_bin(targets)
        if errors:
            messagebox.showerror(self.t("error_title"),
                                 self.t("delete_error").format("\n".join(errors)))

        if not mod_file.exists():
            key = mod["key"]
            profiles_changed = False
            for pname, keys in self.profiles.items():
                if key in keys:
                    self.profiles[pname] = [k for k in keys if k != key]
                    profiles_changed = True
            if profiles_changed:
                self.config["profiles"] = self.profiles
                try:
                    save_config(self.config)
                except Exception:
                    pass

        self._played_loaded = False
        self._load_mods()
        if selected is not None:
            for i, m in enumerate(self.mods):
                self.enabled_vars[i].set(m["key"] in selected)
            self._update_status()

    def _scroll_log(self, event):
        if event.num == 4:
            delta = -1
        elif event.num == 5:
            delta = 1
        else:
            delta = _on_wheel(event)
        self.log_text.yview_scroll(delta, "units")
        return "break"

    def _read_log(self):
        path = self.logs_path
        if not path.is_file():
            return None
        try:
            size = path.stat().st_size
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                if size > MAX_LOG_BYTES:
                    f.seek(size - MAX_LOG_BYTES)
                    f.readline()
                return f.read()
        except Exception:
            return ""

    def _load_log(self):
        content = self._read_log()
        self._log_loaded = True
        self._log_display_lines = []
        if content is None:
            self._log_raw = ""
            self._show_log_message(self.t("log_no_file_detail").format(self.logs_path))
            self.log_status.config(text=self.t("log_no_file"))
            return
        self._log_raw = content
        self._render_log()

    def _show_log_message(self, message):
        self._log_display_lines = []
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.insert("1.0", message)
        self.log_text.configure(state="disabled")

    def _mod_patterns(self):
        """Builds regex matchers for the path of each installed mod."""
        entries = {}
        for mod in self.mods:
            raw = (mod.get("path") or "").strip().strip('"').strip("'")
            candidates = []
            if raw:
                candidates.append(raw)
            candidates.append("mod/" + Path(mod["filepath"]).stem)
            for cand in candidates:
                norm = cand.replace("\\", "/").strip("/").lower()
                if norm and norm not in entries:
                    entries[norm] = mod["name"]
        return [
            (re.compile(re.escape(prefix) + r"(?=[/\s\"':,)\]]|$)"), name)
            for prefix, name in sorted(entries.items(), key=lambda kv: -len(kv[0]))
        ]

    def _find_line_mods(self, line, patterns):
        if not patterns:
            return []
        low = line.replace("\\", "/").lower()
        found = []
        for rx, name in patterns:
            if name not in found and rx.search(low):
                found.append(name)
        return found

    def _render_log(self):
        if not self._log_loaded:
            return
        query = self.log_filter_var.get().strip().lower()
        raw_lines = self._log_raw.splitlines()
        total = len(raw_lines)
        lines = [ln for ln in raw_lines if query in ln.lower()] if query else raw_lines
        if len(lines) > MAX_LOG_LINES:
            lines = lines[-MAX_LOG_LINES:]

        grouped = self.log_group_var.get()
        if grouped:
            groups = {}
            for pos, ln in enumerate(lines):
                g = groups.get(ln)
                if g is None:
                    groups[ln] = [1, pos]
                else:
                    g[0] += 1
            ordered = sorted(groups.items(), key=lambda kv: (-kv[1][0], kv[1][1]))
            entries = [(ln, cnt) for ln, (cnt, _pos) in ordered]
        else:
            entries = [(ln, 1) for ln in lines]

        patterns = self._mod_patterns()
        self._log_display_lines = []
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        for ln, cnt in entries:
            parts = []
            if grouped and cnt > 1:
                parts.append((f"[x{cnt}] ", "count"))
            mod_names = self._find_line_mods(ln, patterns)
            if mod_names:
                parts.append(("[" + ", ".join(mod_names) + "] ", "mod"))
            low = ln.lower()
            base_tag = "err" if "error" in low else ("warn" if "warn" in low else "")
            parts.append((ln, base_tag))
            for text, tag in parts:
                if tag:
                    self.log_text.insert("end", text, tag)
                else:
                    self.log_text.insert("end", text)
            self.log_text.insert("end", "\n")
            self._log_display_lines.append("".join(text for text, _ in parts))
        self.log_text.configure(state="disabled")
        self.log_text.see("end")

        try:
            st = self.logs_path.stat()
            size_txt = f"{st.st_size / 1024:.0f} KB"
            mtime = time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))
        except Exception:
            size_txt, mtime = "", ""
        if query:
            if grouped:
                self.log_status.config(text=self.t("log_filtered_grouped").format(
                    len(lines), total, len(entries)))
            else:
                self.log_status.config(text=self.t("log_filtered").format(len(lines), total))
        elif not self._log_raw:
            self.log_status.config(text=self.t("log_empty"))
        elif grouped:
            self.log_status.config(text=self.t("log_stats_grouped").format(
                len(lines), len(entries), size_txt, mtime))
        else:
            self.log_status.config(text=self.t("log_stats").format(len(lines), size_txt, mtime))

    def _export_log(self):
        if not self._log_loaded:
            self._load_log()
        lines = self._log_display_lines
        if not lines:
            messagebox.showwarning(self.t("error_title"), self.t("log_export_empty"))
            return
        path = filedialog.asksaveasfilename(
            title=self.t("log_export_title"),
            defaultextension=".txt",
            initialfile=self.t("log_export_default"),
            filetypes=[("Text (*.txt)", "*.txt"), ("Log (*.log)", "*.log"), ("All (*.*)", "*.*")],
            parent=self.root,
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except Exception as e:
            messagebox.showerror(self.t("error_title"), self.t("save_error").format(e))
            return
        messagebox.showinfo(self.t("log_export_title"),
                            self.t("log_export_done").format(path, len(lines)))

    def _open_log_folder(self):
        folder = self.logs_path.parent
        try:
            if not folder.is_dir():
                messagebox.showwarning(self.t("error_title"),
                                       self.t("log_no_file_detail").format(self.logs_path))
                return
            os.startfile(str(folder))
        except Exception as e:
            messagebox.showerror(self.t("error_title"), str(e))

    def _on_tab_selected(self, name):
        if name == "played" and not self._played_loaded:
            self._load_played()
            self._played_loaded = True
        elif name == "logs":
            self._load_log()

    def _update_ui_texts(self):
        self.btn_settings.config(text=self.t("settings"))
        self.btn_save_launch.config(text=self.t("save_launch"))
        self.btn_refresh.config(text=self.t("refresh"))
        self.btn_launch.config(text=self.t("launch_game"))
        self.btn_clear_history.config(text=self.t("clear_history"))
        for name, key in (("mods", "tab_mods"), ("played", "tab_played"), ("logs", "tab_logs")):
            self.tab_buttons[name].config(text=self.t(key))
        self.btn_log_reload.config(text=self.t("log_reload"))
        self.btn_log_folder.config(text=self.t("log_open_folder"))
        self.btn_log_export.config(text=self.t("log_export"))
        self.log_group_label.config(text=self.t("log_group"))
        self.log_filter_label.config(text=self.t("log_filter_hint"))
        self._search_placeholder.config(text=self.t("search_placeholder"))
        try:
            self._update_search_placeholder()
        except Exception:
            pass
        self.played_sort_label.config(text=self.t("sort_label"))
        self._refresh_sort_controls()
        self._update_played_stats()
        self.btn_enable_all.config(text=self.t("enable_all"))
        self.btn_disable_all.config(text=self.t("disable_all"))
        self.profile_label.config(text=self.t("profiles"))
        self.btn_profile_apply.config(text=self.t("profile_apply"))
        self.btn_profile_save.config(text=self.t("profile_save"))
        self.btn_profile_update.config(text=self.t("profile_update"))
        self.btn_profile_delete.config(text=self.t("profile_delete"))
        for panel in (self.main_panel, self.played_panel):
            panel["stat_duration_caption"].config(text=self.t("playtime_label"))
            panel["stat_sessions_caption"].config(text=self.t("sessions_label"))
        if self._log_loaded:
            self._render_log()
        self._update_status()
        if self.current_detail_idx is not None:
            self._select_mod(self.current_detail_idx)
        elif not self.mods:
            self._set_detail_placeholder(self.main_panel, self.t("no_mods"),
                                         self.t("no_mods_detail"))
        else:
            self._set_detail_placeholder(self.main_panel, self.t("select_hint"))
        if self.current_played_idx is not None:
            self._select_played(self.current_played_idx)
        elif not self.played_items:
            self._set_detail_placeholder(self.played_panel, self.t("no_played"),
                                         self.t("no_played_detail"))
        else:
            self._set_detail_placeholder(self.played_panel, self.t("select_hint"))

    def _load_mods(self):
        self.enabled_vars.clear()
        self._thumb_cache.clear()
        self.current_detail_idx = None

        self.mods = scan_mods(self.mod_dir)
        dlc_data = load_dlc_load(self.dlc_path)
        enabled_mods = {k for k in dlc_string_list(dlc_data.get("enabled_mods"))}
        self._saved_mods = set(enabled_mods)
        disabled = dedupe_dlc_entries(dlc_string_list(dlc_data.get("disabled_dlcs")))
        self.disabled_dlcs = list(disabled)
        self._saved_disabled_dlcs = list(disabled)

        for idx, mod in enumerate(self.mods):
            self.enabled_vars[idx] = tk.BooleanVar(value=mod["key"] in enabled_mods)

        if self.mods:
            self._set_detail_placeholder(self.main_panel, self.t("select_hint"))
        self._render_mod_rows(reset_scroll=True)
        self._update_status()

    def _read_enabled(self):
        data = load_dlc_load(self.dlc_path)
        return set(dlc_string_list(data.get("enabled_mods")))

    def _mod_history_entry(self, mod):
        key = os.path.basename(mod["filepath"])
        found = None
        for entry in self._history():
            if isinstance(entry, dict) and entry.get("key") == key:
                found = entry
        return found

    def _mod_stats(self, mod):
        entry = self._mod_history_entry(mod)
        if entry is None:
            return self.t("duration_none"), "0"
        if self._entry_is_active(entry):
            dur_text = self.t("stats_in_progress")
        elif self._entry_duration(entry) > 0:
            dur_text = _format_duration(self._entry_duration(entry))
        else:
            dur_text = self.t("duration_none")
        return dur_text, str(self._entry_sessions(entry))

    def _select_mod(self, idx):
        if not (0 <= idx < len(self.mods)):
            return
        old = self.current_detail_idx
        self.current_detail_idx = idx
        if old is not None and old != idx and old in self._mod_row_widgets:
            self._style_mod_row(old)
        if idx in self._mod_row_widgets:
            self._style_mod_row(idx)
        mod = self.mods[idx]
        subs = []
        if mod.get("version"):
            subs.append(f"{self.t('version')}: {mod['version']}")
        if mod.get("supported_version"):
            subs.append(f"{self.t('supported')}: {mod['supported_version']}")
        tags = ", ".join(mod.get("tags") or []) or "—"
        info_rows = [
            (self.t("version"), mod.get("version") or "—"),
            (self.t("supported"), mod.get("supported_version") or "—"),
            (self.t("tags"), tags),
        ]
        dur_text, sessions = self._mod_stats(mod)
        self._set_detail(
            self.main_panel, title=mod["name"], sub_lines=subs, info_rows=info_rows,
            replace_paths=mod.get("replace_paths") or [],
            thumb_path=mod.get("thumbnail"), name=mod["name"],
            stats=(dur_text, sessions))

    def _update_status(self):
        total = len(self.mods)
        enabled = sum(1 for v in self.enabled_vars.values() if v.get())
        self.status_var.set(f"{self.t('mods_enabled')}: {enabled} / {total}")
        self._update_dirty_state()

    def _current_selection(self):
        return {self.mods[idx]["key"] for idx, var in self.enabled_vars.items() if var.get()}

    def _is_dirty(self):
        installed = {mod["key"] for mod in self.mods}
        mods_dirty = self._current_selection() != (self._saved_mods & installed)
        disabled_dirty = (
            {_dlc_entry_norm(k) for k in self.disabled_dlcs if _dlc_entry_norm(k)}
            != {_dlc_entry_norm(k) for k in self._saved_disabled_dlcs if _dlc_entry_norm(k)}
        )
        return mods_dirty or disabled_dirty

    def _update_dirty_state(self):
        text = self.t("save") + (" *" if self._is_dirty() else "")
        self.btn_save.config(text=text)

    def _write_dlc_load(self):
        enabled_mods = []
        for idx, var in self.enabled_vars.items():
            if var.get():
                enabled_mods.append(self.mods[idx]["key"])
        disabled_dlcs = dedupe_dlc_entries(self.disabled_dlcs)

        try:
            write_dlc_load(self.dlc_path, enabled_mods, disabled_dlcs)
            save_config(self.config)
        except Exception as e:
            messagebox.showerror(self.t("error_title"), self.t("save_error").format(e))
            return False
        self._saved_mods = set(enabled_mods)
        self._saved_disabled_dlcs = list(disabled_dlcs)
        self._update_status()
        return True

    def _save(self):
        if self._write_dlc_load():
            messagebox.showinfo(self.t("saved_title"),
                                self.t("saved_msg").format(len(self._current_selection())))

    def _on_close(self):
        if self._is_dirty() and not messagebox.askyesno(
                self.t("unsaved_title"), self.t("unsaved_close_msg"), parent=self.root):
            return
        self.root.destroy()

    def _history(self):
        return self.config.setdefault("play_history", [])

    def _store_thumbnail(self, key, thumb_path):
        """Copies a mod's thumbnail into the launcher folder so it survives
        the mod being deleted. Returns the cached path, or "" on failure."""
        if not thumb_path:
            return ""
        src = Path(thumb_path)
        if not src.is_file():
            return ""
        try:
            self.thumbs_dir.mkdir(parents=True, exist_ok=True)
            dest = self.thumbs_dir / _thumb_file_name(key, thumb_path)
            if os.path.normcase(os.path.abspath(src)) != os.path.normcase(os.path.abspath(dest)):
                shutil.copy2(src, dest)
            return str(dest)
        except Exception:
            return ""

    def _resolve_thumbnail(self, entry, mod):
        """Prefers the live thumbnail, falling back to the cached copy."""
        for candidate in ((mod or {}).get("thumbnail"), entry.get("thumbnail")):
            if candidate and Path(candidate).is_file():
                return candidate
        return None

    def _record_played(self, mod, now=None):
        if now is None:
            now = time.time()
        hist = self._history()
        entry_key = os.path.basename(mod["filepath"])
        cached = self._store_thumbnail(entry_key, mod.get("thumbnail"))
        for e in hist:
            if isinstance(e, dict) and e.get("key") == entry_key:
                e["timestamp"] = now
                e["name"] = mod["name"]
                e.setdefault("duration", 0.0)
                e.setdefault("sessions", 0)
                if cached:
                    e["thumbnail"] = cached
                return e
        entry = {
            "key": entry_key,
            "name": mod["name"],
            "timestamp": now,
            "duration": 0.0,
            "sessions": 0,
        }
        if cached:
            entry["thumbnail"] = cached
        hist.append(entry)
        return entry

    def _cache_missing_thumbnails(self, mods_by_key):
        """Backs up thumbnails for history entries recorded before caching
        existed, so older entries don't lose their image."""
        changed = False
        for e in self._history():
            if e.get("thumbnail") and Path(e["thumbnail"]).is_file():
                continue
            mod = mods_by_key.get(e.get("key"))
            if not mod or not mod.get("thumbnail"):
                continue
            cached = self._store_thumbnail(e["key"], mod["thumbnail"])
            if cached:
                e["thumbnail"] = cached
                changed = True
        if changed:
            save_config(self.config)

    def _clear_history(self):
        if messagebox.askyesno(self.t("clear_history"),
                               self.t("no_played_detail")):
            self.config["play_history"] = []
            self.config["play_sessions"] = []
            save_config(self.config)
            self._purge_thumbnails()
            self._played_loaded = False
            self._load_played()
            if self.mods_sort_mode == "played":
                self._render_mod_rows()

    def _purge_thumbnails(self):
        try:
            if self.thumbs_dir.is_dir():
                for f in self.thumbs_dir.iterdir():
                    if f.is_file():
                        f.unlink()
        except Exception:
            pass

    def _load_played(self):
        pal = self.pal
        panel = self.played_panel
        for w in panel["mod_frame"].winfo_children():
            w.destroy()
        self.played_thumb_refs.clear()
        self._played_thumb_cache.clear()
        self._played_row_widgets = []
        self.current_played_idx = None

        hist = [e for e in self._history() if e.get("key")]
        mods_by_key = {}
        for mod in scan_mods(self.mod_dir):
            mods_by_key.setdefault(os.path.basename(mod["filepath"]), mod)
        self._cache_missing_thumbnails(mods_by_key)

        self.played_items = []
        if self.played_sort_mode == "alpha":
            ordered = sorted(
                hist,
                key=lambda e: ((e.get("name") or os.path.splitext(e.get("key", ""))[0]).casefold(),
                               -self._entry_timestamp(e), e.get("key", "")),
            )
        else:
            ordered = sorted(hist, key=self._entry_timestamp, reverse=True)
        for e in ordered:
            mod = mods_by_key.get(e.get("key"))
            self.played_items.append((e, mod, self._resolve_thumbnail(e, mod)))

        self._update_played_stats()
        if not self.played_items:
            self._set_detail_placeholder(panel, self.t("no_played"),
                                         self.t("no_played_detail"))
            return

        self._set_detail_placeholder(panel, self.t("select_hint"))
        frame = panel["mod_frame"]
        for idx, (entry, mod, thumb_path) in enumerate(self.played_items):
            row_bg = pal["row"]
            row = tk.Frame(frame, bg=row_bg, highlightthickness=1,
                           highlightbackground=row_bg, bd=0, cursor="hand2")
            row.pack(fill="x", padx=10, pady=3)
            thumb = tk.Label(row, bg=row_bg, bd=0, cursor="hand2")
            thumb.pack(side="left", padx=(9, 10), pady=5)
            text_frame = tk.Frame(row, bg=row_bg)
            text_frame.pack(side="left", fill="x", expand=True)
            name = entry.get("name") or os.path.splitext(entry["key"])[0]
            name_lbl = tk.Label(text_frame, text=name, bg=row_bg, fg=pal["text"],
                                font=("Segoe UI", 10, "bold"), anchor="w",
                                cursor="hand2")
            name_lbl.pack(fill="x", anchor="w")
            sub_parts = [f"{self.t('played_at')}: {_format_time(entry.get('timestamp'))}"]
            if self._entry_is_active(entry):
                sub_parts.append(f"{self.t('duration_label')}: {self.t('stats_in_progress')}")
            elif self._entry_duration(entry) > 0:
                sub_parts.append(f"{self.t('duration_label')}: "
                                 f"{_format_duration(self._entry_duration(entry))}")
            sub_lbl = tk.Label(text_frame, text="  ·  ".join(sub_parts), bg=row_bg,
                               fg=pal["muted"], font=("Segoe UI", 8), anchor="w")
            sub_lbl.pack(fill="x", anchor="w")
            status_lbl = tk.Label(row, text="", bg=row_bg, fg=pal["muted"],
                                  font=("Segoe UI", 8, "bold"), anchor="e")
            status_lbl.pack(side="right", padx=(8, 12))

            def select(_event, i=idx):
                self._select_played(i)

            for w in (row, thumb, text_frame, name_lbl, sub_lbl, status_lbl):
                w.bind("<Button-1>", select)

            self._played_row_widgets.append({
                "frame": row, "thumb": thumb, "text": text_frame,
                "name": name_lbl, "sub": sub_lbl, "status": status_lbl,
            })
            self._style_played_row(idx)

    def _style_played_row(self, idx):
        if not (0 <= idx < len(self._played_row_widgets)) or idx >= len(self.played_items):
            return
        widgets = self._played_row_widgets[idx]
        pal = self.pal
        selected = idx == self.current_played_idx
        bg = pal["selected"] if selected else pal["row"]
        border = pal["accent"] if selected else bg
        widgets["frame"].configure(bg=bg, highlightbackground=border)
        for key in ("thumb", "text", "name", "sub", "status"):
            widgets[key].configure(bg=bg)
        widgets["name"].configure(fg=pal["text"])
        widgets["sub"].configure(fg=pal["muted"])
        widgets["status"].configure(text=self.t("selected_mod") if selected else "",
                                    fg=pal["accent"] if selected else pal["muted"])
        entry, _mod, thumb_path = self.played_items[idx]
        name = entry.get("name") or os.path.splitext(entry["key"])[0]
        pic = self._get_played_thumb(idx, THUMB_SIZE, bg, thumb_path, name)
        widgets["thumb"].configure(image=pic)
        widgets["thumb"].image = pic

    def _select_played(self, idx):
        if not (0 <= idx < len(self.played_items)):
            return
        old = self.current_played_idx
        self.current_played_idx = idx
        if old is not None and old != idx:
            self._style_played_row(old)
        self._style_played_row(idx)
        entry, mod, thumb_path = self.played_items[idx]
        panel = self.played_panel
        name = entry.get("name") or os.path.splitext(entry["key"])[0]
        active = self._entry_is_active(entry)
        if active:
            dur_text = self.t("stats_in_progress")
        elif self._entry_duration(entry) > 0:
            dur_text = _format_duration(self._entry_duration(entry))
        else:
            dur_text = self.t("duration_none")
        sessions = self._entry_sessions(entry)
        subs = [f"{self.t('played_at')}: {_format_time(entry.get('timestamp'))}"]
        info_rows = []
        replace_paths = []
        if mod:
            if mod.get("version"):
                info_rows.append((self.t("version"), mod["version"]))
            if mod.get("supported_version"):
                info_rows.append((self.t("supported"), mod["supported_version"]))
            tags = ", ".join(mod.get("tags") or [])
            if tags:
                info_rows.append((self.t("tags"), tags))
            replace_paths = mod.get("replace_paths") or []
        else:
            info_rows.append((self.t("file_label"), os.path.basename(entry["key"])))
        self._set_detail(panel, title=name, sub_lines=subs, info_rows=info_rows,
                         replace_paths=replace_paths, thumb_path=thumb_path,
                         name=name, stats=(dur_text, str(sessions)))

    def _launch_game(self):
        exe = self._find_game_exe()
        if not exe:
            messagebox.showwarning(self.t("game_not_found_title"), self.t("game_not_found_msg"))
            return
        if self._is_dirty():
            answer = messagebox.askyesnocancel(self.t("unsaved_title"),
                                               self.t("unsaved_launch_msg"))
            if answer is None:
                return
            if answer and not self._write_dlc_load():
                return
        self._launch_exe(exe)

    def _save_and_launch(self):
        exe = self._find_game_exe()
        if not exe:
            messagebox.showwarning(self.t("game_not_found_title"), self.t("game_not_found_msg"))
            return
        if not self._write_dlc_load():
            return
        self._launch_exe(exe)

    def _launch_exe(self, exe):
        started_at = time.time()
        try:
            proc = subprocess.Popen([str(exe)], cwd=str(exe.parent))
        except Exception as e:
            messagebox.showerror(self.t("error_title"), self.t("launch_error").format(e))
            return
        entries = self._record_played_saved(started_at, refresh=False)
        session = {
            "timestamp": started_at,
            "started_at": started_at,
            "mods": [entry.get("key") for entry in entries if entry.get("key")],
            "entries": entries,
        }
        with self._config_lock:
            self._active_sessions.append(session)
        self._refresh_after_play()
        threading.Thread(
            target=self._monitor_game_session,
            args=(proc, session, entries, started_at),
            name="hoi4-playtime",
        ).start()

    def _monitor_game_session(self, proc, session, entries, started_at):
        try:
            while proc.poll() is None:
                time.sleep(PLAYTIME_POLL_INTERVAL)
        except Exception:
            pass
        duration = max(0.0, time.time() - started_at)
        self._finish_play_session(session, entries, duration)

    def _finish_play_session(self, session, entries, duration):
        duration = round(max(0.0, float(duration)), 2)
        with self._config_lock:
            try:
                self._active_sessions.remove(session)
            except ValueError:
                pass
            history = self.config.get("play_history", [])
            for entry in entries:
                if any(e is entry for e in history):
                    entry["duration"] = self._entry_duration(entry) + duration
                    entry["sessions"] = self._entry_sessions(entry) + 1
            sessions = self.config.setdefault("play_sessions", [])
            sessions.append({
                "timestamp": session.get("timestamp", time.time()),
                "duration": duration,
                "mods": list(session.get("mods", [])),
            })
            try:
                save_config(self.config)
            except Exception:
                pass
        self._session_events.put(None)

    def _record_played_saved(self, now=None, refresh=True):
        """Records the mods in dlc_load.json as played after a successful launch.
        Returns the list of history entries that were updated."""
        if now is None:
            now = time.time()
        mods_by_key = {mod["key"]: mod for mod in self.mods}
        entries = []
        for key in sorted(self._saved_mods):
            mod = mods_by_key.get(key)
            if mod:
                entry = self._record_played(mod, now)
                if entry is not None:
                    entries.append(entry)
        if entries:
            try:
                with self._config_lock:
                    save_config(self.config)
            except Exception:
                pass
        if refresh:
            self._refresh_after_play()
        return entries

    def _find_game_exe(self):
        raw = clean_path(self.game_path) if self.game_path else ""
        if raw:
            p = Path(raw)
            if p.is_file() and p.suffix.lower() == ".exe":
                if p.exists():
                    return p
            elif p.is_dir():
                exe = p / "hoi4.exe"
                if exe.exists():
                    return exe

        candidates = [
            Path("C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV/hoi4.exe"),
            Path("D:/SteamLibrary/steamapps/common/Hearts of Iron IV/hoi4.exe"),
            Path("D:/Steam/steamapps/common/Hearts of Iron IV/hoi4.exe"),
            Path("E:/SteamLibrary/steamapps/common/Hearts of Iron IV/hoi4.exe"),
            Path("C:/Program Files/Steam/steamapps/common/Hearts of Iron IV/hoi4.exe"),
        ]
        for c in candidates:
            if c.exists():
                return c
        return None

    def _game_dir(self):
        raw = clean_path(self.game_path) if self.game_path else ""
        if raw:
            p = Path(raw)
            if p.is_dir():
                return p
            if p.is_file() or p.suffix.lower() == ".exe":
                return p.parent
        exe = self._find_game_exe()
        return exe.parent if exe else None

    def _rebuild_ui(self):
        current_tab = getattr(self, "active_tab", "mods")
        search_query = self.search_var.get() if hasattr(self, "search_var") else ""
        profile_name = self.profile_var.get() if hasattr(self, "profile_var") else ""
        log_filter = self.log_filter_var.get() if hasattr(self, "log_filter_var") else ""
        current_detail = self.current_detail_idx
        current_played = self.current_played_idx
        played_loaded = self._played_loaded
        for w in self.root.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass
        self.config_window = None
        self._list_canvases = []
        self._mod_row_widgets = {}
        self._played_row_widgets = []
        self._thumb_cache.clear()
        self._played_thumb_cache.clear()
        self.active_tab = "mods"
        self.root.configure(bg=self.pal["bg"])
        self._build_ui()
        if profile_name in self.profiles:
            self.profile_var.set(profile_name)
        elif self.profiles:
            self.profile_var.set(next(iter(self.profiles)))
        self.log_filter_var.set(log_filter)
        self.search_var.set(search_query)
        self._search_placeholder.config(text=self.t("search_placeholder"))
        try:
            self._update_search_placeholder()
        except Exception:
            pass
        self._render_mod_rows(reset_scroll=True)
        self._update_played_stats()
        self._update_status()
        if played_loaded:
            self._load_played()
            self._played_loaded = True
            if current_played is not None and 0 <= current_played < len(self.played_items):
                self._select_played(current_played)
        if current_detail is not None and 0 <= current_detail < len(self.mods):
            self._select_mod(current_detail)
        if self._log_loaded:
            self._render_log()
        self._show_tab(current_tab)

    def _radio(self, parent, text, variable, value, bg):
        pal = self.pal
        return tk.Radiobutton(parent, text=text, variable=variable, value=value,
                              bg=bg, fg=pal["text"], selectcolor=pal["button"],
                              activebackground=bg, activeforeground=pal["accent"],
                              highlightthickness=0, bd=0, font=("Segoe UI", 10),
                              cursor="hand2")

    def _open_config(self):
        if self.config_window is not None and self.config_window.winfo_exists():
            self.config_window.lift()
            self.config_window.focus_force()
            return

        pal = self.pal
        cfg = tk.Toplevel(self.root)
        self.config_window = cfg
        cfg.title(self.t("settings"))
        cfg.configure(bg=pal["bg"])
        cfg.resizable(False, False)
        cfg.transient(self.root)

        body = tk.Frame(cfg, bg=pal["bg"])
        body.pack(fill="both", expand=True, padx=16, pady=12)

        def section_label(text, pady=(10, 0)):
            lbl = tk.Label(body, text=text, bg=pal["bg"], fg=pal["text"],
                           font=("Segoe UI", 10))
            lbl.pack(anchor="w", pady=pady)
            return lbl

        section_label(self.t("language"), pady=(0, 0))
        lang_var = tk.StringVar(value=self.lang)
        lang_frame = tk.Frame(body, bg=pal["bg"])
        lang_frame.pack(anchor="w", pady=2)
        self._radio(lang_frame, "Español", lang_var, "es", pal["bg"]).pack(
            side="left", padx=(0, 15))
        self._radio(lang_frame, "English", lang_var, "en", pal["bg"]).pack(side="left")

        section_label(self.t("theme"))
        theme_var = tk.StringVar(value=self.theme_key)
        theme_frame = tk.Frame(body, bg=pal["bg"])
        theme_frame.pack(anchor="w", pady=2)
        for i, (key, theme_pal) in enumerate(THEMES.items()):
            label = theme_pal["name"].get(self.lang, theme_pal["name"]["es"])
            self._radio(theme_frame, label, theme_var, key, pal["bg"]).pack(
                side="left", padx=(0, 15 if i == 0 else 0))

        section_label(self.t("docs_path_label"))
        docs_var = tk.StringVar(value=str(self.docs_path))
        docs_holder, _docs_entry = self._styled_entry(body, docs_var, width=44,
                                                      font_size=9, pady=5)
        docs_holder.pack(fill="x", pady=(2, 4))

        def browse_docs():
            d = filedialog.askdirectory(title=self.t("browse_docs_title"))
            if d:
                docs_var.set(d)

        self._button(body, self.t("browse"), browse_docs, size=9, px=10, py=4).pack(
            anchor="w")

        section_label(self.t("game_path_label"))
        game_var = tk.StringVar(value=str(self.game_path))
        game_holder, _game_entry = self._styled_entry(body, game_var, width=44,
                                                      font_size=9, pady=5)
        game_holder.pack(fill="x", pady=(2, 4))

        def browse_game():
            d = filedialog.askdirectory(title=self.t("browse_game_title"))
            if d:
                game_var.set(d)

        self._button(body, self.t("browse"), browse_game, size=9, px=10, py=4).pack(
            anchor="w")

        dlcs = scan_dlcs(self._game_dir())
        dlc_listbox = None
        initial_dlc_keys = set()
        tk.Label(body, text=self.t("dlcs_label"), bg=pal["bg"], fg=pal["text"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(10, 2))
        if dlcs:
            dlc_frame = tk.Frame(body, bg=pal["bg"])
            dlc_frame.pack(fill="x")
            dlc_listbox = tk.Listbox(
                dlc_frame, selectmode="multiple", exportselection=False, height=5,
                bg=pal["field"], fg=pal["text"], selectbackground=pal["accent"],
                selectforeground=pal["on_accent"], highlightthickness=1,
                highlightbackground=pal["border"], highlightcolor=pal["border"],
                relief="flat", bd=0, activestyle="none", font=("Segoe UI", 9))
            dlc_scroll = ttk.Scrollbar(dlc_frame, orient="vertical",
                                       command=dlc_listbox.yview,
                                       style="Vertical.TScrollbar")
            dlc_listbox.config(yscrollcommand=dlc_scroll.set)
            dlc_listbox.pack(side="left", fill="x", expand=True)
            dlc_scroll.pack(side="right", fill="y")
            for idx, dlc in enumerate(dlcs):
                dlc_listbox.insert("end", dlc["name"])
                if any(dlc_entry_matches(entry, dlc["key"])
                       for entry in self.disabled_dlcs):
                    dlc_listbox.selection_set(idx)
                    initial_dlc_keys.add(_dlc_entry_norm(dlc["key"]))
            tk.Label(body, text=self.t("dlcs_hint"), bg=pal["bg"], fg=pal["muted"],
                     font=("Segoe UI", 8), anchor="w", justify="left").pack(
                anchor="w", pady=(2, 0))
        else:
            tk.Label(body, text=self.t("dlcs_none"), bg=pal["bg"], fg=pal["muted"],
                     font=("Segoe UI", 9)).pack(anchor="w", pady=2)

        def apply_cfg():
            new_lang = lang_var.get()
            new_theme = theme_var.get()
            if new_theme not in THEMES:
                new_theme = self.theme_key
            dlc_selection_changed = False
            new_disabled_dlcs = None
            if dlcs and dlc_listbox is not None:
                selected_indices = dlc_listbox.curselection()
                selected_keys = [dlcs[i]["key"] for i in selected_indices]
                selected_norm = {_dlc_entry_norm(k) for k in selected_keys}
                if selected_norm != initial_dlc_keys:
                    dlc_selection_changed = True
                    preserved = [
                        entry for entry in self.disabled_dlcs
                        if not any(dlc_entry_matches(entry, dlc["key"])
                                   for dlc in dlcs)
                    ]
                    new_disabled_dlcs = dedupe_dlc_entries(preserved + selected_keys)
            old_docs = self.docs_path
            old_game = self.game_path
            self.docs_path = Path(clean_path(docs_var.get()))
            self.game_path = clean_path(game_var.get())
            paths_changed = (os.path.normcase(str(old_docs)) != os.path.normcase(str(self.docs_path))
                             or old_game != self.game_path)
            self.mod_dir = self.docs_path / MOD_DIR_NAME
            self.dlc_path = self.docs_path / JSON_NAME
            self.logs_path = self.docs_path / LOG_DIR_NAME / LOG_FILE_NAME
            self._log_loaded = False
            self._log_raw = ""
            if hasattr(self, "log_filter_var"):
                self.log_filter_var.set("")
            self.config["docs_path"] = str(self.docs_path)
            self.config["game_path"] = self.game_path
            self.config["language"] = new_lang
            self.config["theme"] = new_theme
            save_config(self.config)
            theme_changed = new_theme != self.theme_key
            lang_changed = new_lang != self.lang
            self.lang = new_lang
            if theme_changed:
                self.theme_key = new_theme
                self.pal = THEMES[new_theme]
                if paths_changed:
                    self._played_loaded = False
                cfg.destroy()
                self.config_window = None
                self._rebuild_ui()
                if paths_changed:
                    self._load_mods()
                if dlc_selection_changed:
                    self.disabled_dlcs = new_disabled_dlcs
                    self._update_status()
                return
            if paths_changed:
                self._played_loaded = False
                self._load_mods()
            if lang_changed:
                self._update_ui_texts()
            if dlc_selection_changed:
                self.disabled_dlcs = new_disabled_dlcs
                self._update_status()
            cfg.destroy()
            self.config_window = None

        self._button(body, self.t("apply"), apply_cfg, kind="primary",
                     size=10, px=18, py=6).pack(pady=(12, 2))

        cfg.update_idletasks()
        width = 500
        height = max(520, cfg.winfo_reqheight())
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + max(0, (self.root.winfo_width() - width) // 2)
        y = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - height) // 2)
        cfg.geometry(f"{width}x{height}+{x}+{y}")
        cfg.protocol("WM_DELETE_WINDOW",
                     lambda: (cfg.destroy(), setattr(self, "config_window", None)))


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = ModLauncher(root)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
