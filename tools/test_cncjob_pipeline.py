"""Headless regression test for the CNCJob creation and plotting pipeline."""

import sys
import time
from pathlib import Path

from PyQt6 import QtWidgets
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    sys.argv = ["FlatCAM.py", "--headless=1"]
    # Keep the regression test from modifying the user's AppData defaults.
    from defaults import FlatCAMDefaults
    FlatCAMDefaults.save_factory_defaults = staticmethod(lambda *_args, **_kwargs: None)
    from app_Main import App

    qapp = QtWidgets.QApplication(sys.argv)
    QtWidgets.qApp = qapp
    app = App(qapp=qapp)

    def initialize(job, _app):
        job.toolchange_xy_type = "geometry"
        job.gcode = (
            "G21\nG90\nG0 Z1\nG0 X0 Y0\n"
            "G1 Z-0.1\nG1 X10 Y0 F100\nG0 Z1\n"
        )
        job.source_file = job.gcode
        parsed = job.gcode_parse()
        assert parsed, "G-code parser returned no paths"
        assert any(item["kind"][0] == "C" for item in parsed), "No cutting path parsed"
        job.options["tooldia"] = 0.2

    app.app_obj.new_object("cncjob", "TEST_CNCJOB", initialize, plot=True)

    deadline = time.time() + 3.0
    while time.time() < deadline:
        qapp.processEvents()
        time.sleep(0.05)

    job = app.collection.get_by_name("TEST_CNCJOB")
    assert job is not None, "CNCJob was not appended to the collection"
    assert job.gcode_parsed, "CNCJob has no parsed G-code"
    shapes_count = len(getattr(job.shapes, '_shapes', getattr(job.shapes, '_indexes', [])))
    assert shapes_count > 0, "CNCJob plot created no canvas shapes"

    print("CNCJOB_PIPELINE_PASS", len(job.gcode_parsed), shapes_count)

    qapp.quit()


if __name__ == "__main__":
    main()
