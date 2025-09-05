# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['123.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\苏世奇\\AppData\\Local\\Programs\\Python\\Python311\\Lib\\site-packages\\phone\\phone.dat', 'phone')],
    hiddenimports=['customtkinter', 'xlwings', 'openpyxl', 'win32com.client', 'phone', 'pythoncom', 'pywintypes'],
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
    a.binaries,
    a.datas,
    [],
    name='号码归属地查询助手',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
