# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:/Users/MIGUEL A. FERNANDEZ/Desktop/Trabajos_Varios/Gestor_nuevo/myERP/main.py'],
    pathex=['C:/Users/MIGUEL A. FERNANDEZ/Desktop/Trabajos_Varios/Gestor_nuevo/myERP'],
    binaries=[],
    datas=[('C:/Users/MIGUEL A. FERNANDEZ/Desktop/Trabajos_Varios/Gestor_nuevo/myERP/ui_files', 'ui_files'), ('C:/Users/MIGUEL A. FERNANDEZ/Desktop/Trabajos_Varios/Gestor_nuevo/myERP/libs', 'libs'), ('C:/Users/MIGUEL A. FERNANDEZ/Desktop/Trabajos_Varios/Gestor_nuevo/myERP/imagenes', 'imagenes')],
    hiddenimports=['database', 'main_window', 'database_v1', 'models', 'pages', 'libs.conectores', 'ui_files.get_api_key', 'ui_files.nuevo_CORREO', '_MSJ'],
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
    name='main',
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
    icon=['C:/ghidra_12.2_PUBLIC_20261016/ghidra_12.2_PUBLIC/support/ghidra.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='main',
)
