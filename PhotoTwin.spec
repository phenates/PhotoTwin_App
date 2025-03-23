# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['PhotoTwin_App.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('README.md', '.'),
        ('icon-32.png', '.'),
    ],
    hiddenimports=[
        'PIL',
        'PIL._tkinter_finder',
        'imagehash',
        'exifread',
        'rich',
        'rich.markdown',
        'rich.console',
        'ttkthemes',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PhotoTwin',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon-32.png'
) 