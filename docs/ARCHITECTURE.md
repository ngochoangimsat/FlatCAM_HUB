# Kiến trúc Hệ thống FlatCAM (Architecture Documentation)

Tài liệu này mô tả chi tiết kiến trúc tổng thể, mô hình hướng đối tượng, hệ thống phân luồng (threading), đường ống xử lý hình học (geometry pipeline), công cụ kết xuất đồ họa (rendering engine) và cơ chế tự động hóa trong FlatCAM.

---

## 1. Tổng quan hệ thống (High-Level Overview)

FlatCAM là một ứng dụng CAM 2D/2.5D chuyên dụng cho gia công mạch in (PCB Prototyping) trên máy phay CNC và máy khắc laser. Ứng dụng nhận đầu vào là các tệp thiết kế CAD/CAM tiêu chuẩn công nghiệp (Gerber RS-274X, Excellon Drill, DXF, SVG), chuyển đổi thành các biểu diễn hình học đa giác (Shapely geometries), thực hiện các phép toán bù dao, phay cách ly, dọn đồng, sau đó xuất ra G-Code điều khiển máy thông qua các bộ tiền xử lý (preprocessors).

```
+---------------------------------------------------------------------------------+
|                               Giao diện FlatCAM (PyQt6/PyQt5)                  |
|  - Cây đối tượng (Project Tab)        - Thuộc tính & Thiết lập (Selected Tab)   |
|  - Bảng điều khiển công cụ (Tool Tab) - Khung vẽ tương tác OpenGL (VisPy Canvas)|
+---------------------------------------------------------------------------------+
                                       |
                                       v
+---------------------------------------------------------------------------------+
|                            Bộ lõi Ứng dụng (app_Main.App)                       |
|  - Quản lý trạng thái dự án, tùy chọn mặc định (defaults.py)                     |
|  - Điều phối Worker Thread Stack (appWorker.py, appWorkerStack.py)              |
|  - Bộ thông dịch lệnh tự động hóa Tcl (tclCommands/)                            |
+---------------------------------------------------------------------------------+
     |                     |                      |                     |
     v                     v                      v                     v
+------------+     +---------------+     +---------------+     +------------------+
|  Parsers   |     |  CAM Objects  |     |   CAM Tools   |     |  Preprocessors   |
|  (DXF, SVG,|     |  (Gerber,     |     |  (Isolation,  |     |  (GRBL, Marlin,  |
|   Gerber,  | --> |   Excellon,   | --> |   Milling,    | --> |   Mach3, Roland, |
|  Excellon) |     |   Geometry)   |     |   Drilling)   |     |   LinuxCNC...)   |
+------------+     +---------------+     +---------------+     +------------------+
                           |                     |
                           +----------+----------+
                                      |
                                      v
                      +-------------------------------+
                      |   Lõi Hình học Shapely 2.0    |
                      | (Polygon, MultiPolygon, Paths)|
                      +-------------------------------+
```

---

## 2. Mô hình Đối tượng (Object Model & Hierarchy)

Trọng tâm dữ liệu của FlatCAM nằm trong `camlib.py` và gói `appObjects/`. Mọi đối tượng trên dự án đều kế thừa từ lớp cơ sở `FlatCAMObj`.

### Sơ đồ kế thừa:
```
                    FlatCAMObj (camlib.py)
                           ^
                           |
        +------------------+------------------+
        |                                     |
    Geometry                               Gerber
  (camlib.py)                            (camlib.py)
        ^                                     ^
        |                                     |
  GeometryObject                         GerberObject
(appObjects/FlatCAMGeometry.py)       (appObjects/FlatCAMGerber.py)

        +------------------+------------------+
        |                                     |
    Excellon                                CNCJob
  (camlib.py)                            (camlib.py)
        ^                                     ^
        |                                     |
  ExcellonObject                         CNCJobObject
(appObjects/FlatCAMExcellon.py)       (appObjects/FlatCAMCNCJob.py)
```

### Các lớp đối tượng chính:

1. **`FlatCAMObj`** (`camlib.py`):
   - Quản lý metadata, tùy chọn riêng (`self.options`), đơn vị đo (`'IN'` hoặc `'MM'`), trạng thái hiển thị (`self.visible`), hình chữ nhật bao quanh (`bounds`).
   - Cung cấp phương thức xuất DXF, SVG, sao lưu và khôi phục trạng thái đối tượng.
   - Quản lý liên kết tới ứng dụng chính (`self.app`) và widget giao diện người dùng tương ứng trong ngăn điều khiển bên trái.

