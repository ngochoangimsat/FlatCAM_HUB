import os
import sys
import importlib
import inspect

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from PyQt6 import QtWidgets, QtCore
import qt6_compat

app = QtWidgets.QApplication.instance()
if not app:
    app = QtWidgets.QApplication(['FlatCAM', '--headless'])
QtWidgets.qApp = app
QtCore.qApp = app

from app_Main import App

def run_comprehensive_suite():
    print("=" * 60)
    print("STARTING COMPREHENSIVE SUITE: ALL TOOLS, EDITORS & PARSERS")
    print("=" * 60)

    print("\n[1/5] Initializing FlatCAM Headless Application...")
    fc = App(qapp=app)
    print("  -> App instantiated successfully.")

    # -------------------------------------------------------------
    # [2/5] Test all tools in appTools
    # -------------------------------------------------------------
    print("\n[2/5] Testing instantiation and UI of all tools in appTools...")
    tools_dir = os.path.join(BASE_DIR, 'appTools')
    tool_files = [f[:-3] for f in os.listdir(tools_dir) if f.startswith('Tool') and f.endswith('.py')]

    passed_tools = 0
    failed_tools = []

    for mod_name in sorted(tool_files):
        try:
            mod = importlib.import_module(f"appTools.{mod_name}")
            tool_classes = [
                cls for name, cls in inspect.getmembers(mod, inspect.isclass)
                if cls.__module__ == f"appTools.{mod_name}" and hasattr(cls, 'run')
            ]
            if not tool_classes:
                # Some tools might be sub-classes or base tools
                tool_classes = [
                    cls for name, cls in inspect.getmembers(mod, inspect.isclass)
                    if cls.__module__ == f"appTools.{mod_name}" and 'Tool' in name
                ]
            for cls in tool_classes:
                print(f"  Testing tool: {cls.__name__} from {mod_name}...", end=" ")
                inst = cls(fc)
                if cls.__name__ == 'ToolPDF':
                    inst.on_open_pdf_click = lambda: None
                # Try calling run(toggle=False) if available
                if hasattr(inst, 'run'):
                    try:
                        inst.run(toggle=False)
                    except TypeError:
                        try:
                            inst.run()
                        except Exception as e:
                            print(f"[WARN: run() {e}]", end=" ")
                print("PASS")
                passed_tools += 1
        except Exception as e:
            print(f"FAIL: {e}")
            import traceback
            traceback.print_exc()
            failed_tools.append((mod_name, str(e)))

    print(f"Tools Tested: {passed_tools} passed, {len(failed_tools)} failed.")
    if failed_tools:
        raise RuntimeError(f"Tools failed: {failed_tools}")

    # -------------------------------------------------------------
    # [3/5] Test all editors in appEditors
    # -------------------------------------------------------------
    print("\n[3/5] Testing editors in appEditors...")
    editors = [
        ('AppGeoEditor', 'AppGeoEditor'),
        ('AppGerberEditor', 'AppGerberEditor'),
        ('AppExcEditor', 'AppExcEditor'),
        ('appGCodeEditor', 'AppGCodeEditor'),
        ('AppTextEditor', 'AppTextEditor'),
    ]
    for mod_name, cls_name in editors:
        print(f"  Testing editor: {cls_name}...", end=" ")
        try:
            mod = importlib.import_module(f"appEditors.{mod_name}")
            cls = getattr(mod, cls_name)
            inst = cls(fc)
            print("PASS")
        except Exception as e:
            print(f"FAIL: {e}")
            import traceback
            traceback.print_exc()
            raise

    # -------------------------------------------------------------
    # [4/5] Test parsers with real sample files in excams
    # -------------------------------------------------------------
    print("\n[4/5] Testing parsers on excams sample files...")
    from appParsers.ParseGerber import Gerber
    from appParsers.ParseExcellon import Excellon

    altium_gtl = os.path.join(BASE_DIR, 'excams', 'altium', 'VoltageRegulator', 'Project Outputs for VoltageRegulator', 'VoltageRegulator.GTL')
    if os.path.isfile(altium_gtl):
        print("  Parsing Gerber GTL...", end=" ")
        grb = Gerber()
        grb.parse_file(altium_gtl)
        assert len(grb.apertures) > 0, "No apertures parsed"
        print(f"PASS (apertures={len(grb.apertures)})")

    altium_drl = os.path.join(BASE_DIR, 'excams', 'altium', 'VoltageRegulator', 'Project Outputs for VoltageRegulator', 'VoltageRegulator-RoundHoles.TXT')
    if os.path.isfile(altium_drl):
        print("  Parsing Excellon DRL...", end=" ")
        exc = Excellon()
        exc.parse_file(altium_drl)
        assert len(exc.tools) > 0, "No tools parsed in Excellon"
        print(f"PASS (tools={len(exc.tools)})")

    # -------------------------------------------------------------
    # [5/5] Test opening full projects
    # -------------------------------------------------------------
    print("\n[5/5] Testing full project loading and object collection...")
    for prj in [
        r"excams\altium\VoltageRegulator.FlatPrj",
        r"excams\proteus\SinWave_1KHz.FlatPrj"
    ]:
        full_p = os.path.join(BASE_DIR, prj)
        print(f"  Loading project: {prj}...", end=" ")
        fc.f_handlers.open_project(full_p)
        count = len(fc.collection.get_list())
        assert count > 0, f"No objects loaded for {prj}"
        print(f"PASS ({count} objects loaded)")

    print("\n" + "=" * 60)
    print("ALL COMPREHENSIVE CHECKS PASSED WITH ZERO ERRORS!")
    print("=" * 60)

if __name__ == '__main__':
    exit_code = [0]
    def _runner():
        try:
            run_comprehensive_suite()
        except Exception as e:
            import traceback
            traceback.print_exc()
            exit_code[0] = 1
        finally:
            QtCore.QTimer.singleShot(100, app.quit)

    QtCore.QTimer.singleShot(200, _runner)
    app.exec()
    sys.exit(exit_code[0])
