# Registro de compilación y empaquetado

## 2026-12-22 — Convertidor a MP4 1.0.0

### Decisiones confirmadas con el usuario

- Incluir FFmpeg y FFprobe dentro del instalador (sin requisito externo de PATH).
- Versión: `1.0.0`.
- Instalación por usuario (`PrivilegesRequired=lowest`, sin UAC).

### Ficha de contexto

| Dato | Valor |
|---|---|
| Nombre visible | Convertidor a MP4 |
| Ejecutable | `convertir-a-mp4.exe` |
| Punto de entrada | `convertir_a_mp4.py` |
| Stack | Python 3.14.11 + Tkinter + tkinterdnd2 0.7.0 |
| Empaquetado | PyInstaller 6.22.3 (`--onedir`) + Inno Setup 6.7.4 |
| Icono | `assets/icon.ico` |
| Publicador | Simón Diaz |
| FFmpeg incluido | `9.1-essentials_build-www.gyan.dev` (GPLv3) |
| Datos de usuario | Sin configuración ni historial; solo `convertidor-mp4-errores.log` junto al video si falla una conversión |
| Repositorio | GitHub privado: https://github.com/simondiaz-marketing/convertir-webm-a-mp4 |

### Adaptaciones al código

- `ruta_herramienta()` busca `ffmpeg.exe` y `ffprobe.exe` en `bin\` junto al ejecutable empaquetado y, si no están, recurre al `PATH`.
- Se actualizó `convertir-a-mp4.spec` a `--onedir` (salida en `dist\convertir-a-mp4\`), copiando `bin\`, `licenses\`, `LICENSE`, `THIRD_PARTY_NOTICES.md` y `README.md` junto al ejecutable.

### Herramientas

- Python 3.14.11
- PyInstaller 6.22.3
- Inno Setup 6.7.4 (`%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe`)
- Gitleaks 8.30.1

### Comandos

```bash
python -m PyInstaller --noconfirm --clean convertir-a-mp4.spec
ISCC.exe installer\convertir-a-mp4.iss
```

### Artefactos

- `dist\convertir-a-mp4\` — 237 MB (incluye `bin\ffmpeg.exe` y `bin\ffprobe.exe`).
- `installer\Output\convertir-a-mp4-Setup.exe` — 70 552 243 bytes (68 MB).
- SHA-256 del instalador:
  `ad054754aa441af540143a14a14fb530c5917b20fcd2bdb413ab77ced1785f20`

### Verificación aislada (carpeta temporal en `%LOCALAPPDATA%\Temp\opencode`)

1. **Ejecutable `--onedir` copiado aislado**: arrancó correctamente; `ffmpeg.exe -version` y `ffprobe.exe -version` devolvieron código 0 (FFmpeg/FFprobe 9.1); no creó archivos junto al `.exe` ni datos en el entorno redirigido.
2. **Instalación silenciosa** (`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /DIR=<temporal> /TASKS=desktopicon`): código de salida 0. Se instalaron `convertir-a-mp4.exe`, `_internal\`, `bin\`, `licenses\`, avisos legales, `README.md` y `unins000.exe`. Se crearon accesos directos en menú Inicio y escritorio.
3. **App instalada**: arrancó con el entorno redirigido; no creó datos en la carpeta de instalación ni en `%APPDATA%` temporal.
4. **Desinstalación silenciosa** (`unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`): código de salida 0; se eliminaron la carpeta de instalación y ambos accesos directos; un archivo de datos temporales del usuario quedó intacto.
5. Carpeta temporal eliminada; los datos reales del usuario no se tocaron.
6. **Gitleaks** (`gitleaks detect --source . --no-git --redact --verbose`): código de salida 0, sin hallazgos.

### Pendientes / notas

- Repositorio publicado en GitHub (privado) como `simondiaz-marketing/convertir-webm-a-mp4`, rama `main`.
- Release `v1.0.0` publicada con el instalador y `SHA256SUMS.txt` como assets:
  https://github.com/simondiaz-marketing/convertir-webm-a-mp4/releases/tag/v1.0.0
- El instalador y el ejecutable no están firmados digitalmente; Windows SmartScreen puede mostrar un aviso en la primera ejecución (documentado en el README).
