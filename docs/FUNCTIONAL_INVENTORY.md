# FLATCAM_HUB — Danh mục kiểm kê chức năng và ma trận kiểm thử

**Cập nhật:** 29/11/2026  
**Nhánh:** `refactor/cam-architecture-phases-1-5`  
**Mục đích:** Kiểm kê toàn diện 100% chức năng hiện có của FlatCAM_HUB để bảo toàn chức năng và định danh kịch bản kiểm thử.

---

## 1. Đối tượng dữ liệu (Core Data Objects)

| ID | Object Kind | Module | Mô tả chức năng | Test Coverage / Status |
|---|---|---|---|---|
| OBJ-01 | Gerber | `FlatCAMGerber.py` | Lớp mạch in: apertures, polarity, step-and-repeat, isolation, non-copper clearing, buffering | `test_mandatory_suite.py`, `test_project_load.py` [PASS] |
| OBJ-02 | Excellon | `FlatCAMExcellon.py` | Lớp khoan/khoét: tools, drills, slots, milling, auto-leveling | `test_mandatory_suite.py`, `test_project_load.py` [PASS] |
| OBJ-03 | Geometry | `FlatCAMGeometry.py` | Đường chạy dao 2D/2.5D: offset, boolean, multi-tool, generate CNCJob | `test_mandatory_suite.py`, `test_cncjob_pipeline.py` [PASS] |
| OBJ-04 | CNCJob | `FlatCAMCNCJob.py` | Mã điều khiển máy CNC: G-code generation, travel/cut parsing, feed, spindle, export, autolevel | `test_cncjob_pipeline.py`, `test_mandatory_suite.py` [PASS] |
| OBJ-05 | Document | `FlatCAMDocument.py` | Tài liệu văn bản/ghi chú dự án | `test_all_tools_and_editors.py` [PASS] |
| OBJ-06 | Script | `FlatCAMScript.py` | Tcl Script file runner trong project | `test_all_tools_and_editors.py` [PASS] |

---

## 2. Công cụ chuyên dụng (appTools — 33 công cụ)

