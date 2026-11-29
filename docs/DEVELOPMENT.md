# Hướng dẫn Phát triển FlatCAM (Developer Guide)

Tài liệu này cung cấp hướng dẫn toàn diện dành cho lập trình viên muốn đóng góp, bảo trì hoặc mở rộng chức năng cho FlatCAM.

---

## 1. Yêu cầu Môi trường (Prerequisites)

- **Hệ điều hành**: Windows 10/11, Ubuntu 20.04/22.04+ (hoặc các bản phân phối Linux tương đương), macOS.
- **Python**: Khuyến nghị Python 3.8 – 3.12 (khả năng tương thích tốt với PyQt6 và Shapely 2.0).
- **Bộ thư viện đồ họa**:
  - Mã nguồn hỗ trợ cả **PyQt6** (khuyến nghị chính thức) và **PyQt5** thông qua lớp trừu tượng `qt6_compat.py`.
  - OpenGL Driver tương thích để chạy khung vẽ VisPy.

---

## 2. Thiết lập Môi trường Phát triển (Environment Setup)

### Trên Windows (PowerShell):

```powershell
# Tạo môi trường ảo
python -m venv .venvqt6

# Kích hoạt môi trường ảo
.\.venvqt6\Scripts\Activate.ps1

# Nâng cấp pip và cài đặt gói phụ thuộc
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

> [!TIP]
> Đối với thư viện GDAL trên Windows, `requirements.txt` đã cấu hình sử dụng wheel `gdal-wheel`. Nếu gặp lỗi build native, hãy đảm bảo pip đã được nâng cấp lên bản mới nhất.

### Trên Linux (Ubuntu / Debian):

```bash
# Cài đặt các gói hệ thống cần thiết
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip libspatialindex-dev libgl1-mesa-glx libfreetype6-dev

# Tạo và kích hoạt môi trường ảo
python3 -m venv .venv
source .venv/bin/activate

# Cài đặt phụ thuộc
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3. Khởi chạy Ứng dụng khi Phát triển

- **Windows**: Chạy qua script tiện ích:
  ```powershell
  .\run_flatcam.ps1
  # Hoặc trực tiếp:
  python FlatCAM.py
  ```
- **Chế độ dòng lệnh / Không mở GUI**:
  ```powershell
  python FlatCAM.py --shell
  ```
- **Mở file dự án ngay khi khởi động**:
  ```powershell
  python FlatCAM.py path/to/project.FlatPrj
  ```

---

## 4. Quy ước Mã nguồn & Thực hành Tốt nhất (Code Standards)

### A. Tương thích PyQt6 & PyQt5 (`qt6_compat.py`)
Không import trực tiếp từ `PyQt5` hoặc `PyQt6` ở các file mới nếu muốn hỗ trợ cả hai. Sử dụng mô-đun bọc `qt6_compat`:
```python
from qt6_compat import QtWidgets, QtCore, QtGui
from qt6_compat.QtCore import Qt, pyqtSignal
```

### B. Quy ước Hình học Shapely 2.0
- FlatCAM sử dụng Shapely 2.0. Tránh sử dụng các API cũ bị deprecated:
  - Dùng `geom.geoms` để lặp qua các phần tử của `MultiPolygon`, `MultiLineString`, `GeometryCollection`.
  - Không sửa đổi trực tiếp thuộc tính tọa độ của hình học (Shapely geometries là immutable trong phiên bản 2.0); luôn sử dụng `shapely.affinity` (`translate`, `scale`, `rotate`) hoặc các phép toán boolean (`intersection`, `union`, `difference`).
  - Dùng `.buffer(0)` để sửa chữa các đa giác có đỉnh tự cắt hoặc tiếp xúc không hợp lệ.

### C. An toàn Dữ liệu & Xử lý Chuỗi
- **Tuyệt đối không dùng `eval()`** để parse chuỗi tọa độ nhập từ người dùng. Luôn sử dụng `float(val.strip())` hoặc các bộ giải tích cú pháp an toàn.
- **Biểu thức chính quy (Regex)**: Luôn sử dụng Raw String `r'...'` cho các mẫu regex chứa dấu ngoặc hoặc ký tự đặc biệt (ví dụ `re.sub(r'[()\[\]]', '', text)`) để tránh `SyntaxWarning` trong Python hiện đại.

---

## 5. Kiểm thử & Đảm bảo Chất lượng (Testing & QA)

Trước khi commit bất kỳ thay đổi nào, hãy chạy toàn bộ các bước kiểm tra sau:

### 1. Kiểm tra Cú pháp toàn dự án:
```powershell
python -m compileall -q .
```

### 2. Chạy Bộ kiểm thử Logic & Phân tích hình học:
```powershell
python tools/test_logic_fixes.py
```
Bộ kiểm thử này xác minh:
- DXF SOLID, TRACE, INSERT array, và SPLINE.
- SVG viewBox, parse độ dài, và bo góc hình chữ nhật.
- Xuất DXF từ `GeometryObject`.

