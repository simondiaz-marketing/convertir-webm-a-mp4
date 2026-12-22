@echo off
setlocal
rem Lanzador: acepta archivos arrastrados y preserva rutas con espacios o &.
where py >nul 2>&1 && (
    py -3 "%~dp0convertir_a_mp4.py" %*
) || (
    python "%~dp0convertir_a_mp4.py" %*
)