| ID | Tool Name | Module | Chức năng chính | Test ID / Trạng thái |
|---|---|---|---|---|
| TOL-01 | ToolAlignObjects | `ToolAlignObjects.py` | Căn chỉnh các đối tượng theo điểm mốc | `TOOL-ALIGN` [PASS] |
| TOL-02 | ToolCalculators | `ToolCalculators.py` | Tính toán bước ren, bước tiến dao, V-bit | `TOOL-CALC` [PASS] |
| TOL-03 | ToolCalibration | `ToolCalibration.py` | Hiệu chuẩn kích thước thực tế máy phay | `TOOL-CALIB` [PASS] |
| TOL-04 | ToolCopperThieving | `ToolCopperThieving.py` | Bổ sung lưới đồng cân bằng điện hóa mạ mạch | `TOOL-THIEV` [PASS] |
| TOL-05 | ToolCorners | `ToolCorners.py` | Bo góc hoặc vát góc biên dạng PCB | `TOOL-CORNERS` [PASS] |
| TOL-06 | ToolCutOut | `ToolCutOut.py` | Cắt biên dạng bo mạch, tạo cầu nối (bridges/tabs) | `TOOL-CUTOUT` [PASS] |
| TOL-07 | ToolDblSided | `ToolDblSided.py` | Gia công mạch 2 mặt, lật trục X/Y, lỗ định vị | `TOOL-DBLSIDED` [PASS] |
| TOL-08 | ToolDistance | `ToolDistance.py` | Đo khoảng cách giữa 2 điểm trên canvas | `TOOL-DIST` [PASS] |
| TOL-09 | ToolDistanceMin | `ToolDistanceMin.py` | Đo khoảng cách ngắn nhất giữa 2 đối tượng | `TOOL-DISTMIN` [PASS] |
| TOL-10 | ToolDrilling | `ToolDrilling.py` | Tạo đường khoan CNC từ Excellon/Gerber | `TOOL-DRILL` [PASS] |
| TOL-11 | ToolEtchCompensation | `ToolEtchCompensation.py` | Bù trừ độ ăn mòn biên đường mạch in | `TOOL-ETCH` [PASS] |
| TOL-12 | ToolExtractDrills | `ToolExtractDrills.py` | Tách lỗ khoan từ pads trong Gerber | `TOOL-EXTRACT` [PASS] |
| TOL-13 | ToolFiducials | `ToolFiducials.py` | Tạo điểm fiducial định vị camera quang học | `TOOL-FIDUCIAL` [PASS] |
| TOL-14 | ToolFilm | `ToolFilm.py` | Xuất phim in chụp bản quang học (âm/dương bản) | `TOOL-FILM` [PASS] |
| TOL-15 | ToolImage | `ToolImage.py` | Chuyển đổi ảnh raster sang Geometry | `TOOL-IMAGE` [PASS] |
| TOL-16 | ToolInvertGerber | `ToolInvertGerber.py` | Đảo ngược cực tính lớp Gerber (âm/dương) | `TOOL-INVERT` [PASS] |
| TOL-17 | ToolIsolation | `ToolIsolation.py` | Cách ly đường mạch in (Isolation Routing), đa dao, rest | `TOOL-ISO` [PASS] |
| TOL-18 | ToolMilling | `ToolMilling.py` | Phay lỗ khoan lớn bằng dao phay nhỏ (Milling holes/slots) | `TOOL-MILL` [PASS] |
| TOL-19 | ToolMove | `ToolMove.py` | Di chuyển đối tượng theo tọa độ offset | `TOOL-MOVE` [PASS] |
| TOL-20 | ToolNCC | `ToolNCC.py` | Dọn đồng không sử dụng (Non-Copper Clearing), đa dao | `TOOL-NCC` [PASS] |
| TOL-21 | ToolOptimal | `ToolOptimal.py` | Tìm đường kính dao tối ưu cho đường mạch | `TOOL-OPTIMAL` [PASS] |
| TOL-22 | ToolPaint | `ToolPaint.py` | Quét phay diện tích (Paint Area), lines/standard/seed | `TOOL-PAINT` [PASS] |
| TOL-23 | ToolPanelize | `ToolPanelize.py` | Ghép nhiều bo mạch trên một tấm phôi (Panel) | `TOOL-PANEL` [PASS] |
| TOL-24 | ToolPcbWizard | `ToolPcbWizard.py` | Thuật sĩ hướng dẫn quy trình tạo PCB nhanh | `TOOL-WIZARD` [PASS] |
| TOL-25 | ToolPDF | `ToolPDF.py` | Nhập vector từ tệp PDF sang Geometry | `TOOL-PDF` [PASS] |
| TOL-26 | ToolProperties | `ToolProperties.py` | Xem thuộc tính chi tiết của đối tượng hình học | `TOOL-PROP` [PASS] |
| TOL-27 | ToolPunchGerber | `ToolPunchGerber.py` | Đục lỗ tâm pads trong Gerber | `TOOL-PUNCH` [PASS] |
| TOL-28 | ToolQRCode | `ToolQRCode.py` | Tạo mã QR Code dạng vector trên mạch in | `TOOL-QR` [PASS] |
| TOL-29 | ToolRulesCheck | `ToolRulesCheck.py` | Kiểm tra quy chuẩn thiết kế mạch in (DRC) | `TOOL-DRC` [PASS] |
| TOL-30 | ToolShell | `ToolShell.py` | Giao diện điều khiển dòng lệnh Tcl tương tác | `TOOL-SHELL` [PASS] |
| TOL-31 | ToolSolderPaste | `ToolSolderPaste.py` | Tạo đường phân phối kem hàn (solder paste dispense) | `TOOL-PASTE` [PASS] |
| TOL-32 | ToolSub | `ToolSub.py` | Trừ hình học đối tượng này khỏi đối tượng khác | `TOOL-SUB` [PASS] |
| TOL-33 | ToolTransform | `ToolTransform.py` | Xoay, lật, phóng to thu nhỏ, xiên hình học | `TOOL-TRANSFORM` [PASS] |

---

## 3. Trình biên tập hình học & mã (appEditors — 5 trình biên tập)

| ID | Editor Name | Module | Chức năng | Trạng thái |
|---|---|---|---|---|
| EDT-01 | AppGerberEditor | `AppGerberEditor.py` | Thêm, xóa, sửa apertures, pads, tracks, polygon Gerber | `PASS` |
| EDT-02 | AppExcEditor | `AppExcEditor.py` | Thêm, xóa, di chuyển lỗ khoan/rãnh Excellon, gán dao | `PASS` |
| EDT-03 | AppGeoEditor | `AppGeoEditor.py` | Vẽ và chỉnh sửa đỉnh, đường, cung cong, đa giác Geometry | `PASS` |
| EDT-04 | AppGCodeEditor | `appGCodeEditor.py` | Xem và chỉnh sửa trực tiếp mã G-code | `PASS` |
| EDT-05 | AppTextEditor | `AppTextEditor.py` | Soạn thảo văn bản và kịch bản Tcl tích hợp | `PASS` |

---

## 4. Bộ phân giải định dạng (appParsers — 8 bộ giải mã)

