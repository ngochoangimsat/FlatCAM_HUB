import os
import sys
import time
import json
import platform
import numpy as np
import ctypes
from ctypes import wintypes

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from PyQt6 import QtWidgets, QtCore, QtGui
import qt6_compat

class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ('cb', wintypes.DWORD),
        ('PageFaultCount', wintypes.DWORD),
        ('PeakWorkingSetSize', ctypes.c_size_t),
        ('WorkingSetSize', ctypes.c_size_t),
        ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
        ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
        ('PagefileUsage', ctypes.c_size_t),
        ('PeakPagefileUsage', ctypes.c_size_t),
    ]

def get_process_memory_mb():
    try:
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            return counters.WorkingSetSize / (1024.0 * 1024.0)
    except Exception:
        pass
    return 0.0

def run_benchmark():
    out_name = "verified_performance.json"
    clean_argv = [sys.argv[0]]
    skip = False
    for i in range(1, len(sys.argv)):
        if skip:
            skip = False
            continue
        if sys.argv[i] == '--out' and i + 1 < len(sys.argv):
            out_name = sys.argv[i + 1]
            skip = True
        else:
            clean_argv.append(sys.argv[i])
    sys.argv = clean_argv

    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(['FlatCAM', '--headless=1'])
    QtWidgets.qApp = app
    QtCore.qApp = app

    from app_Main import App

    print("=" * 65)
    print("FLATCAM_HUB BENCHMARK: CANVAS, PROJECT & CAM PERFORMANCE")
    print("=" * 65)

    env_info = {
        "platform": platform.platform(),
        "processor": platform.processor(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "qt_version": QtCore.qVersion(),
        "pid": os.getpid(),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    print(f"Platform: {env_info['platform']}")
    print(f"Python: {env_info['python_version']} | Qt: {env_info['qt_version']}")

    fc = App(qapp=app)
    canvas = fc.plotcanvas

    def process_gui(duration=0.1):
        deadline = time.time() + duration
        while time.time() < deadline:
            app.processEvents(QtCore.QEventLoop.ProcessEventsFlag.AllEvents, 50)
            time.sleep(0.01)

    process_gui(0.5)
    init_mem = get_process_memory_mb()
    print(f"Initial Memory RSS: {init_mem:.2f} MB")

    results = {
        "environment": env_info,
        "initial_memory_mb": init_mem,
        "projects": {},
        "summary": {}
    }

    test_projects = [
        ("SinWave_1KHz", os.path.join(BASE_DIR, "excams", "proteus", "SinWave_1KHz.FlatPrj")),
        ("VoltageRegulator", os.path.join(BASE_DIR, "excams", "altium", "VoltageRegulator.FlatPrj"))
    ]

    for prj_name, prj_path in test_projects:
        if not os.path.isfile(prj_path):
            print(f"Skipping {prj_name}: file not found at {prj_path}")
            continue

        print(f"\n--- Benchmarking Project: {prj_name} ---")
        t0 = time.perf_counter()
        fc.f_handlers.open_project(prj_path)

        # Wait for all objects to finish asynchronous plotting
        deadline = time.time() + 15.0
        while time.time() < deadline and getattr(fc, '_project_loading', False):
            process_gui(0.05)
        load_time = time.perf_counter() - t0

        obj_count = len(fc.collection.get_list())
        mem_after_load = get_process_memory_mb()
        print(f"  Load Time: {load_time:.3f} s ({obj_count} objects, Memory: {mem_after_load:.2f} MB)")

        # 1. Pan Benchmark: 100 pan steps
        print("  Running Pan Benchmark (100 steps)...")
        pan_frame_times = []
        center_x, center_y = 50.0, 50.0
        step_delta = 0.5

        for i in range(100):
            pt0 = time.perf_counter_ns()
            new_x = center_x + np.sin(i * 0.1) * 20.0
            new_y = center_y + np.cos(i * 0.1) * 20.0
            # Invoke canvas pan/translate
            if hasattr(canvas, 'pan'):
                canvas.pan(new_x, new_y)
            elif hasattr(canvas, 'translate_coords'):
                canvas.translate_coords((new_x, new_y))
            # Trigger immediate paint/blit update
            if hasattr(canvas, 'canvas') and hasattr(canvas.canvas, 'draw_idle'):
                canvas.canvas.draw_idle()
            app.processEvents(QtCore.QEventLoop.ProcessEventsFlag.AllEvents, 20)
            pt1 = time.perf_counter_ns()
            pan_frame_times.append((pt1 - pt0) / 1e6)  # ms

        pan_median = float(np.median(pan_frame_times))
        pan_p95 = float(np.percentile(pan_frame_times, 95))
        pan_p99 = float(np.percentile(pan_frame_times, 99))
        pan_max = float(np.max(pan_frame_times))
        pan_fps = 1000.0 / pan_median if pan_median > 0 else 0.0

        print(f"  Pan Frame Times: median={pan_median:.2f}ms, p95={pan_p95:.2f}ms, p99={pan_p99:.2f}ms, max={pan_max:.2f}ms (~{pan_fps:.1f} FPS)")

        # 2. Zoom Benchmark: 50 zoom steps
        print("  Running Zoom Benchmark (50 steps)...")
        zoom_frame_times = []
        for i in range(50):
            zt0 = time.perf_counter_ns()
            scale_factor = 1.05 if i < 25 else 0.95
            if hasattr(canvas, 'zoom'):
                canvas.zoom(scale_factor, center=(50, 50))
            if hasattr(canvas, 'canvas') and hasattr(canvas.canvas, 'draw_idle'):
                canvas.canvas.draw_idle()
            app.processEvents(QtCore.QEventLoop.ProcessEventsFlag.AllEvents, 20)
            zt1 = time.perf_counter_ns()
            zoom_frame_times.append((zt1 - zt0) / 1e6)

        zoom_median = float(np.median(zoom_frame_times))
        zoom_p95 = float(np.percentile(zoom_frame_times, 95))
        zoom_p99 = float(np.percentile(zoom_frame_times, 99))
        zoom_max = float(np.max(zoom_frame_times))
        zoom_fps = 1000.0 / zoom_median if zoom_median > 0 else 0.0

        print(f"  Zoom Frame Times: median={zoom_median:.2f}ms, p95={zoom_p95:.2f}ms, p99={zoom_p99:.2f}ms, max={zoom_max:.2f}ms (~{zoom_fps:.1f} FPS)")

        # 3. CAM Isolation Benchmark
        cam_iso_time = None
        grb_obj = None
        for obj in fc.collection.get_list():
            if obj.kind == 'gerber' and ('copper' in obj.options['name'].lower() or 'bottom' in obj.options['name'].lower() or 'gtl' in obj.options['name'].lower()):
                grb_obj = obj
                break
        if grb_obj is None:
            for obj in fc.collection.get_list():
                if obj.kind == 'gerber':
                    grb_obj = obj
                    break

        if grb_obj is not None:
            print(f"  Running CAM Isolation on: {grb_obj.options['name']}...")
            ct0 = time.perf_counter()
            iso_res = grb_obj.isolate(dia=0.254, passes=1, overlap=0.1, combine=True)
            cam_iso_time = time.perf_counter() - ct0
            print(f"  Isolation Computation Time: {cam_iso_time:.3f} s")

        mem_end = get_process_memory_mb()
        print(f"  Memory after tests: {mem_end:.2f} MB (Delta: +{mem_end - init_mem:.2f} MB)")

        results["projects"][prj_name] = {
            "objects_count": obj_count,
            "load_time_seconds": round(load_time, 4),
            "pan": {
                "median_ms": round(pan_median, 3),
                "p95_ms": round(pan_p95, 3),
                "p99_ms": round(pan_p99, 3),
                "max_ms": round(pan_max, 3),
                "fps": round(pan_fps, 1)
            },
            "zoom": {
                "median_ms": round(zoom_median, 3),
                "p95_ms": round(zoom_p95, 3),
                "p99_ms": round(zoom_p99, 3),
                "max_ms": round(zoom_max, 3),
                "fps": round(zoom_fps, 1)
            },
            "cam_isolation_seconds": round(cam_iso_time, 4) if cam_iso_time else None,
            "memory_mb": round(mem_end, 2)
        }

    # Save results to benchmarks/verified_performance.json (or specified by --out)
    out_dir = os.path.join(BASE_DIR, "benchmarks")
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, out_name)
    with open(out_file, "w", encoding="utf-8") as fp:
        json.dump(results, fp, indent=2)

    print(f"\n[OK] Benchmark results successfully saved to: {out_file}")
    return results

if __name__ == '__main__':
    run_benchmark()
