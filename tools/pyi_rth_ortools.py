"""Make bundled OR-Tools DLLs discoverable before importing its extensions."""

import os
import sys

if sys.platform == 'win32' and getattr(sys, 'frozen', False):
    dll_dir = os.path.join(sys._MEIPASS, 'ortools', '.libs')
    if os.path.isdir(dll_dir):
        # Keep the handle alive for the lifetime of the frozen process.
        sys._flatcam_ortools_dll_directory = os.add_dll_directory(dll_dir)
