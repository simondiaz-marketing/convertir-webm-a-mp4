# Convertidor de video a MP4

Aplicación de escritorio local para convertir videos a **MP4** con FFmpeg. Interfaz gráfica en Python + Tkinter con tema oscuro, arrastrar y soltar, cola de conversión y selección de carpeta de destino.

Versión actual: **1.1.0**

![Interfaz de Convertidor de video a MP4](docs/interfaz.png)

## Características

- Conversión a MP4 (H.264 + AAC) mediante FFmpeg.
- FFmpeg y FFprobe incluidos en el instalador (no hace falta instalarlos aparte).
- Arrastrar y soltar archivos o agregarlos con el botón.
- Formatos admitidos indicados en la interfaz: WEBM, MKV, MOV, AVI, MP4, M4V, FLV, WMV y TS.
- Cola de conversión con estado por archivo.
- Progreso real del archivo actual y de la cola.
- Opción para elegir la carpeta de destino o guardar junto al original.
- Edición del nombre de salida con doble clic.
- Aviso antes de sobrescribir un archivo existente.
- Pregunta si se desea borrar el video original al finalizar.
- Confirmación antes de cerrar la app si hay una conversión en curso.
- Registro de errores en `convertidor-de-video-a-mp4-errores.log`, junto al video original.
- Interfaz con identidad visual oscura (fondo `#111317`, acentos morados `#7d5fff`, progreso verde `#17b67e`).

## Instalación

1. Ejecutar `convertidor-de-video-a-mp4-Setup.exe` (instalador generado con Inno Setup).
2. Seguir el asistente. La instalación es **por usuario** (no pide administrador) y se hace en `%LOCALAPPDATA%\Programs\Convertidor de video a MP4`.
3. Se crean accesos directos en el menú Inicio y, opcionalmente, en el escritorio.
4. Al finalizar se puede abrir la aplicación desde el acceso directo.

### Actualización

Ejecutar el instalador de la versión nueva sobre la anterior. El `AppId` es estable, por lo que Inno Setup actualiza la instalación existente sin pedir desinstalar. Si la app está abierta, el instalador la cierra y la vuelve a abrir.

### Desinstalación

Desde **Configuración → Aplicaciones** o desde el acceso directo del desinstalador. Se elimina la carpeta de instalación; no se borran los videos convertidos ni otros archivos del usuario.

### Aviso de SmartScreen / antivirus

El instalador y el ejecutable no están firmados digitalmente con un certificado de código. Windows puede mostrar un aviso de SmartScreen al abrirlos por primera vez ("Windows protegió tu PC"). Para continuar, pulsar **Más información → Ejecutar de todas formas**. Algunos antivirus también pueden analizar el ejecutable la primera vez porque está empaquetado con PyInstaller.

## Requisitos

