# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\Gamer\\Desktop\\desing\\python\\StudioMD_Manager\\main.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\Gamer\\Desktop\\desing\\python\\StudioMD_Manager\\assets', 'assets'), ('C:\\Users\\Gamer\\Desktop\\desing\\python\\StudioMD_Manager\\COMO-ABRIR-O-STUDIOMD.txt', '.'), ('C:\\Users\\Gamer\\Desktop\\desing\\python\\StudioMD_Manager\\.venv\\Lib\\site-packages\\customtkinter', 'customtkinter')],
    hiddenimports=['fpdf', 'qrcode'],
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
    name='StudioMD Manager',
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
    version='C:\\Users\\Gamer\\Desktop\\desing\\python\\StudioMD_Manager\\version_info.txt',
    icon=['C:\\Users\\Gamer\\Desktop\\desing\\python\\StudioMD_Manager\\assets\\studiomd.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='StudioMD Manager',
)
