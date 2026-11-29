import os
import sys

# Ensure repository root is on sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from PyQt6 import QtWidgets, QtCore, QtGui
from app_Main import App
from appGUI import VisPyPatches

VisPyPatches.apply_patches()

def main():
    os.makedirs('docs/img', exist_ok=True)

    qapp = QtWidgets.QApplication(['FlatCAM'])
    QtWidgets.qApp = qapp

    fc = App(qapp=qapp)
    fc.ui.resize(1366, 850)
    fc.ui.show()
    qapp.processEvents()

    gbr_file = os.path.join(BASE_DIR, 'assets', 'examples', 'files', 'test.gbr').replace('\\', '/')

    def capture(name):
        qapp.processEvents()
        path = os.path.join('docs', 'img', name)
        pix = fc.ui.grab()
        pix.save(path)
        print(f"Captured: {path} ({pix.width()}x{pix.height()})")

    # Sequence of steps using singleShot timers to allow Qt event loop & rendering to update cleanly
    def step_01_main():
        print("--> Step 1: Main Interface")
        capture('01_main_interface.png')
        QtCore.QTimer.singleShot(700, step_02_open_gerber)

    def step_02_open_gerber():
        print("--> Step 2: Open Gerber")
        fc.shell.exec_command(f'open_gerber "{gbr_file}" -outname bot_copper')
        fc.shell.exec_command('plot_all')
        try:
            fc.on_zoom_fit()
        except Exception:
            pass
        qapp.processEvents()
        capture('02_open_gerber.png')
        QtCore.QTimer.singleShot(700, step_03_gerber_selected)

    def step_03_gerber_selected():
        print("--> Step 3: Gerber Selected Tab (Isolation Settings)")
        try:
            fc.collection.set_active('bot_copper')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
            obj = fc.collection.get_by_name('bot_copper')
            if hasattr(obj, 'ui'):
                obj.ui.iso_tool_dia_entry.set_value(0.2)
                obj.ui.iso_passes_entry.set_value(2)
                obj.ui.iso_overlap_entry.set_value(15.0)
        except Exception as e:
            print("Step 3 error:", e)
        qapp.processEvents()
        capture('03_gerber_selected_tab.png')
        QtCore.QTimer.singleShot(700, step_04_isolation_geo)

    def step_04_isolation_geo():
        print("--> Step 4: Isolation Geometry")
        fc.shell.exec_command('isolate bot_copper -dia 0.2 -passes 2 -overlap 15 -combine True -outname bot_copper_iso')
        fc.shell.exec_command('plot_all')
        try:
            fc.on_zoom_fit()
        except Exception:
            pass
        qapp.processEvents()
        capture('04_isolation_toolpaths.png')
        QtCore.QTimer.singleShot(700, step_05_geometry_cncjob)

    def step_05_geometry_cncjob():
        print("--> Step 5: Geometry CNC Job Tab")
        try:
            fc.collection.set_active('bot_copper_iso')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
            iso_obj = fc.collection.get_by_name('bot_copper_iso')
            if hasattr(iso_obj, 'ui'):
                iso_obj.ui.cutz_entry.set_value(-0.04)
                iso_obj.ui.travelz_entry.set_value(2.0)
                iso_obj.ui.feedrate_entry.set_value(150.0)
                iso_obj.ui.feedrate_z_entry.set_value(60.0)
                iso_obj.ui.spindlespeed_entry.set_value(12000)
                idx = iso_obj.ui.pp_geometry_name_cb.findText('grbl_11')
                if idx >= 0:
                    iso_obj.ui.pp_geometry_name_cb.setCurrentIndex(idx)
        except Exception as e:
            print("Step 5 error:", e)
        qapp.processEvents()
        capture('05_geometry_cncjob_tab.png')
        QtCore.QTimer.singleShot(700, step_06_cncjob_toolpath)

    def step_06_cncjob_toolpath():
        print("--> Step 6: CNC Job Toolpath")
        try:
            fc.shell.exec_command('cncjob bot_copper_iso -z_cut -0.04 -z_move 2.0 -feedrate 150 -feedrate_z 60 -spindlespeed 12000 -pp grbl_11 -dia 0.2 -outname bot_copper_iso_cnc')
            fc.shell.exec_command('plot_all')
            fc.on_zoom_fit()
            fc.collection.set_active('bot_copper_iso_cnc')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
        except Exception as e:
            print("Step 6 error:", e)
        qapp.processEvents()
        capture('06_cncjob_toolpath_canvas.png')
        QtCore.QTimer.singleShot(700, step_07_cutout_tool)

    def step_07_cutout_tool():
        print("--> Step 7: Tool CutOut")
        try:
            fc.cutout_tool.run(toggle=True)
            fc.ui.notebook.setCurrentWidget(fc.ui.tool_tab)
            fc.cutout_tool.dia_entry.set_value(2.0)
            fc.cutout_tool.margin_entry.set_value(0.5)
            fc.cutout_tool.gapsize_entry.set_value(2.0)
            fc.cutout_tool.gaps_cb.setCurrentText('4')
        except Exception as e:
            print("Step 7 error:", e)
        qapp.processEvents()
        capture('07_board_cutout_tool.png')
        QtCore.QTimer.singleShot(700, step_08_preferences)

    def step_08_preferences():
        print("--> Step 8: Preferences")
        try:
            fc.on_preferences()
        except Exception as e:
            print("Step 8 error:", e)
        qapp.processEvents()
        capture('08_preferences_general.png')
        QtCore.QTimer.singleShot(500, finish)

    def finish():
        print("All 8 screenshots successfully generated!")
        qapp.quit()

    QtCore.QTimer.singleShot(1000, step_01_main)
    qapp.exec()

if __name__ == '__main__':
    main()
