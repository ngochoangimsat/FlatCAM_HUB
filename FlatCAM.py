import sys
import os

# When packaged with PyInstaller, ensure the application root directory is the working directory
# and register all DLL directories so Windows dynamic linker can resolve native libraries (ortools, gdal, geos, etc.)
if getattr(sys, 'frozen', False):
    _app_dir = os.path.dirname(os.path.abspath(sys.executable))
    os.chdir(_app_dir)
    if hasattr(sys, '_MEIPASS'):
        if sys._MEIPASS not in sys.path:
            sys.path.insert(0, sys._MEIPASS)
        if sys.platform == "win32" and hasattr(os, 'add_dll_directory'):
            try:
                os.add_dll_directory(sys._MEIPASS)
            except Exception:
                pass
            for root, dirs, files in os.walk(sys._MEIPASS):
                if any(f.lower().endswith('.dll') for f in files):
                    try:
                        os.add_dll_directory(root)
                    except Exception:
                        pass

if __name__ == '__main__' and '--check-native-dependencies' in sys.argv:
    # Run inside the frozen executable, without creating the application UI.
    # A successful solve checks native DLL loading as well as the Python wrapper.
    from ortools.constraint_solver import pywrapcp
    solver = pywrapcp.Solver('FlatCAM native dependency check')
    value = solver.IntVar(0, 2, 'value')
    solver.Add(value == 1)
    phase = solver.Phase([value], solver.CHOOSE_FIRST_UNBOUND, solver.ASSIGN_MIN_VALUE)
    if not solver.Solve(phase):
        sys.exit(1)
    # FlatCAM uses Tcl through tkinter for scripting; Qt replaces only the UI.
    import tkinter
    interpreter = tkinter.Tcl()
    if interpreter.eval('expr {6 * 7}') != '42':
        sys.exit(1)
    # Check the real startup import chain and run the full App constructor.
    # App parses argv at class creation, so remove diagnostic option first.
    sys.argv.remove('--check-native-dependencies')
    try:
        from PyQt6 import QtWidgets, QtCore
        from qt6_compat import Qt
        from app_Main import App
        from appGUI import VisPyPatches
        VisPyPatches.apply_patches()
        _test_qapp = QtWidgets.QApplication(['FlatCAM', '--headless'])
        QtWidgets.qApp = _test_qapp
        _test_fc = App(qapp=_test_qapp)
        _test_fc.quit_application()
        sys.exit(0)
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)

from PyQt6 import QtWidgets
from PyQt6.QtCore import QSettings
from qt6_compat import Qt
from app_Main import App
from appGUI import VisPyPatches

from multiprocessing import freeze_support
# import copyreg
# import types

if sys.platform == "win32":
    # cx_freeze 'module win32' workaround
    pass

MIN_VERSION_MAJOR = 3
MIN_VERSION_MINOR = 5


def debug_trace():
    """
    Set a tracepoint in the Python debugger that works with Qt
    :return: None
    """
    from PyQt6.QtCore import pyqtRemoveInputHook
    # from pdb import set_trace
    pyqtRemoveInputHook()
    # set_trace()


if __name__ == '__main__':
    # All X11 calling should be thread safe otherwise we have strange issues
    # QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_X11InitThreads)
    # NOTE: Never talk to the GUI from threads! This is why I commented the above.
    freeze_support()

    major_v = sys.version_info.major
    minor_v = sys.version_info.minor
    # Supported Python version is >= 3.5
    if major_v >= MIN_VERSION_MAJOR:
        if minor_v >= MIN_VERSION_MINOR:
            pass
        else:
            print("FlatCAM uses PYTHON 3 or later. The version minimum is %s.%s\n"
                  "Your Python version is: %s.%s" % (MIN_VERSION_MAJOR, MIN_VERSION_MINOR, str(major_v), str(minor_v)))

            if minor_v >= 8:
                os._exit(0)
            else:
                sys.exit(0)
    else:
        print("FlatCAM uses PYTHON 3 or later. The version minimum is %s.%s\n"
              "Your Python version is: %s.%s" % (MIN_VERSION_MAJOR, MIN_VERSION_MINOR, str(major_v), str(minor_v)))
        sys.exit(0)

    debug_trace()
    VisPyPatches.apply_patches()

    # apply High DPI support
    settings = QSettings("Open Source", "FlatCAM")
    if settings.contains("hdpi"):
        hdpi_support = settings.value('hdpi', type=int)
    else:
        hdpi_support = 0

    if hdpi_support == 2:
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    else:
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"

    # if hdpi_support == 2:
    #     tst_screen = QtWidgets.QApplication(sys.argv)
    #     if tst_screen.screens()[0].geometry().width() > 1930 or tst_screen.screens()[1].geometry().width() > 1930:
    #         QGuiApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    #         del tst_screen
    # else:
    #     QGuiApplication.setAttribute(Qt.AA_EnableHighDpiScaling, False)

    # Qt 6 enables high-DPI scaling by default and removed the Qt 5
    # AA_EnableHighDpiScaling application attribute.

    app = QtWidgets.QApplication(sys.argv)
    # PyQt5 exposed the current application as QtWidgets.qApp; Qt6 does not.
    QtWidgets.qApp = app

    # apply style
    settings = QSettings("Open Source", "FlatCAM")
    if settings.contains("style"):
        style = settings.value('style', type=str)
        app.setStyle(style)

    fc = App(qapp=app)
    sys.exit(app.exec())
    # app.exec()
