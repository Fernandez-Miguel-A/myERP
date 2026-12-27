@echo off
setlocal

rem Trabajar siempre en la carpeta donde esta este .bat
cd /d "%~dp0"

set "OUT=build_pyc_to_exe"

echo Compilando archivos .py ...
py -3.13 -m compileall -b -x "[\\/]_build[\\/]|[\\/]main\.py$" .
if errorlevel 1 (
    echo ERROR: fallo la compilacion. No se copiaron archivos.
    pause
    exit /b 1
)

echo Moviendo archivos .pyc a "%OUT%" ...
rem /S   = incluye subcarpetas (omite las vacias)
rem /MOV = mueve: copia y luego borra el original
rem /IS  = mueve tambien si ya hay un archivo igual en la salida
rem /XD  = excluye __pycache__, _build y la propia carpeta de salida
rem /XF  = excluye los __init__.pyc y main.pyc
robocopy . "%OUT%" *.pyc /S /MOV /IS /XD __pycache__ _build "%OUT%" /XF __init__.pyc main.pyc /NJH /NJS /NP

rem En robocopy, un codigo de 8 o mayor indica un error
if errorlevel 8 (
    echo ERROR: fallo al mover los archivos.
    pause
    exit /b 1
)

echo Copiando archivos __init__.py y main.py a "%OUT%" ...
rem Sin /MOV: los originales quedan en el proyecto
robocopy . "%OUT%" __init__.py main.py /S /XD __pycache__ _build "%OUT%" /NJH /NJS /NP

if errorlevel 8 (
    echo ERROR: fallo la copia de los __init__.py y main.py.
    pause
    exit /b 1
)

echo Copiando la carpeta imagenes a "%OUT%" ...
rem /E = incluye todas las subcarpetas, tambien las vacias
robocopy imagenes "%OUT%\imagenes" /E /NJH /NJS /NP

if errorlevel 8 (
    echo ERROR: fallo la copia de la carpeta imagenes.
    pause
    exit /b 1
)

echo Copiando _build_EXE.bat a "%OUT%" ...
robocopy . "%OUT%" _build_EXE.bat /NJH /NJS /NP

if errorlevel 8 (
    echo ERROR: fallo la copia de _build_EXE.bat.
    pause
    exit /b 1
)
if not exist "%OUT%\_build_EXE.bat" echo AVISO: no se encontro _build_EXE.bat en esta carpeta.

del /s /q __init__.pyc >nul 2>&1
rem Borra un main.pyc que haya quedado de una compilacion anterior
if exist "%OUT%" del /s /q "%OUT%\main.pyc" >nul 2>&1
echo Listo.
pause
exit /b 0