- Windows 10/11 de 64 bits.
- Para el instalador: nada más; FFmpeg y FFprobe viajan dentro del paquete.
- Para ejecutar desde el código fuente:
  - Python 3.11 o superior (probado con 3.14).
  - Tkinter (incluido con Python en Windows).
  - `tkinterdnd2`.
  - FFmpeg y FFprobe en el `PATH` o en la carpeta `bin\` del proyecto.

Instalación de dependencias de Python:

```bash
pip install -r requirements.txt
```

## Uso

### Aplicación instalada

Abrir **Convertidor de video a MP4** desde el menú Inicio o el escritorio.

### Desde el código fuente

```bash
python convertir_a_mp4.py
```

También se puede usar `convertir-a-mp4.bat`, que ejecuta el script con `py` o `python`.

### Pasos

1. Arrastrar uno o más videos a la zona superior o usar **Agregar archivos…**.
2. Opcional: hacer doble clic en el nombre de salida de la tabla para cambiarlo.
3. Opcional: pulsar **Elegir carpeta…** para seleccionar dónde guardar los MP4. Si no se elige ninguna, se guardan en la misma carpeta que el video original. **Carpeta original** restablece esa opción.
4. Pulsar **Convertir cola**.
5. Al finalizar cada archivo, la app pregunta si se desea borrar el original.
6. Si se intenta cerrar la ventana durante una conversión, se pide confirmación para cancelar y salir.

## Formatos

- Entrada: `.webm`, `.mkv`, `.mov`, `.avi`, `.mp4`, `.m4v`, `.flv`, `.wmv`, `.ts`.
- Salida: `.mp4` con video H.264 (`libx264`, preset `veryfast`, CRF 23) y audio AAC 128 kbps, con `+faststart`.

## Datos del usuario

La aplicación no guarda configuración, historial ni descargas. Únicamente, si falla una conversión, escribe el detalle en `convertidor-de-video-a-mp4-errores.log` en la misma carpeta del video original. El instalador no crea datos de usuario fuera de la carpeta de instalación.

## Estructura del proyecto

```text
convertir_a_mp4.py       Código fuente de la aplicación
convertir-a-mp4.spec     Especificación de PyInstaller (--onedir)
convertir-a-mp4.bat      Lanzador para ejecutar desde el código
requirements.txt         Dependencias de ejecución
requirements-build.txt   Dependencias de compilación
README.md                Este archivo
LICENSE                  Licencia MIT del código propio
THIRD_PARTY_NOTICES.md   Avisos de componentes de terceros
.gitignore               Artefactos y datos locales ignorados por Git
assets/
  icon.ico               Icono de la aplicación (múltiples tamaños)
  icon.png               Icono en PNG (512×512)
  check_on.png           Recurso visual
  check_off.png          Recurso visual
bin/
  ffmpeg.exe             FFmpeg 9.1 (GPLv3, incluido en el paquete)
  ffprobe.exe            FFprobe 9.1 (GPLv3, incluido en el paquete)
licenses/
  GPL-3.0.txt            Licencia GPLv3 de FFmpeg
  FFmpeg-README.txt      Información de la build de FFmpeg
  tkinterdnd2-LICENSE.txt Licencia MIT de tkinterdnd2
installer/
  convertir-a-mp4.iss    Script de Inno Setup
  Output/                Instalador generado (no se versiona)
docs/
  build_log.md           Registro de compilación y verificación
  interfaz.png           Captura de la interfaz de la aplicación
dist/
  convertidor-de-video-a-mp4/   Salida de PyInstaller (no se versiona)
```

## Compilación

Herramientas usadas: Python 3.14.11, PyInstaller 6.22.3 e Inno Setup 6.

Instalar dependencias:

```bash
pip install -r requirements.txt -r requirements-build.txt
```

Colocar `ffmpeg.exe` y `ffprobe.exe` en `bin\` (build usada: `9.1-essentials_build-www.gyan.dev`, ver `THIRD_PARTY_NOTICES.md`).

Generar el ejecutable (--onedir):

```bash
pyinstaller --noconfirm --clean convertir-a-mp4.spec
```

El resultado queda en `dist\convertidor-de-video-a-mp4\convertidor-de-video-a-mp4.exe`, junto con `_internal\`, `bin\`, `licenses\` y los avisos legales.

Generar el instalador:

```bash
"C:\Users\<usuario>\AppData\Local\Programs\Inno Setup 6\ISCC.exe" installer\convertir-a-mp4.iss
```

El instalador queda en `installer\Output\convertidor-de-video-a-mp4-Setup.exe`. No se versiona en Git; se publica como asset de la Release junto con su SHA-256.

## Licencias

- Código propio: licencia MIT (`LICENSE`), © 2026 Simón Diaz.
- FFmpeg/FFprobe incluidos: GNU GPLv3 (`licenses/GPL-3.0.txt`).
- tkinterdnd2: licencia MIT (`licenses/tkinterdnd2-LICENSE.txt`).

Ver `THIRD_PARTY_NOTICES.md` para el detalle de cada componente.

## Créditos

Desarrollado por **Simón Diaz**.
