# Registro de compilación y empaquetado

## 2026-12-22 — Convertidor de video a MP4 1.1.0 (renombrado y multiformatos)

- Nombre visible actualizado a **Convertidor de video a MP4** en el título de la ventana, el instalador, los accesos directos, el README y la documentación.
- Ejecutable y artefactos renombrados en `.spec` e `.iss` a `convertidor-de-video-a-mp4.exe` y `convertidor-de-video-a-mp4-Setup.exe`.
- La interfaz muestra en la zona de arrastre los formatos admitidos (WEBM · MKV · MOV · AVI · MP4 · M4V · FLV · WMV · TS) y la salida (MP4 con video H.264 y audio AAC). El diálogo de archivos filtra por esos formatos.
- Registro de errores renombrado a `convertidor-de-video-a-mp4-errores.log`.
- Captura `docs/interfaz.png` actualizada.

### Compilación

- Versión `1.1.0` sincronizada en README e instalador; se conserva el `AppId` estable del instalador para actualizar instalaciones anteriores.
- Python 3.14.11, PyInstaller 6.22.3, Inno Setup 6.7.4 y Gitleaks 8.30.1.
- Comandos:
  ```bash
  python -m PyInstaller --noconfirm --clean convertir-a-mp4.spec
  ISCC.exe installer\convertir-a-mp4.iss
  ```
- `dist\convertidor-de-video-a-mp4\` — 237 MB (incluye `bin\ffmpeg.exe`, `bin\ffprobe.exe`, `licenses\` y avisos legales).
- `installer\Output\convertidor-de-video-a-mp4-Setup.exe` — 70 557 480 bytes (67,3 MB).
- SHA-256 del instalador:
  `fc677496b50f1db1859f63a2047670b863285d146f4b799f67bbeed2e59e872b`

### Verificación aislada (carpeta temporal en `%LOCALAPPDATA%\Temp\opencode`)

1. **Ejecutable portátil copiado aislado**: arrancó con el entorno redirigido y permaneció abierto; no creó archivos junto al `.exe`.
2. **Instalación silenciosa** (`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /DIR=<temporal> /TASKS=desktopicon`): código 0; se instalaron `convertidor-de-video-a-mp4.exe`, `unins000.exe`, `_internal\`, `bin\`, `licenses\`, `LICENSE`, `README.md` y `THIRD_PARTY_NOTICES.md`. `ffmpeg.exe -version` y `ffprobe.exe -version` devolvieron código 0 (FFmpeg/FFprobe 9.1). Se crearon accesos directos en menú Inicio y escritorio.
3. **App instalada**: arrancó con el entorno redirigido, permaneció abierta y no creó datos en la carpeta de instalación.
4. **Desinstalación silenciosa** (`unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`): código 0; se eliminaron carpeta de instalación y accesos directos; un archivo de datos temporales del usuario quedó intacto.
5. Carpeta temporal eliminada; los datos reales del usuario no se tocaron.
6. **Gitleaks** (`gitleaks detect --source . --no-git --redact --verbose`): sin hallazgos.
- 2026-12-23: repositorio renombrado en GitHub a `simondiaz-marketing/convertidor-de-video-a-mp4` (GitHub redirige la URL anterior) y remoto local actualizado.
- Pendiente: commit/push y publicación de la nueva Release, solo con confirmación explícita.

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
| Repositorio | GitHub privado: https://github.com/simondiaz-marketing/convertidor-de-video-a-mp4 (renombrado el 2026-12-23; antes `convertir-webm-a-mp4`) |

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

- Repositorio publicado en GitHub (privado) como `simondiaz-marketing/convertidor-de-video-a-mp4`, rama `main`.
- Release `v1.0.0` publicada con el instalador y `SHA256SUMS.txt` como assets:
  https://github.com/simondiaz-marketing/convertidor-de-video-a-mp4/releases/tag/v1.0.0
- El instalador y el ejecutable no están firmados digitalmente; Windows SmartScreen puede mostrar un aviso en la primera ejecución (documentado en el README).