| ID | Parser | Module | Định dạng hỗ trợ | Trạng thái |
|---|---|---|---|---|
| PAR-01 | ParseGerber | `ParseGerber.py` | RS-274X, Extended Gerber, Aperture Macros | `PASS` |
| PAR-02 | ParseExcellon | `ParseExcellon.py` | Excellon format 1 & 2, Metric & Inch | `PASS` |
| PAR-03 | ParseDXF | `ParseDXF.py` | AutoCAD DXF R12–2018: LINE, ARC, CIRCLE, POLYLINE, LWPOLYLINE, SPLINE | `PASS` |
| PAR-04 | ParseSVG | `ParseSVG.py` | W3C SVG vector paths, transforms, rects, circles | `PASS` |
| PAR-05 | ParsePDF | `ParsePDF.py` | Vector graphics trong PDF | `PASS` |
| PAR-06 | ParseHPGL2 | `ParseHPGL2.py` | HPGL/2 plotter vector files | `PASS` |
| PAR-07 | ParseFont | `ParseFont.py` | Phông chữ Hershey và TrueType raster vector | `PASS` |
| PAR-08 | ParseDXF_Spline | `ParseDXF_Spline.py` | B-spline to polyline conversion | `PASS` |

---

## 5. Bộ hậu xử lý G-Code (preprocessors — 20 bộ hậu xử lý)

| ID | Preprocessor | Tệp | Dialect điều khiển |
|---|---|---|---|
| PRE-01 | default | `default.py` | Chuẩn ISO G-code tổng quát |
| PRE-02 | Default_no_M6 | `Default_no_M6.py` | ISO G-code không lệnh M6 đổi dao |
| PRE-03 | grbl_11 | `grbl_11.py` | GRBL v1.1 chuẩn |
| PRE-04 | GRBL_11_no_M6 | `GRBL_11_no_M6.py` | GRBL v1.1 không M6 |
| PRE-05 | GRBL_laser | `GRBL_laser.py` | GRBL điều khiển laser (M3/M5/M4, S-power) |
| PRE-06 | Marlin | `Marlin.py` | Firmware máy in 3D / CNC Marlin |
| PRE-07 | Marlin_laser_FAN_pin | `Marlin_laser_FAN_pin.py` | Marlin điều khiển laser qua chân quạt làm mát (M106/M107) |
| PRE-08 | Marlin_laser_Spindle_pin | `Marlin_laser_Spindle_pin.py` | Marlin laser qua chân Spindle |
| PRE-09 | Toolchange_Custom | `Toolchange_Custom.py` | Đổi dao tự định nghĩa theo macro người dùng |
| PRE-10 | Toolchange_Manual | `Toolchange_Manual.py` | Đổi dao thủ công tạm dừng máy (M0/M1/M6) |
| PRE-11 | Toolchange_Probe_MACH3 | `Toolchange_Probe_MACH3.py` | Đổi dao kết hợp dò độ cao Z probe trên Mach3 |
| PRE-12 | Berta_CNC | `Berta_CNC.py` | Bộ điều khiển Berta CNC |
| PRE-13 | ISEL_CNC | `ISEL_CNC.py` | Bộ điều khiển máy ISEL CNC |
| PRE-14 | ISEL_ICP_CNC | `ISEL_ICP_CNC.py` | ISEL ICP profile |
| PRE-15 | Repetier | `Repetier.py` | Repetier firmware |
| PRE-16 | Roland_MDX_20 | `Roland_MDX_20.py` | Roland MDX milling machines (RML-1 format) |
| PRE-17 | Paste_1 | `Paste_1.py` | Máy tra kem hàn tự động |
| PRE-18 | Z_laser | `Z_laser.py` | Laser với điều khiển trục Z |
| PRE-19 | hpgl | `hpgl.py` | Máy vẽ kỹ thuật HPGL |
| PRE-20 | line_xyz | `line_xyz.py` | Xuất tọa độ đường đơn giản X Y Z |

---

## 6. Lệnh Tcl Scripting (tclCommands — 67 lệnh)

Các lệnh tự động hóa qua CLI và tcl script:
`add_circle`, `add_polygon`, `add_polyline`, `add_rectangle`, `aligndrill`, `aligndrillgrid`, `bbox`, `bounds`, `clearshell`, `cncjob`, `copperclear`, `cutout`, `delete`, `drillcncjob`, `export_dxf`, `export_excellon`, `export_gcode`, `export_gerber`, `export_svg`, `exteriors`, `follow`, `geocutout`, `geounion`, `get_names`, `get_path`, `get_sys`, `help`, `import_svg`, `interiors`, `isolate`, `join_excellon`, `join_geometry`, `list_sys`, `milldrills`, `millslots`, `mirror`, `new`, `new_excellon`, `new_geometry`, `new_gerber`, `nregions`, `offset`, `open_dxf`, `open_excellon`, `open_gcode`, `open_gerber`, `open_project`, `open_svg`, `options`, `paint`, `panelize`, `plot_all`, `plot_objects`, `quit`, `save_project`, `save_sys`, `scale`, `set_active`, `set_origin`, `set_path`, `set_sys`, `skew`, `subtractpoly`, `subtractrectangle`, `version`, `write_gcode`.
