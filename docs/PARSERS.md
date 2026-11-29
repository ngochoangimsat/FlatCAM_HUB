# Hướng dẫn Bộ phân tích Định dạng Tệp CAD/CAM (Parsers Reference)

Tài liệu này cung cấp chi tiết kỹ thuật về các định dạng tệp mà FlatCAM hỗ trợ đọc và phân tích, các quy chuẩn hình học, cách thức xử lý dữ liệu và thuật toán chuyển đổi sang đa giác Shapely trong gói `appParsers/`.

---

## 1. Bộ phân tích Gerber RS-274X (`appParsers/ParseGerber.py`)

Gerber là định dạng tệp tiêu chuẩn công nghiệp dùng để mô tả bố cục các lớp mạch in (PCB layout).

### Các thành phần hỗ trợ:
1. **Định dạng tọa độ (`%FS...%`)**:
   - Tọa độ tuyệt đối (Absolute) hoặc tương đối (Incremental).
   - Khử số 0 đầu (Leading Zero Suppression) hoặc số 0 đuôi (Trailing Zero Suppression).
   - Tự động nhận diện số chữ số phần nguyên và phần thập phân (ví dụ 2:4, 2:5, 3:3, 3:5).
2. **Đơn vị đo (`%MO...%`)**:
   - Hỗ trợ `%MOIN*%` (Inches) và `%MOMM*%` (Millimeters).
3. **Khẩu độ (Apertures - D-Codes)**:
   - Các hình mẫu cơ bản: Tròn (`C`), Hình chữ nhật (`R`), Hình oval/bầu dục (`O`), Đa giác đều (`P`).
   - Khẩu độ macro phức hợp (`%AM...%`): Chứa các nguyên thủy đường kính, vòng tròn, tam giác, hình bình hành ghép lại thành pad hàn tùy biến.
4. **Phân cực lớp (`%LP...%`)**:
   - `LPD` (Dark): Vẽ thêm đồng vào lớp mạch.
   - `LPC` (Clear): Cắt bỏ/xóa đồng (khử diện tích đa giác thông qua phép trừ boolean `difference` của Shapely).
5. **Nội suy chuyển động**:
   - `G01`: Chuyển động đường thẳng.
   - `G02` / `G03`: Chuyển động cung tròn cùng chiều / ngược chiều kim đồng hồ, hỗ trợ cả cung 360° (Multi-quadrant `G75`).
6. **Vùng đặc (Regions - `G36` / `G37`)**:
   - Gom các cạnh bao thành một đa giác khép kín (`Polygon`) có thể chứa các lỗ rỗng bên trong (holes/islands).

---

## 2. Bộ phân tích Khoan & Phay Excellon (`appParsers/ParseExcellon.py`)

Định dạng Excellon được sử dụng bởi các máy khoan/phay tự động để tạo lỗ xuyên (vias), lỗ gắn linh kiện (thru-hole pads) và rãnh trượt (slots).

### Các thành phần hỗ trợ:
1. **Dò định dạng tự động (Auto-format Detection)**:
   - Tự động nhận diện định dạng số thực có dấu chấm (`1.250`) hoặc định dạng số nguyên khử số 0 (`001250`).
   - Xác định đơn vị `INCH` hay `METRIC` từ header hoặc từ nội dung tọa độ.
2. **Bảng công cụ (Tool Definitions - `T-Codes`)**:
   - Nhận diện đường kính mũi khoan từ header (ví dụ: `T01C0.032` hoặc `T1F00S00C0.800`).
3. **Thao tác khoan và phay rãnh**:
   - Lỗ khoan điểm đơn (`X...Y...`).
   - Phay rãnh (`G85 X...Y...` hoặc các lệnh phay `G00/G01` hạ đầu dao).
   - Chuyển đổi mỗi lỗ khoan thành một đối tượng `Point` trong Shapely với bán kính tương ứng để kiểm tra va chạm và lập đường chạy dao.

---

## 3. Bộ phân tích DXF (`appParsers/ParseDXF.py`)

FlatCAM tích hợp thư viện **`ezdxf`** mạnh mẽ để đọc bản vẽ thiết kế 2D AutoCAD DXF (từ Release 12 đến Release 2018+).

