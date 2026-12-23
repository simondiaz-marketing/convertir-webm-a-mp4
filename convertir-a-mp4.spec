# -*- mode: python ; coding: utf-8 -*-
# PyInstaller (--onedir) para Convertidor de video a MP4.
#
# Compilación:
#   pyinstaller --noconfirm --clean convertir-a-mp4.spec
# Salida:
#   dist/convertidor-de-video-a-mp4/convertidor-de-video-a-mp4.exe
from pathlib import Path
import shutil

# --- Datos del proyecto -----------------------------------------------------
APP_NAME = 'convertidor-de-video-a-mp4'
ENTRY_POINT = 'convertir_a_mp4.py'
ICON = 'assets/icon.ico'

# Recursos que van dentro de _internal: [('origen', 'carpeta_destino')]
DATAS = [
    ('assets/icon.ico', 'assets'),
    ('assets/icon.png', 'assets'),
    ('assets/check_on.png', 'assets'),
    ('assets/check_off.png', 'assets'),
]

# Paquetes con datos/hooks dinámicos que collect_all debe recoger
COLLECT_PACKAGES = []

# Archivos copiados JUNTO al ejecutable, fuera de _internal (raíz de dist/APP_NAME)
BUNDLED_BIN_DIR = 'bin'
BUNDLED_BINARIES = [
    'ffmpeg.exe', 'ffprobe.exe',
]
LEGAL_FILES = [
    'LICENSE', 'THIRD_PARTY_NOTICES.md', 'README.md',
]
LEGAL_DIRS = [
    'licenses',
]
# ---------------------------------------------------------------------------

datas = list(DATAS)
binaries = []
hiddenimports = []
for _pkg in COLLECT_PACKAGES:
    from PyInstaller.utils.hooks import collect_all
    _datas, _binaries, _hidden = collect_all(_pkg)
    datas += _datas
    binaries += _binaries
    hiddenimports += _hidden

a = Analysis(
    [ENTRY_POINT],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[ICON],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=APP_NAME,
)

# Copias posteriores a COLLECT: binarios y avisos legales van junto al ejecutable.
_proyecto = Path(SPECPATH)
_destino = Path(DISTPATH) / APP_NAME
if BUNDLED_BIN_DIR and BUNDLED_BINARIES:
    _bin_destino = _destino / BUNDLED_BIN_DIR
    _bin_destino.mkdir(parents=True, exist_ok=True)
    for _nombre in BUNDLED_BINARIES:
        shutil.copy2(_proyecto / BUNDLED_BIN_DIR / _nombre, _bin_destino / _nombre)
for _nombre in LEGAL_FILES:
    shutil.copy2(_proyecto / _nombre, _destino / _nombre)
for _dir in LEGAL_DIRS:
    _origen = _proyecto / _dir
    _destino_dir = _destino / _dir
    _destino_dir.mkdir(parents=True, exist_ok=True)
    for _archivo in _origen.iterdir():
        if _archivo.is_file():
            shutil.copy2(_archivo, _destino_dir / _archivo.name)
