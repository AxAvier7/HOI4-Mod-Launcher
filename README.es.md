# HOI4 Mod Launcher

[![Descarga](https://img.shields.io/badge/descargar-%C3%BAltima%20release-blue)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)
[![Plataforma](https://img.shields.io/badge/plataforma-Windows-lightgrey)](https://github.com/AxAvier7/HOI4-Mod-Launcher/releases/latest)

[English](README.md) · **Español**

## Resumen

**HOI4 Mod Launcher** es una alternativa ligera y portátil al launcher de
Paradox para **Hearts of Iron IV**. Gestiona los mods instalados desde una
interfaz oscura y sencilla: actívalos o desactívalos y ordénalos, guarda
perfiles de mods, lanza el juego, mide el tiempo jugado y revisa el registro de
errores. Es un único ejecutable autocontenido para Windows —sin necesidad de
instalar Python— y guarda su configuración en `config.json` junto al
ejecutable.

---

## Descarga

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

---

## Configuración

La mayoría de las instalaciones funcionan sin tocar nada. Para cambiar algo:

1. Abre el launcher y pulsa **Configuración** (arriba a la derecha).
2. Indica la **Ruta de documentos HOI4** (por defecto:
   `Documents\Paradox Interactive\Hearts of Iron IV`).
3. Indica la **Ruta del juego**: la carpeta que contiene `hoi4.exe` o la ruta
   completa del ejecutable. Se comprueban automáticamente las ubicaciones
   habituales de Steam.
4. Elige **Español** o **English**.
5. Pulsa **Aplicar**.

---

## Funciones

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

---

## Cómo funciona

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

---

## Solución de problemas

- **No aparecen mods** — comprueba la ruta de documentos en Configuración y que
  tus mods estén en la carpeta `mod`; pulsa **Actualizar** después de añadir
  mods nuevos.
- **"Juego no encontrado"** — indica en Configuración la ruta del juego a la
  carpeta que contiene `hoi4.exe`.
- **El antivirus eliminó el ejecutable** — consulta la nota sobre SmartScreen
  de arriba.
- **Falta la miniatura** — algunos mods no incluyen `thumbnail.png`; se muestra
  el nombre sin imagen.

---

## Compilar desde el código fuente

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

---

## Contribuciones

Las issues y pull requests son bienvenidas. Si encuentras un mod que no se
muestra correctamente, incluye el contenido de su archivo `.mod`.

## Licencia

Uso y modificación libres.
