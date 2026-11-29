import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from PyQt6 import QtWidgets, QtCore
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

    altium_prj = os.path.join(BASE_DIR, 'excams', 'altium', 'VoltageRegulator.FlatPrj')
    proteus_prj = os.path.join(BASE_DIR, 'excams', 'proteus', 'SinWave_1KHz.FlatPrj')

    def capture(name):
        qapp.processEvents()
        path = os.path.join('docs', 'img', name)
        pix = fc.ui.grab()
        pix.save(path)
        print(f"Captured: {path} ({pix.width()}x{pix.height()})")

    # Step A1: Open Altium Project
    def step_a1():
        print("--> Case Altium 1: Loaded Project")
        fc.f_handlers.open_project(altium_prj)
        qapp.processEvents()
        try:
            fc.on_zoom_fit()
        except Exception:
            pass
        qapp.processEvents()
        capture('case_altium_01_loaded.png')
        QtCore.QTimer.singleShot(900, step_a2)

    # Step A2: Isolate VoltageRegulator.GBL
    def step_a2():
        print("--> Case Altium 2: Isolation on VoltageRegulator.GBL")
        try:
            fc.shell.exec_command('isolate VoltageRegulator.GBL -dia 0.2 -passes 2 -overlap 15 -combine True -outname VoltageRegulator_iso')
            fc.shell.exec_command('plot_all')
            fc.on_zoom_fit()
            fc.collection.set_active('VoltageRegulator_iso')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
        except Exception as e:
            print("Error step A2:", e)
        qapp.processEvents()
        capture('case_altium_02_isolation.png')
        QtCore.QTimer.singleShot(900, step_a3)

    # Step A3: CNC Job for Altium
    def step_a3():
        print("--> Case Altium 3: CNC Job for VoltageRegulator")
        try:
            fc.shell.exec_command('cncjob VoltageRegulator_iso -z_cut -0.04 -z_move 2.0 -feedrate 150 -feedrate_z 60 -spindlespeed 12000 -pp grbl_11 -dia 0.2 -outname VoltageRegulator_cnc')
            fc.shell.exec_command('plot_all')
            fc.on_zoom_fit()
            fc.collection.set_active('VoltageRegulator_cnc')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
        except Exception as e:
            print("Error step A3:", e)
        qapp.processEvents()
        capture('case_altium_03_cncjob.png')
        QtCore.QTimer.singleShot(900, step_a4)

    # Step A4: Excellon Drilling & Slots for Altium
    def step_a4():
        print("--> Case Altium 4: Excellon Round & Slot Holes")
        try:
            fc.collection.set_active('VoltageRegulator-RoundHoles.TXT')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
        except Exception as e:
            print("Error step A4:", e)
        qapp.processEvents()
        capture('case_altium_04_drills.png')
        QtCore.QTimer.singleShot(900, step_p1)

    # Step P1: Open Proteus Project
    def step_p1():
        print("--> Case Proteus 1: Loaded Project")
        fc.f_handlers.open_project(proteus_prj)
        qapp.processEvents()
        try:
            fc.on_zoom_fit()
        except Exception:
            pass
        qapp.processEvents()
        capture('case_proteus_01_loaded.png')
        QtCore.QTimer.singleShot(900, step_p2)

    # Step P2: Isolate Proteus Bottom Copper
    def step_p2():
        print("--> Case Proteus 2: Isolation Bottom Copper")
        try:
            fc.shell.exec_command('isolate "SIN_1KHz - CADCAM Bottom Copper.GBR" -dia 0.25 -passes 2 -overlap 15 -combine True -outname Sin1K_iso')
            fc.shell.exec_command('plot_all')
            fc.on_zoom_fit()
            fc.collection.set_active('Sin1K_iso')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
        except Exception as e:
            print("Error step P2:", e)
        qapp.processEvents()
        capture('case_proteus_02_isolation.png')
        QtCore.QTimer.singleShot(900, step_p3)

    # Step P3: Profile Cutout for Proteus
    def step_p3():
        print("--> Case Proteus 3: Profile Cutout")
        try:
            fc.cutout_tool.run(toggle=True)
            fc.ui.notebook.setCurrentWidget(fc.ui.tool_tab)
            fc.cutout_tool.dia_entry.set_value(2.0)
            fc.cutout_tool.margin_entry.set_value(0.1)
            fc.cutout_tool.gapsize_entry.set_value(2.5)
            fc.cutout_tool.gaps_cb.setCurrentText('4')
        except Exception as e:
            print("Error step P3:", e)
        qapp.processEvents()
        capture('case_proteus_03_profile_cutout.png')
        QtCore.QTimer.singleShot(900, step_p4)

    # Step P4: CNC Toolpaths on Proteus
    def step_p4():
        print("--> Case Proteus 4: CNC Toolpath Generation")
        try:
            fc.shell.exec_command('cncjob Sin1K_iso -z_cut -0.04 -z_move 2.0 -feedrate 150 -feedrate_z 60 -spindlespeed 12000 -pp grbl_11 -dia 0.25 -outname Sin1K_cnc')
            fc.shell.exec_command('plot_all')
            fc.on_zoom_fit()
            fc.collection.set_active('Sin1K_cnc')
            fc.ui.notebook.setCurrentWidget(fc.ui.properties_tab)
        except Exception as e:
            print("Error step P4:", e)
        qapp.processEvents()
        capture('case_proteus_04_cnc_toolpaths.png')
        QtCore.QTimer.singleShot(600, finish)

    def finish():
        print("All case study screenshots successfully generated!")
        qapp.quit()

    QtCore.QTimer.singleShot(1000, step_a1)
    qapp.exec()

if __name__ == '__main__':
    main()
