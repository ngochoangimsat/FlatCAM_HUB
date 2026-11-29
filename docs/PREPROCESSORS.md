# Hướng dẫn Bộ tiền xử lý G-Code (Preprocessors Reference)

Tài liệu này giải thích cơ chế sinh mã G-Code trong FlatCAM, danh sách các bộ tiền xử lý (Preprocessors) tích hợp sẵn trong thư mục `preprocessors/`, cách tùy chỉnh và tạo mới một Preprocessor tương thích với bo điều khiển máy CNC/Laser của bạn.

---

## 1. Vai trò của Bộ tiền xử lý (Preprocessor)

Trong FlatCAM, đối tượng gia công `CNCJobObject` chứa các đường chạy dao hình học trừu tượng (tọa độ các điểm cắt, chuyển động dao trên không, độ sâu phay, tốc độ tiến dao).

Tuy nhiên, mỗi loại bo điều khiển máy CNC (GRBL, Mach3, LinuxCNC, Marlin, Roland, Repetier) lại có cú pháp G-Code và tập lệnh điều khiển khác nhau:
- **Cơ chế thay dao**: Có máy hỗ trợ lệnh tự động `M6`, có máy chỉ hỗ trợ tạm dừng bằng `M0` hoặc script chạm cữ đo Z (Z-probe touch plate).
- **Điều khiển trục chính / Laser**: Bật bằng `M3` (chiều kim đồng hồ), `M4` (Dynamic Laser Power trên GRBL), hoặc điều khiển qua chân quạt PWM (`FAN_pin`) trên Marlin.
- **Khởi tạo và kết thúc**: Các lệnh `G90` (tuyệt đối), `G21`/`G20` (mm/inch), `G17` (mặt phẳng XY), `M5` (tắt spindle), `M2`/`M30` (kết thúc chương trình).

Bộ tiền xử lý đóng vai trò là "trình biên dịch" chuyển đổi các đường chạy dao nội bộ thành tệp văn bản G-Code hoàn chỉnh, tối ưu cho từng loại phần cứng.

---

## 2. Danh mục Preprocessors Tích hợp sẵn

| Tên Preprocessor | Tệp mã nguồn | Đối tượng máy / Firmware | Ghi chú đặc thù |
|---|---|---|---|
| **grbl_11** | `grbl_11.py` | Máy CNC chạy GRBL v1.1+ | Chuẩn cho các dòng máy CNC mini (3018, Genmitsu...). Có kèm header chi tiết và lệnh `M6`. |
| **GRBL_11_no_M6** | `GRBL_11_no_M6.py` | CNC GRBL không hỗ trợ thay dao M6 | Sử dụng tạm dừng `M0` hoặc bỏ qua M6 để tránh lỗi "error:20 Unsupported command". |
| **GRBL_laser** | `GRBL_laser.py` | Máy khắc laser chạy GRBL | Sử dụng chế độ laser `$32=1`, điều khiển công suất `M4 S...`, không hạ trục Z. |
| **Marlin** | `Marlin.py` | Máy in 3D chuyển đổi thành CNC | Sử dụng firmware Marlin, quản lý bước di chuyển và tọa độ theo chuẩn RepRap. |
| **Marlin_laser_FAN_pin** | `Marlin_laser_FAN_pin.py` | Khắc laser qua chân quạt Marlin | Sử dụng lệnh `M106 S...` để điều chế xung PWM cho đầu phát laser. |
| **Roland_MDX_20** | `Roland_MDX_20.py` | Máy phay Roland Modela MDX | Cấu hình lệnh và bước tọa độ đặc thù cho dòng máy Roland. |
| **Toolchange_Manual** | `Toolchange_Manual.py` | Máy CNC thay dao thủ công | Di chuyển dao về tọa độ an toàn `xy_toolchange`, dừng máy để người dùng thay mũi dao và set lại zero Z. |
| **Toolchange_Probe_MACH3**| `Toolchange_Probe_MACH3.py` | Máy chạy phần mềm Mach3 có cữ đo | Nhúng macro tự động chạm đĩa đo chiều dài dao sau mỗi lần thay dao. |
| **ISEL_CNC / ISEL_ICP** | `ISEL_CNC.py`, `ISEL_ICP_CNC.py` | Máy phay công nghiệp ISEL | Định dạng lệnh cho hệ điều khiển ISEL của Đức. |