2. **`GeometryObject`** (`appObjects/FlatCAMGeometry.py`):
   - Biểu diễn các đường chạy dao, đa giác cắt mạch hoặc biên dạng hình học tự do.
   - Hỗ trợ chế độ đơn công cụ (`self.solid_geometry`) hoặc đa công cụ (`self.multigeo = True`, dữ liệu lưu trong dictionary `self.tools`).
   - Hỗ trợ đường dẫn offset, phay rãnh, phay bỏ đồng vụn.

3. **`GerberObject`** (`appObjects/FlatCAMGerber.py`):
   - Biểu diễn các lớp mạch in (Top/Bottom Copper, SilkScreen, SolderMask).
   - Lưu trữ danh sách khẩu độ (Apertures `self.apertures`), hình học đặc (`self.solid_geometry`), hình học đường tâm (`self.follow_geometry`).
   - Cung cấp các thao tác chuyên sâu: cách ly mạch (`isolate`), bù trừ ăn mòn (`etch compensation`), kiểm tra quy tắc thiết kế (`rules check`).

4. **`ExcellonObject`** (`appObjects/FlatCAMExcellon.py`):
   - Biểu diễn dữ liệu lỗ khoan và rãnh phay (drills & slots).
   - Quản lý danh sách mũi khoan (`self.tools`), đường kính dao, tọa độ danh sách mũi khoan và rãnh phay.
   - Hỗ trợ tạo đường dẫn phay lỗ bằng dao nhỏ (`mill holes/drills`), phay rãnh (`mill slots`).

5. **`CNCJobObject`** (`appObjects/FlatCAMCNCJob.py`):
   - Đối tượng cuối cùng trước khi ghi mã điều khiển máy. Chứa các đường chạy dao (G0, G1, G2, G3), thông số bước tiến dao (feedrate, feedrate_z), tốc độ trục chính (spindle speed), độ sâu cắt (cutz, multidepth).
   - Xuất mã G-Code thông qua preprocessor đã chọn.

---

## 3. Lõi Phân tích định dạng tệp (CAD/CAM Parsers)

Tất cả các bộ phân tích định dạng đều nằm trong gói `appParsers/`:

| Module | Tệp nguồn | Chức năng |
|---|---|---|
| **Gerber Parser** | `ParseGerber.py` | Phân tích mã RS-274X, Aperture Definition (D-codes), Aperture Macros (AM), Polarity (LPD/LPC), cung tròn nội suy (G02/G03), vùng đặc (G36/G37). |
| **Excellon Parser** | `ParseExcellon.py` | Phân tích tệp khoan lỗ Excellon format 1 & 2, tự động dò định dạng số nguyên/số thập phân (decimal/zero-suppression), hỗ trợ drill và slot. |
| **DXF Parser** | `ParseDXF.py` | Sử dụng thư viện `ezdxf` để chuyển các thực thể LINE, ARC, CIRCLE, ELLIPSE, POLYLINE, LWPOLYLINE, SPLINE, SOLID, TRACE, INSERT (mảng khối) thành đối tượng Shapely. |
| **SVG Parser** | `ParseSVG.py` | Phân tích tệp SVG, hỗ trợ các đường dẫn phức hợp (Path - Bézier curves, Arcs), hình chữ nhật bo góc (`rect` với `rx`/`ry`), hình tròn, ellipse, đa giác, chuẩn hóa viewBox và chuyển đổi đơn vị. |
| **Font Parser** | `ParseFont.py` | Đọc font TrueType (`.ttf`) qua `freetype-py` và `fontTools`, chuyển hóa glyphs ký tự thành các đa giác Shapely để phay chữ trên PCB. |
| **GCode Parser** | `ParseGCode.py` | Đọc ngược mã G-Code CNC thành các hình học hiển thị và mô phỏng trên canvas. |

---

## 4. Công cụ hiển thị OpenGL (VisPy Rendering Engine)

FlatCAM sử dụng **VisPy** (`vispy.scene`), tận dụng OpenGL để hiển thị hàng trăm nghìn phần tử hình học với hiệu năng cao:

