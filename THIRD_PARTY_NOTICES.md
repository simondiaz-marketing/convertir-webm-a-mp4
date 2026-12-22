# Avisos de componentes de terceros

Este proyecto incluye componentes de terceros con sus propias licencias. La
licencia MIT de este proyecto se aplica únicamente al código propio y no
sustituye las licencias de los componentes listados aquí.

## FFmpeg (incluido en el instalador)

- **Componente:** FFmpeg y FFprobe.
- **Versión:** `9.1-essentials_build-www.gyan.dev` (build estática de 64 bits).
- **Origen de la build:** https://www.gyan.dev/ffmpeg/builds/
- **Archivos incluidos:** `bin/ffmpeg.exe` y `bin/ffprobe.exe`, distribuidos sin
  modificaciones.
- **Licencia:** GNU General Public License, versión 3 (GPLv3), porque la build
  se compiló con `--enable-gpl --enable-version3`.
- **Texto completo de la licencia:** `licenses/GPL-3.0.txt`.
- **Información de compilación y bibliotecas:** `licenses/FFmpeg-README.txt`.
- **Código fuente correspondiente de FFmpeg:**
  https://github.com/FFmpeg/FFmpeg/commit/74e4393595
- **Scripts de compilación de la build de gyan.dev:**
  https://github.com/GyanD/codexffmpeg

Los binarios de FFmpeg se ejecutan como programas separados invocados por la
aplicación. El código fuente correspondiente y los scripts de compilación están
disponibles en los enlaces anteriores.

## tkinterdnd2

- **Versión incluida:** `0.7.0`.
- **Licencia:** MIT.
- **Texto completo:** `licenses/tkinterdnd2-LICENSE.txt`.
- **Proyecto:** https://github.com/Eliav2/tkinterdnd2

Incluye la extensión TkDnD 2 (tkdnd), con su propia licencia incluida en el
paquete distribuido por tkinterdnd2.

## Python, Tkinter y otras dependencias

El ejecutable empaquetado con PyInstaller incluye el intérprete de Python, las
bibliotecas estándar y Tkinter/Tcl/Tk instaladas durante la compilación. Cada
una mantiene su propia licencia y sus avisos de copyright.