---

## 3. Kiến trúc của một Lớp Preprocessor

Tất cả các bộ tiền xử lý đều kế thừa từ lớp cơ sở `PreProc` (`appPreProcessor.py`):

```python
from appPreProcessor import *

class MyCustomPreprocessor(PreProc):
    include_header = True
    coordinate_format = "%.*f"
    feedrate_format = '%.*f'

    def start_code(self, p):
        """Khởi tạo: Header ghi chú, G21/G20, G90, khởi động trục chính M3 S..."""
        ...
        return gcode

    def lift_code(self, p):
        """Nâng dao lên độ cao an toàn (Z Move)"""
        return 'G00 Z' + self.coordinate_format % (p.coords_decimals, p.z_move)

    def down_code(self, p):
        """Hạ dao xuống độ sâu cắt (Z Cut)"""
        return 'G01 Z' + self.coordinate_format % (p.coords_decimals, p.z_cut)

    def toolchange_code(self, p):
        """Lệnh xử lý thay dao (M6 hoặc đưa về tọa độ thay dao)"""
        ...
        return gcode

    def end_code(self, p):
        """Kết thúc chương trình: Tắt spindle (M5), nâng Z, về gốc, M30"""
        ...
        return gcode
```

---

## 4. Các Biến & Thuộc tính Thường dùng (`p`)

Đối tượng thông số `p` được truyền vào các hàm của Preprocessor chứa toàn bộ trạng thái gia công:

- `p.units`: Đơn vị đo (`'IN'` hoặc `'MM'`).
- `p.coords_decimals`: Số chữ số phần thập phân của tọa độ (thường là 4 đối với inch, 3 hoặc 4 đối với mm).
- `p.feedrate`: Tốc độ tiến dao cắt mặt phẳng XY (mm/min hoặc inch/min).
- `p.z_feedrate`: Tốc độ hạ trục Z ăn vào vật liệu (plunge rate).
- `p.feedrate_rapid`: Tốc độ chạy dao nhanh G00.
- `p.z_cut`: Độ sâu cắt thực tế (thường là số âm, ví dụ `-0.05`).
- `p.z_move`: Độ cao chạy dao an toàn trên không (`travelz`, ví dụ `2.0`).
- `p.startz`: Độ cao bắt đầu phay.
- `p.spindlespeed`: Tốc độ quay trục chính (RPM), ví dụ `12000`.
- `p.tool`: Số thứ tự dao hiện tại (Tool number).
- `p.xy_toolchange`: Tuple tọa độ `(X, Y)` điểm dừng thay dao.
- `p.xy_end`: Tuple tọa độ `(X, Y)` điểm dừng sau khi hoàn tất gia công.
- `p.multidepth`: Boolean cho biết có chia nhiều lớp cắt hay không.
- `p.z_depthpercut`: Độ sâu ăn dao trên mỗi lớp cắt (nếu bật `multidepth`).

---

## 5. Hướng dẫn Tạo một Preprocessor Mới

Để tạo bộ tiền xử lý mới cho máy của bạn:

1. Tạo tệp `.py` mới trong thư mục `preprocessors/`, ví dụ `preprocessors/MyCNC.py`.
2. Tên lớp phải trùng với tên tệp (ví dụ `class MyCNC(PreProc):`).
3. Kế thừa từ `PreProc` và triển khai tối thiểu các phương thức: `start_code`, `lift_code`, `down_code`, `toolchange_code`, `end_code`.
4. Khởi động lại FlatCAM: Bộ tiền xử lý mới sẽ tự động xuất hiện trong combobox **Preprocessor** của các công cụ Isolation, Milling, Drilling và trong Preferences.
