# FlatCAM — 2D/2.5D Computer-Aided PCB Manufacturing

<p align="center">
  <img src="docs/img/case_proteus_04_cnc_toolpaths.png" alt="FlatCAM CNC Toolpaths and Workspace" width="850">
</p>

<p align="center">
  <a href="https://github.com/ngochoangimsat/FlatCAM_HUB/releases"><img src="https://img.shields.io/badge/Release-8.995-brightgreen.svg" alt="Release"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.8%20|%203.9%20|%203.10%20|%203.11%20|%203.12-blue.svg" alt="Python Version"></a>
  <a href="https://riverbankcomputing.com/software/pyqt/"><img src="https://img.shields.io/badge/GUI-PyQt6%20|%20PyQt5-orange.svg" alt="PyQt Version"></a>
  <a href="https://shapely.readthedocs.io/"><img src="https://img.shields.io/badge/Geometry-Shapely%202.x-yellowgreen.svg" alt="Shapely 2.x"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT"></a>
  <a href="docs/USER_MANUAL.md"><img src="https://img.shields.io/badge/Manual-S%C3%A1ch%20H%C6%B0%E1%BB%9Bng%20D%E1%BA%ABn%20(F2)-blueviolet.svg" alt="User Manual"></a>
</p>

---

## 📌 Giới thiệu / Overview

