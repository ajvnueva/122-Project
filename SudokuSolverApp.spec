# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src/sudoku/main.py'],
    pathex=['src', 'src/sudoku'],
    binaries=[],
    datas=[('src/sudoku/backend/*.class', 'backend')],
    hiddenimports=['util.solver_bridge'],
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
    name='SudokuSolverApp',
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
