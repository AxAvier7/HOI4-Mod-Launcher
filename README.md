# HOI4 Mod Launcher

[![Download](https://img.shields.io/badge/download-latest%20release-blue)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)

**English** · [Español](#español)

## Resumen / Summary

**English:** **HOI4 Mod Launcher** is a lightweight, portable alternative to the
Paradox launcher for **Hearts of Iron IV**. It scans your mods, lets you
enable/disable and sort them, save mod profiles, launch the game, track playtime
and review the error log. Download `HOI4.Mod.Launcher.exe` from the latest
release — no Python install needed.

**Español:** **HOI4 Mod Launcher** es una alternativa ligera y portátil al
launcher de Paradox para **Hearts of Iron IV**. Analiza tus mods, permite
activarlos/desactivarlos y ordenarlos, guardar perfiles, lanzar el juego, medir
el tiempo jugado y revisar el registro de errores. Descarga
`HOI4.Mod.Launcher.exe` desde la última release; no requiere instalar Python.

---

## English

### Download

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

### Setup

Most installs work out of the box. To change something:

1. Open the launcher and click **Settings** (top-right).
2. Set the **HOI4 Documents path** (default:
   `Documents\Paradox Interactive\Hearts of Iron IV`).
3. Set the **Game path** — folder containing `hoi4.exe` or the full exe path.
   Common Steam locations are checked automatically.
4. Pick **English** or **Spanish**.
5. Click **Apply**.

### Features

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

### How it works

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

### Troubleshooting

- **No mods appear** — check the documents path in Settings and that your mods
  are in the `mod` folder; click **Refresh** after adding new ones.
- **"Game not found"** — set the game path in Settings to the folder containing
  `hoi4.exe`.
- **Antivirus deleted the exe** — see the SmartScreen note above.
- **Thumbnail missing** — some mods don't ship a `thumbnail.png`; the name is
  shown without an image.

### Building from source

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

### Contributing

Issues and pull requests are welcome. If you find a mod that doesn't display
correctly, please include the contents of its `.mod` file.

### License

Free to use and modify.

---

## Español

### Descarga

Obtén **`HOI4.Mod.Launcher.exe`** desde la
[página de la última release](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
(sección Assets). Es un único archivo autocontenido; no hace falta instalar
Python.

<details>
<summary>Enlace de descarga directa</summary>

[**HOI4.Mod.Launcher.exe**](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest/download/HOI4.Mod.Launcher.exe)
(29.1 MB)

</details>

**Primer inicio (SmartScreen / antivirus):** el ejecutable no está firmado
digitalmente, así que Windows puede mostrar *"Windows protegió tu PC"* →
**Más información** → **Ejecutar de todas formas**. Algunos antivirus marcan los
paquetes de PyInstaller como falsos positivos; añade una exclusión si lo pone en
cuarentena.

**Dónde guardarlo:** en cualquier carpeta con permisos de escritura (Escritorio,
Documentos). Evita `C:\Program Files`, ya que el launcher guarda `config.json`
junto al ejecutable.

### Configuración

La mayoría de las instalaciones funcionan sin tocar nada. Para cambiar algo:

1. Abre el launcher y pulsa **Configuración** (arriba a la derecha).
2. Indica la **Ruta de documentos HOI4** (por defecto:
   `Documents\Paradox Interactive\Hearts of Iron IV`).
3. Indica la **Ruta del juego**: la carpeta que contiene `hoi4.exe` o la ruta
   completa del ejecutable. Se comprueban automáticamente las ubicaciones
   habituales de Steam.
4. Elige **Español** o **English**.
5. Pulsa **Aplicar**.

### Funciones

- **Detección de mods** — analiza tu carpeta `mod` de HOI4 y muestra todos los
  mods instalados con su miniatura.
- **Activación rápida** — haz clic en la casilla, la miniatura o la fila para
  activar/desactivar un mod.
- **Ordenación** — ordena la lista de mods alfabéticamente o por jugados
  recientemente; ordena el historial de Jugados por fecha o alfabéticamente.
- **Búsqueda y acciones en bloque** — busca mods por nombre y activa/desactiva
  todos los que coincidan con un clic.
- **Menú contextual** — clic derecho en cualquier mod para abrir su carpeta o
  archivo `.mod`, activarlo/desactivarlo o enviarlo a la papelera de reciclaje
  (con confirmación).
- **Perfiles de mods** — guarda tu selección actual con un nombre (por ejemplo,
  "Multijugador", "Vanilla+") y aplícala después con un clic. Se guardan en
  `config.json`.
- **Detalles del mod** — haz clic en un mod para ver su versión, versión
  compatible del juego, etiquetas y rutas que reemplaza.
- **Guardar configuración** — escribe tu selección en `dlc_load.json` para que
  el juego cargue esos mods al iniciarse. El botón Guardar muestra `*` mientras
  hay cambios sin guardar.
- **Guardar y lanzar** — guarda la selección actual e inicia el juego con un
  clic.
- **Protección de cambios sin guardar** — avisa antes de cerrar si hay cambios
  sin guardar y ofrece guardarlos antes de lanzar.
- **Lanzar el juego** — inicia HOI4 directamente desde el launcher.
- **Historial de mods jugados y tiempo jugado** — una segunda pestaña recuerda
  cada mod que lanzaste con la fecha de último uso, el tiempo total jugado y el
  número de sesiones, además de estadísticas generales: tiempo total, sesiones
  y mod más jugado. Cada sesión se mide desde el lanzamiento hasta que cierra
  `hoi4.exe`.
- **Visor del registro de errores** — una tercera pestaña lee `logs/error.log`,
  filtra errores de scripts, GFX o recursos faltantes, agrupa líneas repetidas
  con contadores (las más frecuentes primero), etiqueta cada error con el mod al
  que pertenece y exporta la vista actual a un archivo de texto.
- **Bilingüe** — inglés y español, cambiable en cualquier momento.
- **Diseño redimensionable** — arrastra el divisor entre la lista de mods y el
  panel de detalles.

### Cómo funciona

El launcher solo **lee** tu lista de mods y **escribe un archivo de
configuración**. Nunca modifica tus partidas guardadas ni los archivos del
juego. La única vez que toca tus mods es cuando eliges explícitamente **Enviar
a la papelera**, que los mueve a la papelera de reciclaje de Windows para que
puedan restaurarse.

1. Analiza los archivos `.mod` en
   `Documents\Paradox Interactive\Hearts of Iron IV\mod\`.
2. Marcas los mods que quieres.
3. **Guardar** los escribe en `dlc_load.json`:

```json
{
  "enabled_mods": [
    "mod/The Fire Rises.mod",
    "mod/Another Mod.mod"
  ],
  "disabled_dlcs": []
}
```

Ese es el mismo archivo que lee el juego para decidir qué mods cargar, así que
los mods se comportan exactamente como si se activaran desde el launcher
oficial. Para volver al juego vanilla, elimina `dlc_load.json`.

Las preferencias del launcher (rutas, idioma), los perfiles de mods guardados,
el historial de mods jugados y las estadísticas de tiempo jugado se guardan en
`config.json` junto al ejecutable. Borrarlo reinicia la configuración y
estadísticas del launcher, no las del juego.

**Uso con otros launchers:** ambos escriben `dlc_load.json`, así que evita
activar/desactivar los mismos mods en los dos a la vez: gana el último programa
que guarde.

### Solución de problemas

- **No aparecen mods** — comprueba la ruta de documentos en Configuración y que
  tus mods estén en la carpeta `mod`; pulsa **Actualizar** después de añadir
  mods nuevos.
- **"Juego no encontrado"** — indica en Configuración la ruta del juego a la
  carpeta que contiene `hoi4.exe`.
- **El antivirus eliminó el ejecutable** — consulta la nota sobre SmartScreen
  de arriba.
- **Falta la miniatura** — algunos mods no incluyen `thumbnail.png`; se muestra
  el nombre sin imagen.

### Compilar desde el código fuente

<details>
<summary>Para desarrolladores</summary>

Requiere Python 3.8+ y Pillow:

```
pip install Pillow
python hoi4_launcher.py
```

Crea un ejecutable independiente con **`build.bat`** (Windows), que instala
PyInstaller y genera `dist/HOI4 Mod Launcher.exe`:

```
pyinstaller --onefile --noconsole --name "HOI4 Mod Launcher" \
    --icon assets/icon.ico \
    --add-data "assets/logo.png;assets" \
    --add-data "assets/icon.ico;assets" \
    --exclude-module unittest --exclude-module email \
    --exclude-module http --exclude-module xml --exclude-module pydoc \
    hoi4_launcher.py
```

Cuando está empaquetada, la aplicación obtiene su carpeta de datos a partir de
la ubicación del ejecutable en lugar de `__file__`, así que la configuración se
conserva entre ejecuciones. El logo de la cabecera está en `assets/logo.png` y
el icono cuadrado del ejecutable/ventana en `assets/icon.ico`; ambos se incluyen
en el ejecutable con `--add-data`.

</details>

### Contribuciones

Las issues y pull requests son bienvenidas. Si encuentras un mod que no se
muestra correctamente, incluye el contenido de su archivo `.mod`.

### Licencia

Uso y modificación libres.
