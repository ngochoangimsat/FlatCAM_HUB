"""Headless regression test for loading the supplied Proteus project."""

import sys
import time
from pathlib import Path

from PyQt6 import QtWidgets

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    sys.argv = ["FlatCAM.py", "--headless=1"]
    from defaults import FlatCAMDefaults
    FlatCAMDefaults.save_factory_defaults = staticmethod(lambda *_args, **_kwargs: None)
    from app_Main import App

    project = ROOT / "excams" / "proteus" / "SinWave_1KHz.FlatPrj"
    assert project.exists(), project

    qapp = QtWidgets.QApplication(sys.argv)
    QtWidgets.qApp = qapp
    app = App(qapp=qapp)
    app.f_handlers.open_project(filename=str(project), plot=True)

    deadline = time.time() + 8.0
    while time.time() < deadline:
        qapp.processEvents()
        time.sleep(0.05)

    objects = app.collection.get_list()
    assert len(objects) >= 3, f"Expected project objects, got {len(objects)}"
    kinds = {obj.kind for obj in objects}
    assert "gerber" in kinds, kinds
    assert "excellon" in kinds, kinds
    for obj in objects:
        if obj.kind in {"gerber", "excellon"}:
            bounds = obj.bounds()
            assert all(value is not None for value in bounds), (obj.kind, bounds)

    # Rebuild the NCC tool panel repeatedly.  This is the path used when the
    # user reopens the tool while a previous NCC job is still being processed.
    from appTools.ToolNCC import NonCopperClear
    ncc_tool = NonCopperClear(app)
    ncc_tool.build_ui()
    ncc_tool.build_ui()
    table = ncc_tool.ui.tools_table
    assert table.rowCount() == len(ncc_tool.ncc_tools)
    for row in range(table.rowCount()):
        assert table.item(row, 1) is not None, f"Missing NCC diameter cell at row {row}"
        assert table.item(row, 3) is not None, f"Missing NCC UID cell at row {row}"

    print("PROJECT_LOAD_PASS", len(objects), sorted(kinds))
    qapp.quit()


if __name__ == "__main__":
    main()