- **Khung vẽ chính (`PlotCanvas`)** nằm trong `appGUI/PlotCanvas.py`.
- **Hệ tọa độ & Camera**: Sử dụng `PanZoomCamera` 2D, cho phép xoay, phóng to/thu nhỏ bằng chuột, căn góc nhìn theo phím tắt (`1`, `2`, `3`, `Space`).
- **Phần tử đồ họa (Visuals)**:
  - `ShapeVisual` / `MarkersVisual`: Dùng để vẽ các lỗ khoan, pad hàn dạng điểm hoặc vòng tròn.
  - `PathVisual` / `LineVisual`: Dùng để vẽ đường viền hình học, đường chạy dao G0/G1.
  - `PolygonVisual`: Hiển thị các vùng phủ đồng hoặc lát cắt phay.
- **Lớp lưới (Grid)**: Lưới tọa độ tương tác dạng chấm hoặc đường thẳng với bước lưới linh hoạt (Snap to Grid).

---

## 5. Cơ chế Xử lý Đa luồng (Worker & Concurrency Model)

Để đảm bảo giao diện đồ họa không bị treo đơ (not responding) khi tính toán các phép toán hình học nặng (như tính offset hàng vạn đa giác qua Shapely):

1. **`appWorker.Worker` (`appWorker.py`)**:
   - Một `QRunnable` chạy trên luồng nền của `QThreadPool`.
   - Nhận hàm thực thi (`task`), danh sách tham số (`args`, `kwargs`), và các tín hiệu gọi lại: `worker_task`, `worker_finished`, `worker_failed`.

2. **`appWorkerStack` (`appWorkerStack.py`)**:
   - Quản lý hàng đợi các tác vụ nền, hiển thị trạng thái thanh tiến trình (progress bar) và thông báo trên Status Bar.
   - Hỗ trợ cơ chế hủy tác vụ lịch sự (`abort_flag`).

3. **`appPool` (`appPool.py`)**:
   - Quản lý Thread Pool tối đa dựa trên số lõi CPU (`QThreadPool.globalInstance().maxThreadCount()`).

---

## 6. Động cơ Tự động hóa qua Tcl (Tcl Scripting Engine)

FlatCAM tích hợp bộ thông dịch ngôn ngữ Tcl đầy đủ:
- Lớp cơ sở `TclCommand` (`tclCommands/TclCommand.py`) cho phép đăng ký lệnh mới tự động bằng cách đặt tên file theo mẫu `TclCommand<Name>.py`.
- Hỗ trợ chế độ dòng lệnh hoàn toàn (Headless / CLI) không cần bật giao diện GUI, thích hợp chạy trong kịch bản CI/CD hoặc dây chuyền sản xuất tự động.
- Cho phép người dùng chạy file script `.tcl` hoặc gõ lệnh trực tiếp trong ô lệnh "Shell" ở chân màn hình.

---

## 7. Bộ tiền xử lý G-Code (Preprocessors)

Hệ thống preprocessors nằm trong thư mục `preprocessors/`:
- Chuyển đổi dữ liệu chạy dao trừu tượng của `CNCJobObject` thành các câu lệnh G-Code phù hợp với firmware điều khiển máy cụ thể.
- Hỗ trợ cấu hình:
  - Khởi tạo trục (Spindle ON/OFF, Laser ON/OFF, M3, M4, M5).
  - Tọa độ thay dao tự động / bán tự động (`M6`, `Toolchange_Manual`, `Toolchange_Probe_MACH3`).
  - Định dạng số chữ số thập phân của tọa độ $X, Y, Z, F, S$.
  - Lệnh phay ren, phay nhiều tầng (`multidepth`), hạ dao nhanh (`fast plunge`).

---

## 8. Hệ thống Bản địa hóa (Internationalization & Localization)

FlatCAM sử dụng chuẩn **GNU gettext**:
- `appTranslation.py` phụ trách khởi tạo môi trường ngôn ngữ và nạp catalog `.mo`.
- Cấu trúc thư mục: `locale/<mã_ngôn_ngữ>/LC_MESSAGES/strings.po` và `strings.mo`.
- Toàn bộ giao diện được bao bọc bởi hàm `_("...")`.
- Tùy chọn ngôn ngữ được lưu trong cấu hình mặc định và tự động áp dụng khi khởi động ứng dụng.
