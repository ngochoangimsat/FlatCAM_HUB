# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec file for FlatCAM 8.995 (PyQt6 / Modernized Edition)

Build command:
    pyinstaller FlatCAM.spec
"""

import sys
import os
import sysconfig
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_all, collect_dynamic_libs

try:
    import tkinter
    TKINTER_DIR = os.path.dirname(os.path.abspath(tkinter.__file__))
except Exception:
    TKINTER_DIR = None

block_cipher = None

BASE_DIR = os.path.abspath(SPECPATH if 'SPECPATH' in globals() else os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0] else os.getcwd())
PYTHON_STDLIB = sysconfig.get_path('stdlib')
if TKINTER_DIR:
    PYTHON_STDLIB = os.path.dirname(TKINTER_DIR)

# Collect data files
datas = [
    (os.path.join(BASE_DIR, 'assets'), 'assets'),
    (os.path.join(BASE_DIR, 'locale'), 'locale'),
    (os.path.join(BASE_DIR, 'preprocessors'), 'preprocessors'),
    (os.path.join(BASE_DIR, 'docs'), 'docs'),
    (os.path.join(BASE_DIR, 'excams'), 'excams'),
    (os.path.join(BASE_DIR, 'config'), 'config'),
    (os.path.join(BASE_DIR, 'qt6_compat.py'), '.'),
    (os.path.join(BASE_DIR, 'appGUI', 'VisPyData'), 'appGUI/VisPyData'),
]

# Collect VisPy shaders and data
datas += collect_data_files('vispy')

# Python installed tkinter outside the virtual environment's directory.  Add
# the base stdlib explicitly so PyInstaller can resolve tkinter/__init__.py
# and its submodules as well as the _tkinter extension collected by its hook.
if TKINTER_DIR and os.path.isdir(TKINTER_DIR):
    datas.append((TKINTER_DIR, 'tkinter'))

# Hidden imports that dynamic loaders or plugins require
hiddenimports = [
    'PyQt6',
    'PyQt6.sip',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.QtPrintSupport',
    'PyQt6.QtSvg',
    'PyQt6.QtOpenGL',
    'PyQt6.QtOpenGLWidgets',
    'vispy',
    'vispy.app.backends._qt',
    'vispy.app.backends._pyqt6',
    'vispy.visuals',
    'vispy.glsl',
    'shapely',
    'shapely.geometry',
    'shapely.ops',
    'shapely.affinity',
    'ezdxf',
    'svglib',
    'svglib.svglib',
    'svg.path',
    'reportlab',
    'qrcode',
    'rasterio',
    'rtree',
    'ortools',
    'ortools.constraint_solver',
    'dill',
    'simplejson',
    'serial',
    'serial.tools.list_ports',
    # Tcl is used by FlatCAM's command shell and script objects, even with Qt UI.
    'tkinter',
    '_tkinter',
]

# Add all app modules
hiddenimports += collect_submodules('appCommon')
hiddenimports += collect_submodules('appEditors')
hiddenimports += collect_submodules('appGUI')
hiddenimports += collect_submodules('appObjects')
hiddenimports += collect_submodules('appParsers')
hiddenimports += collect_submodules('appTools')
hiddenimports += collect_submodules('preprocessors')
hiddenimports += collect_submodules('tclCommands')
hiddenimports += ['descartes', 'descartes.patch']
if TKINTER_DIR and os.path.isdir(TKINTER_DIR):
    hiddenimports += collect_submodules('tkinter')

# Python 3.14's tkinter package is provided by the base interpreter rather
# than the virtualenv.  When ModuleGraph cannot resolve it through hidden
# imports, add the package's Python modules explicitly as PYMODULE entries.
tkinter_pure = []
if TKINTER_DIR and os.path.isdir(TKINTER_DIR):
    for root, _, files in os.walk(TKINTER_DIR):
        for filename in files:
            if not filename.endswith('.py'):
                continue
            source = os.path.join(root, filename)
            relative = os.path.relpath(source, TKINTER_DIR)
            module_parts = os.path.splitext(relative)[0].replace(os.sep, '.').split('.')
            if module_parts[-1] == '__init__':
                module_parts = module_parts[:-1]
            module_name = '.'.join(['tkinter'] + module_parts) if module_parts else 'tkinter'
            tkinter_pure.append((module_name, source, 'PYMODULE'))

binaries = []
# OR-Tools loads these DLLs explicitly from ortools/.libs on Windows.
# Hidden imports collect _pywrapcp.pyd but do not preserve this DLL directory.
binaries += collect_dynamic_libs('ortools')
freetype_dll_x64 = os.path.join(BASE_DIR, 'appGUI', 'VisPyData', 'data', 'freetype', 'freetype253_x64.dll')
if os.path.exists(freetype_dll_x64):
    binaries.append((freetype_dll_x64, 'appGUI/VisPyData/data/freetype'))

# Collect all data, native binaries, and hidden imports for C/Cython extensions
for pkg in ['PyQt6', 'rasterio', 'shapely', 'ortools', 'rtree']:
    try:
        p_datas, p_binaries, p_hidden = collect_all(pkg)
        datas += p_datas
        binaries += p_binaries
        hiddenimports += p_hidden
    except Exception:
        pass

a = Analysis(
    ['FlatCAM.py'],
    pathex=[BASE_DIR, PYTHON_STDLIB],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[os.path.join(BASE_DIR, 'tools', 'pyi_rth_ortools.py')],
    excludes=['PyQt5', 'PySide2', 'PySide6', 'matplotlib.tests', 'scipy.spatial.tests'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

for tkinter_module in tkinter_pure:
    if tkinter_module[0] not in {entry[0] for entry in a.pure}:
        a.pure.append(tkinter_module)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='FlatCAM',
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
    icon=os.path.join(BASE_DIR, 'assets', 'resources', 'flatcam_icon256.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='FlatCAM',
)