### Các thực thể hình học hỗ trợ:
| Thực thể DXF | Chuyển đổi trong Shapely | Ghi chú kỹ thuật |
|---|---|---|
| **POINT** | `Point` (đệm buffer nhỏ) | Thích hợp làm điểm định vị hoặc tâm lỗ |
| **LINE** | `LineString` | Đoạn thẳng 2 điểm |
| **CIRCLE** | `LinearRing` / `Polygon` | Xấp xỉ bằng đa giác n-đoạn (mặc định 100 đoạn) |
| **ARC** | `LineString` | Nội suy cung tròn từ góc bắt đầu đến góc kết thúc |
| **ELLIPSE** | `LineString` / `Polygon` | Xấp xỉ elip đầy đủ hoặc cung elip |
| **LWPOLYLINE** | `LineString` / `Polygon` | Đa tuyến nhẹ, hỗ trợ cả đoạn thẳng và cung lồi (bulge) |
| **POLYLINE** | `LineString` / `Polygon` | Đa tuyến 2D truyền thống |
| **SPLINE** | `LineString` | Nội suy đường cong B-spline qua `spline2Polyline` |
| **SOLID / TRACE** | `Polygon` | Tứ giác hoặc tam giác tô đặc, tự động xếp lại đỉnh `0, 1, 3, 2` |
| **INSERT** | Danh sách hình học đã biến đổi | Khối (BLOCK) lồng nhau, hỗ trợ xoay, co giãn và mảng 2D |

### Đường ống biến đổi khối INSERT:
Khi gặp đối tượng INSERT (chèn block), hệ thống áp dụng các phép biến đổi theo đúng trình tự chuẩn:
1. **Trừ điểm gốc block**: Dịch hình học về tâm gốc $(0, 0)$ bằng tọa độ `base_point` của Block.
2. **Co giãn (`scale`)**: Áp dụng tỉ lệ $X$ (`xscale`) và tỉ lệ $Y$ (`yscale`) quanh gốc $(0, 0)$.
3. **Xoay (`rotate`)**: Xoay quanh gốc $(0, 0)$ theo góc `rotation` (độ).
4. **Phân bổ mảng 2D (`row_count`, `column_count`)**: Tính toán độ dời từng hàng và cột đã xoay theo góc `phi`, sau đó dịch đến vị trí chèn `insert`.

---

## 4. Bộ phân tích SVG (`appParsers/ParseSVG.py`)

SVG thường được dùng cho logo, mặt nạ hàn (solder mask), hình khắc nghệ thuật và đường viền mạch in mỹ thuật.

### Các thành phần hỗ trợ:
1. **Đường dẫn (`<path d="...">`)**:
   - Sử dụng thư viện `svg.path` để chia tách và tính toán:
     - `Line`: Đoạn thẳng.
     - `Arc`: Cung elip.
     - `CubicBezier` & `QuadraticBezier`: Đường cong Bézier bậc 2 và bậc 3, được xấp xỉ thành chuỗi các đoạn thẳng nhỏ theo độ phân giải người dùng thiết lập.
2. **Hình chữ nhật (`<rect>`)**:
   - Hỗ trợ góc vuông và góc bo tròn (`rx`, `ry`).
   - Tự động fallback: nếu chỉ có `rx` thì `ry = rx`; nếu chỉ có `ry` thì `rx = ry`. Giới hạn bán kính góc tối đa là nửa chiều rộng/dài để tránh đa giác bị tự cắt.
3. **Hình học cơ bản khác**: `<circle>`, `<ellipse>`, `<line>`, `<polyline>`, `<polygon>`.
4. **Chuẩn hóa viewBox & Đơn vị**:
   - Tự động trích xuất tỉ lệ `width / viewBox_width` để ánh xạ hệ tọa độ màn hình SVG về kích thước thực tế (mm hoặc inch).
   - Hỗ trợ các đơn vị CSS/SVG chuẩn: `mm`, `cm`, `in`, `pt`, `pc`, `px`.

---

## 5. Bộ phân tích Font chữ TrueType (`appParsers/ParseFont.py`)

Dùng để phay văn bản, mã linh kiện, số hiệu phiên bản trực tiếp lên bo mạch PCB:
- Đọc tệp phông chữ vector `.ttf` thông qua `freetype-py` và `fontTools`.
- Phân giải các glyph của ký tự thành đường cong Bézier, sau đó xấp xỉ thành các đa giác Shapely `Polygon` khép kín.
- Hỗ trợ tính toán khoảng cách ký tự (kerning), độ cao dòng (line height) và căn chỉnh (alignment).

---

## 6. Bộ phân tích G-Code CNC (`appParsers/ParseGCode.py`)

Dùng để nạp lại mã G-Code đã tạo (Backplotting & Toolpath Verification):
- Phân tích các lệnh chuyển động: `G00` (chạy dao nhanh không cắt), `G01` (chuyển động cắt tuyến tính), `G02` / `G03` (cung tròn).
- Phân tích độ cao $Z$: Phân biệt chuyển động trên không (`travelz`) và chuyển động cắt vào vật liệu (`cutz`).
- Chuyển đổi mã CNC thành các đường `LineString` có mã màu riêng biệt trên khung vẽ VisPy để người dùng kiểm tra trước khi đưa lên máy gia công thực tế.