- **Phát triển / Source code** — [FlatCAM_HUB](https://github.com/ngochoangimsat/FlatCAM_HUB)
- **Tải về / Releases** — [Các bản phát hành](https://github.com/ngochoangimsat/FlatCAM_HUB/releases)
- **Trình theo dõi vấn đề / Issues** — [Báo lỗi và đề xuất](https://github.com/ngochoangimsat/FlatCAM_HUB/issues)

**FlatCAM** is an advanced open-source Computer-Aided Manufacturing (CAM) application specialized in Printed Circuit Board (PCB) prototyping and micro-machining on CNC milling machines.

FlatCAM bridges the gap between your Electronic Design Automation (EDA) software (**Altium Designer**, **KiCad**, **Proteus ARES**, **Eagle CAD**, **EasyEDA**) and physical CNC routers. It takes industrial CAD/CAM files—Gerber RS-274X, Excellon Drill, DXF, SVG, and HPGL—and generates highly optimized, collision-free G-Code ready for production.

This updated edition (**v8.995**) features full support for modern **PyQt6**, high-performance **Shapely 2.0+** computational geometry engine, modern High-DPI screen scaling, rigorous bug fixes in DXF/SVG parsers, an integrated in-app **User Manual (F2)**, and a completely audited **Vietnamese localization** using standardized PCB manufacturing terminology.

> ### 🇻🇳 Thông tin nhánh phát triển Tiếng Việt & Hiện đại hóa (Từ năm 2026)
> - **Lập trình viên, người phiên dịch, nâng cấp & bảo trì**: **Đào Ngọc Hoàng**
> - **Nick name**: `ngochoangimsat`
> - **Email**: [ngochoangimsat@gmail.com](mailto:ngochoangimsat@gmail.com)
> - **Nhiệm vụ trọng tâm**: Chuyển đổi mã nguồn sang nền tảng PyQt6, tương thích công cụ hình học Shapely 2.x, vá lỗi các bộ phân tích CAD/CAM (DXF/SVG), biên tập bộ tài liệu kỹ thuật & sách hướng dẫn sử dụng tiếng Việt kèm hình ảnh minh họa chi tiết, chuẩn hóa thuật ngữ chuyên ngành PCB/CNC và tích hợp trực tiếp cẩm nang tra cứu vào phần mềm.

---

## 📑 Mục lục / Table of Contents

- [Tính năng nổi bật / Key Features](#-t%C3%ADnh-n%C4%83ng-n%E1%BB%95i-b%E1%BA%ADt--key-features)
- [Quy trình gia công / End-to-End Workflow](#-quy-tr%C3%ACnh-gia-c%C3%B4ng--end-to-end-workflow)
- [Yêu cầu hệ thống / System Requirements](#-y%C3%AAu-c%E1%BA%A7u-h%E1%BB%87-th%E1%BB%91ng--system-requirements)
- [Cài đặt & Khởi chạy / Installation & Quickstart](#-c%C3%A0i-%C4%91%E1%BA%B7t--kh%E1%BB%9Fi-ch%E1%BA%A1y--installation--quickstart)
  - [Khởi chạy nhanh trên Windows (One-Click)](#kh%E1%BB%9Fi-ch%E1%BA%A1y-nhanh-tr%C3%AAn-windows-one-click)
  - [Cài đặt thủ công bằng Python Virtualenv](#c%C3%A0i-%C4%91%E1%BA%B7t-th%E1%BB%A7-c%C3%B4ng-b%E1%BA%B1ng-python-virtualenv)
  - [Chế độ tự động hóa không giao diện (Headless CLI)](#ch%E1%BB%83-%C4%91%E1%BB%99-t%E1%BB%B1-%C4%91%E1%BB%99ng-h%C3%B3a-kh%C3%B4ng-giao-di%E1%BB%87n-headless-cli)
- [Tài liệu kỹ thuật / Documentation Suite](#-t%C3%A0i-li%E1%BB%87u-k%E1%BB%B9-thu%E1%BA%ADt--documentation-suite)
- [Bộ tiền xử lý CNC / Supported CNC Preprocessors](#-b%E1%BB%99-ti%E1%BB%81n-x%E1%BB%AD-l%C3%BD-cnc--supported-cnc-preprocessors)
- [Điểm mới trong bản phát hành 8.995 / What's New in 8.995](#-%C4%91i%E1%BB%83m-m%E1%BB%9Bi-trong-b%E1%BA%A3n-ph%C3%A1t-h%C3%A0nh-8995--whats-new-in-8995)
- [Kiểm thử & Đảm bảo chất lượng / Testing & QA](#-ki%E1%BB%83m-th%E1%BB%AD--%C4%91%E1%BA%A3m-b%E1%BA%A3o-ch%E1%BA%A5t-l%C6%B0%E1%BB%A3ng--testing--qa)
- [Tác giả & Giấy phép / Authors & License](#-t%C3%A1c-gi%E1%BA%A3--gi%E1%BA%A5y-ph%C3%A9p--authors--license)

---

## ⚡ Tính năng nổi bật / Key Features

<p align="center">
  <img src="docs/img/case_altium_03_cncjob.png" alt="Altium Case Study Isolation and CNC Toolpaths" width="850">
</p>

### 1. Phay cách ly đường mạch PCB (Isolation Routing)
- **Đa pass linh hoạt**: Phay cách ly 1 pass hoặc nhiều pass mở rộng rãnh cách ly với độ đè mí (overlap) tùy chỉnh.
- **Tối ưu hóa đường dao**: Tự động tính toán đường chạy dao tối thiểu, tránh nhấc dao không cần thiết, hỗ trợ phay thuận (Climb) và phay nghịch (Conventional).
- **Hỗ trợ đầu dao đa dạng**: Dao chữ V (V-tip 10°–90°), dao phay ngón siêu mịn (micro-endmill), dao khắc cầu (ballnose).

### 2. Khoan lỗ & Phay rãnh Excellon (Drilling & Slot Milling)
- **Phân nhóm mũi khoan tự động**: Tự động gộp các lỗ khoan cùng đường kính thành các nhóm dao riêng biệt.
- **Khoan nhấp nhả (Peck Drilling)**: Hỗ trợ chia độ sâu khoan nhiều lớp tránh kẹt phoi và gãy mũi khoan nhỏ (< 0.8 mm).
- **Phay rãnh xuyên (Slot Milling)**: Phay rãnh oval, rãnh giắc cắm linh kiện cơ khí chuẩn xác.

### 3. Cắt biên mạch có chốt giữ (Board Cutout with Holding Tabs)
- **Cắt theo biên dạng bất kỳ**: Tự động nhận diện đường viền bo mạch hình chữ nhật hoặc đa giác tự do.
- **Chốt giữ chống văng bo (Bridge / Mouse Bites)**: Tự động chừa lại các mấu nối tạm thời (holding tabs) 2 hoặc 4 góc có thể bẻ rời sau khi gia công xong, giữ an toàn tuyệt đối cho bàn máy CNC.

### 4. Cân chỉnh gia công mạch in 2 mặt (Double-Sided PCB Alignment)
- **Công cụ đối xứng X/Y**: Lật ngược mặt dưới (Bottom Layer) theo tọa độ gương chính xác từng micromet.
- **Tạo lỗ chốt định vị (Alignment Pins)**: Tự động tạo mã khoan lỗ chốt định vị trên tấm lót (spoilboard) giúp định vị phôi mạch hai mặt trùng khớp 100%.

### 5. Phay bạt đồng thừa (Non-Copper Clearing - NCC) & Bù đồng (Copper Thieving)
- **NCC Tool**: Xóa sạch toàn bộ phần đồng thừa xung quanh đường mạch, lý tưởng cho mạch cao tần RF hoặc mạch công suất cách điện cao.
- **Copper Thieving & Robber Bar**: Tự động bù các lưới đồng hoặc thanh cân bằng mạ điện phân giúp lực ăn mòn đồng đều khi gia công hóa chất.

### 6. Tạo mặt nạ hàn & Kem hàn (Solder Mask & Solder Paste Stencils)
- Tự động tạo đường chạy dao hoặc tia laser khắc mặt nạ chống hàn (Solder Mask) và khuôn hàn dán linh kiện dán SMT (Paste Stencil).

### 7. Trình dựng hình 2D/3D phần cứng & Bộ biên tập tích hợp
- Đồ họa tăng tốc OpenGL thông qua VisPy: zoom mượt, pan tức thì, kiểm tra trực quan 3D độ sâu dao và đường chạy dao.
- Bộ công cụ chỉnh sửa trực tiếp tích hợp trong phần mềm: Gerber Editor, Excellon Editor, Geometry Editor.

---

## 🔄 Quy trình gia công / End-to-End Workflow

```mermaid
flowchart LR
    A["Thiết kế PCB<br/>(Altium, KiCad, Proteus)"] --> B["Xuất CAD<br/>(Gerber RS-274X, Excellon)"]
    B --> C["Mở trong FlatCAM<br/>(Tự động nạp tọa độ)"]
    C --> D["Tạo đối tượng hình học<br/>(Isolation, Drill, Cutout)"]
    D --> E["Tạo CNC Job<br/>(Chiều sâu cắt Z, Tốc độ F)"]
    E --> F["Xuất tệp G-Code<br/>(Post-processor GRBL/Mach3)"]
    F --> G["Gia công CNC<br/>(Thành phẩm mạch in PCB)"]
```

Quy trình gia công chuẩn trên máy CNC gồm 5 bước cốt lõi:
1. **Nạp tệp**: Mở tệp Gerber mặt đồng (`.GBL`/`.GTL`) và tệp khoan Excellon (`.DRL`/`.TXT`).
2. **Phay cách ly (Isolation)**: Chọn đường kính mũi dao (ví dụ `0.2 mm`), chiều sâu cắt Z (ví dụ `-0.04 mm`), xuất ra đối tượng hình học đường dao.
3. **Khoan lỗ (Drilling)**: Chọn các nhóm đường kính mũi khoan, đặt Z sâu xuyên bo (ví dụ `-1.7 mm`), đặt tốc độ tiến dao trục Z.
4. **Cắt biên (Cutout)**: Chọn đường kính dao cắt biên (ví dụ `1.5 mm`), số lượng chốt giữ (ví dụ `4 tabs`), chiều dày bo mạch.
5. **Lưu G-Code**: Nhấp chọn bộ tiền xử lý tương thích với máy phay (ví dụ `grbl_11`) và lưu tệp `.nc` / `.gcode` ra ổ đĩa.

👉 Xem hướng dẫn chi tiết từng cú nhấp chuột trong **[Sách Hướng dẫn Sử dụng (User Manual)](docs/USER_MANUAL.md)**.

---

## 💻 Yêu cầu hệ thống / System Requirements

| Thành phần | Yêu cầu tối thiểu | Khuyến nghị |
| :--- | :--- | :--- |
| **Hệ điều hành** | Windows 10 (64-bit), Ubuntu 20.04 LTS, macOS 11 | Windows 11 (64-bit), Ubuntu 22.04 / 24.04 LTS |
| **Python** | Python 3.8 | Python 3.10 – 3.12 |
| **GUI Framework** | PyQt5 5.15+ hoặc PyQt6 6.4+ | PyQt6 6.6+ |
| **Đồ họa / GPU** | GPU tương thích OpenGL 2.1 | NVIDIA / AMD / Intel HD Graphics hỗ trợ OpenGL 3.3+ |
| **Bộ nhớ RAM** | 4 GB RAM | 8 GB – 16 GB RAM (cho các bo mạch nhiều lớp phức tạp) |

---

## 🚀 Cài đặt & Khởi chạy / Installation & Quickstart

### Khởi chạy nhanh trên Windows (One-Click)

Nếu bạn đang sử dụng Windows, mã nguồn đã chuẩn bị sẵn các tập lệnh chạy tự động:
1. Nhấp đúp chuột vào tệp [`run_flatcam.bat`](run_flatcam.bat).
2. Hoặc mở PowerShell tại thư mục dự án và chạy:
   ```powershell
   .\run_flatcam.ps1
   ```

Tập lệnh sẽ tự động kiểm tra môi trường ảo Python (`.venvqt6`, `.venv`, hoặc `venv`), chuẩn bị cấu hình và khởi chạy FlatCAM.

---

### Cài đặt thủ công bằng Python Virtualenv

#### Bước 1: Sao chép mã nguồn (Clone Repository)
```bash
git clone https://github.com/ngochoangimsat/FlatCAM_HUB.git
cd FlatCAM_HUB
```

#### Bước 2: Tạo và kích hoạt môi trường ảo Python
- **Trên Windows (PowerShell)**:
  ```powershell
  python -m venv .venvqt6
  .\.venvqt6\Scripts\Activate.ps1
  ```
- **Trên Linux / macOS (Bash)**:
  ```bash
  python3 -m venv .venvqt6
  source .venvqt6/bin/activate
  ```

#### Bước 3: Cài đặt các gói phụ thuộc
```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

#### Bước 4: Khởi chạy ứng dụng
```bash
python FlatCAM.py
```

---

### Chế độ tự động hóa không giao diện (Headless CLI)

FlatCAM tích hợp sẵn trình thông dịch lệnh Tcl mạnh mẽ, cho phép chạy hoàn toàn tự động trong dây chuyền sản xuất hoặc kịch bản CI/CD mà không cần hiển thị cửa sổ đồ họa:

```powershell
# Chạy shell tương tác Tcl trực tiếp trên dòng lệnh
python FlatCAM.py --shell

# Thực thi một kịch bản Tcl tự động từ đầu đến cuối
python FlatCAM.py --shell --shell-script=my_production_pipeline.tcl
```

Ví dụ một đoạn kịch bản Tcl gia công tự động:
```tcl
open_gerber "board_bottom.gbl" -outname "bot"
isolate "bot" -dia 0.2 -passes 1 -overlap 0.15 -outname "bot_iso"
cncjob "bot_iso" -z_cut -0.04 -z_move 2.0 -feedrate 150 -spindlespeed 12000 -pp "grbl_11" -outname "bot_cnc"
write_gcode "bot_cnc" "output/bot_isolation.nc"
```

👉 Xem toàn bộ hơn 150 lệnh Tcl có sẵn tại **[Tcl Scripting & Automation Reference](docs/TCL_COMMANDS.md)**.

---

## 📚 Tài liệu kỹ thuật / Documentation Suite

Dự án cung cấp bộ tài liệu chuyên sâu chuẩn mực nằm trong thư mục [`docs/`](docs/):

| Tài liệu | Mô tả chi tiết |
| :--- | :--- |
| 📖 **[Sách Hướng dẫn Sử dụng (User Manual)](docs/USER_MANUAL.md)** | Cẩm nang hoàn chỉnh gồm 9 chương: hướng dẫn từng bước gia công bo mạch, giải thích thông số gia công CNC, cân chỉnh phôi 2 mặt, và 2 ca thực hành thực tế dự án Altium (`VoltageRegulator.FlatPrj`) và Proteus (`SinWave_1KHz.FlatPrj`) kèm 16 ảnh chụp giao diện. |
| 🏗️ **[System Architecture](docs/ARCHITECTURE.md)** | Đặc tả kiến trúc hệ thống: mô hình Model-View-Controller (MVC), ống dẫn dữ liệu hình học (Geometry Pipeline), hàng đợi luồng xử lý đa luồng (Worker Stack) và hệ thống Plugin. |
| 🛠️ **[Developer Guide](docs/DEVELOPMENT.md)** | Hướng dẫn nhà phát triển: thiết lập môi trường lập trình, lớp tương thích PyQt6, chuẩn định dạng code PEP 8, và kỹ thuật dò lỗi (debugging). |
| 📐 **[CAD/CAM Parsers Reference](docs/PARSERS.md)** | Tài liệu kỹ thuật các bộ phân tích cú pháp tệp: Gerber RS-274X, Excellon, DXF, SVG, TrueType Font và HPGL. |
| ⚙️ **[Preprocessors Reference](docs/PREPROCESSORS.md)** | Danh mục và nguyên lý hoạt động của các bộ hậu xử lý G-Code (GRBL, Marlin, Mach3/4, LinuxCNC, Roland...). Hướng dẫn tự viết bộ tiền xử lý riêng. |
| 💻 **[Tcl Scripting & Automation](docs/TCL_COMMANDS.md)** | Cẩm nang tự động hóa qua dòng lệnh với hơn 150 lệnh Tcl: quản lý đối tượng, tính toán hình học, sinh đường dao và xuất G-Code hàng loạt. |
| 🌐 **[Translation Guide](docs/TRANSLATION_GUIDE.md)** | Quy trình quốc tế hóa (i18n), công cụ quản lý GNU gettext (`strings.po` / `strings.mo`) và bảng thuật ngữ chuẩn hóa ngành PCB/CNC. |
| 🇻🇳 **[Vietnamese Translation Audit](docs/VI_TRANSLATION_AUDIT.md)** | Báo cáo kiểm toán chất lượng bản địa hóa tiếng Việt, danh mục đính chính hơn 140 thuật ngữ kỹ thuật chuyên ngành. |

---

## 🖩 Bộ tiền xử lý CNC / Supported CNC Preprocessors

FlatCAM cung cấp sẵn các bộ tiền xử lý (G-Code Post-Processors) tương thích hầu hết các hệ điều khiển máy phay CNC hiện nay:

- **GRBL**: `grbl_11`, `grbl_11_cl`, `grbl_laser`, `grbl_servo` (máy CNC mini 3018, máy khắc laser, điều khiển servo trục Z).
- **Marlin**: `marlin`, `marlin_laser` (máy in 3D chuyển đổi thành máy phay mạch).
- **Mach3 / Mach4**: `mach3`, `mach4` (hệ điều khiển phay công nghiệp phổ biến).
- **LinuxCNC / EMC2**: `linuxcnc` (hệ điều hành điều khiển máy CNC thời gian thực).
- **Roland**: `roland_mdx20`, `roland_mdx40` (máy phay tạo mẫu mạch in chính xác cao).
- **RepRap / TinyG**: `reprap`, `tinyg` (bộ điều khiển chuyển động mã nguồn mở).
- **Tùy biến**: Dễ dàng chỉnh sửa hoặc bổ sung tệp định dạng Python trong thư mục `appPreprocessors/`.

---

## 🌟 Điểm mới trong bản phát hành 8.995 / What's New in 8.995

Bản phát hành **8.995 Release** mang đến hàng loạt cải tiến quan trọng về độ ổn định, tương thích hiện đại và khả năng sử dụng:

1. **Chuyển đổi hoàn toàn sang PyQt6**:
   - Tương thích tối ưu với các bản phân phối Python mới nhất (Python 3.10 – 3.12+).
   - Tự động điều chỉnh tỷ lệ hiển thị trên màn hình 2K/4K (High-DPI Scaling).
2. **Hiện đại hóa công cụ hình học Shapely 2.0+**:
   - Khắc phục triệt để các cảnh báo và lỗi không tương thích với cấu trúc hình học bất biến của Shapely 2.x.
   - Sửa lỗi xuất DXF trong `GeometryObject` chuyển tiếp trực tiếp đến `camlib.Geometry.export_dxf()`.
3. **Sửa các lỗi logic nghiêm trọng trong bộ đọc DXF & SVG**:
   - **DXF**: Khắc phục thứ tự 4 đỉnh thực thể `SOLID` và `TRACE` thành `[v0, v1, v3, v2]` chống lỗi đa giác tự cắt chéo; sửa ma trận biến đổi khối chèn lồng nhau `INSERT` và mảng khối.
   - **SVG**: Sửa lỗi `svgparselength` trả về `None`, hỗ trợ dấu phẩy trong `viewBox`, xử lý chuẩn hóa giá trị fallback cho `rx`/`ry`.
4. **An toàn bảo mật & Tối ưu cú pháp**:
   - Loại bỏ hoàn toàn các hàm `eval()` không an toàn khi xử lý tọa độ, thay bằng bộ phân tích số thực an toàn.
   - Khắc phục toàn bộ cảnh báo chuỗi thoát regex trên Python 3.12+.
5. **Đại tu toàn diện bản địa hóa tiếng Việt**:
   - Rà soát hơn 3.200 chuỗi giao diện, đính chính hơn 140 thuật ngữ dịch thô sang ngôn ngữ kỹ thuật chuẩn mực (bù đồng, rãnh phay, pad hàn, dao phay ngón, tốc độ trục chính, phay cách ly...).
6. **Tích hợp Sách hướng dẫn sử dụng vào Menu phần mềm**:
   - Thêm lệnh **"Hướng dẫn sử dụng"** trong menu **"Trợ giúp"** (phím tắt **F2**), cho phép mở tài liệu tra cứu trực tiếp khi đang làm việc.

👉 Xem chi tiết lịch sử nâng cấp tại **[CHANGELOG.md](CHANGELOG.md)**.

---

## 🧪 Kiểm thử & Đảm bảo chất lượng / Testing & QA

Dự án duy trì các công cụ kiểm tra hồi quy tự động để bảo đảm mã nguồn luôn đạt chất lượng cao:

```powershell
# 1. Kiểm tra biên dịch cú pháp Python toàn bộ dự án
python -m compileall -q appGUI appTools appEditors appObjects appParsers camlib.py app_Main.py

# 2. Chạy bộ kiểm thử hồi quy logic hình học (DXF, SVG, Geometry Export)
python tools/test_logic_fixes.py

# 3. Chạy công cụ kiểm toán danh mục bản địa hóa tiếng Việt
python tools/audit_vi_translation.py
```

Tất cả các kiểm thử trên đều vượt qua 100% không có lỗi.

---

## 👥 Tác giả & Giấy phép / Authors & License

### Tác giả & Đóng góp (Credits)
- **Đào Ngọc Hoàng (ngochoangimsat)** ([ngochoangimsat@gmail.com](mailto:ngochoangimsat@gmail.com)): Lập trình viên nâng cấp nền tảng PyQt6, hiện đại hóa hình học Shapely 2.x, sửa lỗi logic bộ đọc CAD, biên tập sách hướng dẫn sử dụng, dịch thuật và bảo trì nhánh FlatCAM Tiếng Việt từ năm 2026.
- **Marius Stanciu**: Tác giả và nhà phát triển duy trì FlatCAM Beta (2016–nay).
- **Juan Pablo Caram**: Tác giả sáng lập dự án FlatCAM ban đầu (2014–2016).
- **Cộng đồng nguồn mở FlatCAM**: Các nhà phát triển, dịch giả và kỹ sư phần cứng quốc tế đã đóng góp phát triển tính năng, báo cáo lỗi và cải tiến mã nguồn.

### Giấy phép (License)
FlatCAM được phát hành dưới giấy phép nguồn mở **MIT License**. Bạn được tự do sử dụng, sửa đổi, nghiên cứu và phân phối lại phần mềm cho mục đích cá nhân, học tập hoặc thương mại.

Xem toàn văn giấy phép tại tệp **[LICENSE](LICENSE)**.