### 3. Kiểm tra Tính toàn vẹn của Bản dịch:
```powershell
python tools/audit_vi_translation.py
```
Đảm bảo không có chuỗi định dạng `%s` / `%d` bị lệch giữa chuỗi gốc và bản dịch, và không sót các từ dịch máy sai ngữ cảnh CAM/PCB.

### 4. Kiểm tra Định dạng Git:
```powershell
git diff --check
```

---

## 6. Hướng dẫn Mở rộng Chức năng

### Thêm một Công cụ mới (`appTools/`):
1. Tạo tệp `appTools/ToolMyNewFeature.py`.
2. Kế thừa từ `appTool.AppTool`.
3. Khởi tạo giao diện trong phương thức `__init__`, định nghĩa các điều khiển (spinbox, button, combobox).
4. Kết nối logic tính toán với `self.app.worker_task.add_delayed_task(...)` nếu thao tác tốn nhiều thời gian.
5. Đăng ký công cụ trong menu chính tại `appGUI/MainGUI.py`.

### Thêm một Lệnh Tcl mới (`tclCommands/`):
1. Tạo tệp `tclCommands/TclCommandMyCommand.py`.
2. Kế thừa từ `TclCommand` (`tclCommands/TclCommand.py`).
3. Khai báo danh sách tham số `extra = [...]` và từ điển mô tả trợ giúp.
4. Triển khai phương thức `execute(self, args, unnamed_args)`.
5. Động cơ tự động nạp lệnh vào shell của FlatCAM khi khởi động.

### Thêm hoặc Sửa Bộ tiền xử lý G-Code (`preprocessors/`):
1. Tạo tệp mới trong `preprocessors/` (ví dụ `MyController.py`).
2. Khai báo class `MyController` kế thừa từ `PreProc`.
3. Định nghĩa các phương thức: `header()`, `start_code()`, `lift()`, `down()`, `toolchange()`, `end_code()`.
4. FlatCAM sẽ tự động nhận diện và liệt kê trong danh sách chọn Preprocessor.

---

## 7. Ghi nhật ký & Gỡ lỗi (Logging & Debugging)

- Sử dụng logger chuẩn của ứng dụng:
  ```python
  import logging
  log = logging.getLogger('base2')

  log.debug("Thông tin gỡ lỗi chi tiết")
  log.info("Thông tin hoạt động")
  log.warning("Cảnh báo không nghiêm trọng")
  log.exception("Bắt ngoại lệ có kèm traceback")
  ```
- Xem log trực tiếp trên console PowerShell/Terminal hoặc trong tab **Log Console** trên giao diện chính của FlatCAM.

---

## 8. Đóng gói Ứng dụng & Tạo Bộ Cài đặt Windows (.EXE)

FlatCAM được cấu hình sẵn quy trình đóng gói nhị phân độc lập (Standalone Executable) và bộ cài đặt Windows (Inno Setup Installer):

### 8.1. Đóng gói cục bộ trên máy tính (Local Build):
1. **Yêu cầu**: Đã cài đặt `PyInstaller` và [Inno Setup 6](https://jrsoftware.org/isdl.php).
2. **Chạy kịch bản tự động**:
   ```cmd
   tools\build_installer.bat
   ```
   Kịch bản sẽ:
   - Sử dụng `FlatCAM.spec` đóng gói thư viện, Qt6 plugins và tài nguyên vào thư mục `dist\FlatCAM` (chạy `FlatCAM.exe` bên trong).
   - OR-Tools cần cả `_pywrapcp.pyd` và các DLL tại `_internal\ortools\.libs`. Spec thu thập các DLL và runtime hook đăng ký thư mục tìm DLL trước khi nhập OR-Tools.
   - Trước khi tạo bộ cài, chạy `dist\FlatCAM\FlatCAM.exe --check-native-dependencies`. Lệnh thực hiện một phép giải OR-Tools không mở giao diện; mã thoát 0 là thành công. Script build và GitHub Actions đều có bước kiểm tra này.
   - Khi phân phối bản chạy trực tiếp, phải giữ toàn bộ thư mục `dist\FlatCAM`, không chỉ sao chép riêng `FlatCAM.exe`.
   - Sử dụng `tools\installer.iss` biên dịch thành tệp cài đặt chuyên nghiệp `dist_installer\FlatCAM_8.995_Setup_x64.exe` (có icon, shortcut Desktop, đăng ký đuôi tệp `.FlatPrj`, `.FlatScript`, và bộ gỡ cài đặt).

### 8.2. Đóng gói tự động trên đám mây (GitHub Actions CI/CD):
- Dự án cung cấp workflow tự động [`.github/workflows/build_release.yml`](../.github/workflows/build_release.yml).
- Khi bạn tạo và đẩy một tag phiên bản (ví dụ `git tag v8.995 && git push origin v8.995`), GitHub Actions sẽ tự động khởi động một máy chủ ảo Windows 64-bit, cài đặt dependencies, biên dịch bộ cài đặt và tự động đính kèm tệp `.exe` vào mục **Releases** trên GitHub để người dùng tải về.
