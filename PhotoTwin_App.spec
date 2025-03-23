# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['PhotoTwin_App.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('README.md', '.'),  # Inclure le fichier README.md
        ('icon-32.png', '.'),  # Inclure l'icône
    ],
    hiddenimports=[],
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
    name='PhotoTwin_App',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # False pour une application sans console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'  # Icône de l'application
)
