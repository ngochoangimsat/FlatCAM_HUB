# Sách Hướng dẫn Sử dụng FlatCAM: Từ Thiết kế PCB đến Mạch in Thành phẩm trên Máy phay CNC

Cuốn sách hướng dẫn này cung cấp toàn bộ quy trình công nghệ chế tạo bo mạch in (Printed Circuit Board - PCB) theo phương pháp phay cơ khí (PCB Isolation Routing) trên máy phay CNC. Hướng dẫn dẫn dắt chi tiết từng bước, đi kèm hình ảnh thực tế chụp từ giao diện tiếng Việt của FlatCAM, giúp bạn biến các tệp thiết kế CAD/CAM thành sản phẩm mạch in hoàn chỉnh.

> **Tác giả biên soạn, cập nhật & bảo trì nhánh Tiếng Việt (từ 2026)**: **Đào Ngọc Hoàng** (`ngochoangimsat`)  
> **Email liên hệ**: [ngochoangimsat@gmail.com](mailto:ngochoangimsat@gmail.com)  
> **Phiên bản tài liệu**: 8.995 Beta (Cập nhật ngày 28/11/2026)

---

## MỤC LỤC
1. [Tổng quan Quy trình & Chuẩn bị](#1-tổng-quan-quy-trình--chuẩn-bị)
2. [Làm quen Giao diện & Thiết lập Ban đầu](#2-làm-quen-giao-diện--thiết-lập-ban-đầu)
3. [Bước 1: Nạp tệp Thiết kế Gerber & Khảo sát Bố cục](#3-bước-1-nạp-tệp-thiết-kế-gerber--khảo-sát-bố-cục)
4. [Bước 2: Tạo Đường Phay Cách ly Mạch (Isolation Routing)](#4-bước-2-tạo-đường-phay-cách-ly-mạch-isolation-routing)
5. [Bước 3: Xuất Mã G-Code Phay Đường Mạch](#5-bước-3-xuất-mã-g-code-phay-đường-mạch)
6. [Bước 4: Xử lý Tệp Khoan Lỗ (Excellon Drilling to G-Code)](#6-bước-4-xử-lý-tệp-khoan-lỗ-excellon-drilling-to-g-code)
7. [Bước 5: Cắt Biên dạng Bo Mạch Kèm Mấu Giữ (Board Cutout with Tabs)](#7-bước-5-cắt-biên-dạng-bo-mạch-kèm-mấu-giữ-board-cutout-with-tabs)
8. [Ví dụ Thực tế 1: Dự án Mạch Nguồn Ổn áp Altium Designer (`VoltageRegulator.FlatPrj`)](#8-ví-dụ-thực-tế-1-dự-án-mạch-nguồn-ổn-áp-altium-designer-voltageregulatorflatprj)
9. [Ví dụ Thực tế 2: Dự án Mạch Tạo Sóng Sin Proteus (`SinWave_1KHz.FlatPrj`)](#9-ví-dụ-thực-tế-2-dự-án-mạch-tạo-sóng-sin-proteus-sinwave_1khzflatprj)
10. [Kỹ thuật Dò Cân bằng Bề mặt (Autoleveling / Z-Probe)](#10-kỹ-thuật-dò-cân-bằng-bề-mặt-autoleveling--z-probe)
11. [Thực hành Gia công tại Máy CNC & Hoàn thiện Mạch](#11-thực-hành-gia-công-tại-máy-cnc--hoàn-thiện-mạch)
12. [Bảng Xử lý Sự cố & Lỗi thường gặp](#12-bảng-xử-lý-sự-cố--lỗi-thường-gặp)

---

## 1. Tổng quan Quy trình & Chuẩn bị

### 1.1. Nguyên lý Phay Mạch in Cơ khí (PCB Isolation Routing)
Khác với phương pháp ăn mòn hóa học truyền thống (dùng dung dịch muối sắt FeCl₃), máy phay CNC sử dụng dao khắc chữ V quay tốc độ cao để cạo sạch một rãnh đồng cực mỏng (0.035 mm) bao quanh các đường mạch và chân linh kiện, từ đó cách ly điện giữa các đường dẫn.

```
       Bản vẽ CAD (KiCad / Altium / Eagle)
                       |
                       v
         Xuất tệp Gerber (.gbr) & Excellon (.drl)
                       |
                       v
       +-------------------------------+
       |       PHẦN MỀM FLATCAM        |
       |  1. Phay cách ly (Isolation)  |
       |  2. Khoan lỗ (Drilling)       |
       |  3. Cắt biên dạng (Cutout)    |
       +-------------------------------+
                       |
                       v
        Xuất 3 tệp G-Code (.nc / .gcode)
                       |
                       v
          Máy phay CNC (GRBL / Mach3)
   [Dò Autoleveling -> Phay -> Khoan -> Cắt]
                       |
                       v
              MẠCH IN THÀNH PHẨM
```

### 1.2. Chuẩn bị Vật tư và Dụng cụ
1. **Phíp đồng gia công**:
   - Phíp sợi thủy tinh FR4 hoặc phíp giấy phíp nhựa phenolic (FR1/FR2 - dễ phay và ít mòn dao hơn).
   - Độ dày đồng tiêu chuẩn: 1 oz ≈ 35 µm (0.035 mm).
2. **Bộ dao phay chuyên dụng**:
   - **Dao phay chữ V (V-Bit Engraver)**: Góc 20° hoặc 30°, mũi nhọn 0.1 mm hoặc 0.2 mm (dùng phay cách ly đường mạch).
   - **Mũi khoan mạch in (PCB Carbide Drill Bits)**: Đường kính 0.6 mm, 0.8 mm, 1.0 mm, 1.2 mm...
   - **Dao phay ngón (Endmill)**: Dao bắp ngô hoặc dao phay 2 me cắt đường kính 1.5 mm – 2.0 mm (dùng cắt biên dạng bo mạch).
3. **Bộ tệp đầu vào**:
   - Tệp đường mạch: `Bottom_Copper.gbr` (mặt đáy) hoặc `Top_Copper.gbr` (mặt trên).
   - Tệp khoan lỗ: `Drills.drl` hoặc `Drill_PTH.exc`.
   - Tệp đường viền bo mạch: `Edge_Cuts.gbr` (nếu có).

---

## 2. Làm quen Giao diện & Thiết lập Ban đầu

Khởi chạy FlatCAM trên máy tính của bạn. Giao diện chính của FlatCAM được bố trí khoa học thành các vùng làm việc trực quan:

![Giao diện chính FlatCAM](img/01_main_interface.png)

### Các khu vực chính trên màn hình:
1. **Thanh Menu & Thanh công cụ (Top Bar)**: Chứa các lệnh mở tệp nhanh, các công cụ đo đạc, phóng to/thu nhỏ, zoom vừa màn hình (`Zoom Fit`), và bật/tắt lưới tọa độ (`Grid Snap`).
2. **Ngăn điều hướng bên trái (Notebook Panel)**:
   - **Tab Dự án (Project Tab)**: Liệt kê danh sách tất cả các đối tượng Gerber, Excellon, Geometry và CNCJob đang có trong phiên làm việc.
   - **Tab Thuộc tính (Properties / Selected Tab)**: Hiển thị các thông số chi tiết và bảng điều khiển của đối tượng đang được chọn.
   - **Tab Công cụ (Tool Tab)**: Chứa các tính năng chuyên sâu như Cắt viền bo mạch, Bù đồng, Nắn thẳng đối tượng, v.v.
3. **Khung vẽ đồ họa 2D/3D (Plot Canvas)**: Vùng trung tâm sử dụng OpenGL để hiển thị chính xác các đường mạch, lỗ khoan và đường chạy dao thời gian thực.
4. **Cửa sổ lệnh Shell (Bottom Dock)**: Nơi hiển thị thông báo trạng thái, log thực thi và cho phép gõ các lệnh tự động hóa Tcl.

### Thiết lập Đơn vị và Ngôn ngữ trong Tùy chọn (Preferences):
Trước khi thực hiện dự án đầu tiên, hãy vào menu **Chỉnh sửa → Tùy chọn** (hoặc gõ phím tắt `Ctrl+,`):

![Thiết lập Tùy chọn](img/08_preferences_general.png)

- **Đơn vị (Units)**: Chọn `MM` (Milimet) để phù hợp với chuẩn gia công tại Việt Nam.
- **Số chữ số thập phân (Decimals)**: Đặt `4` chữ số để đảm bảo độ mịn hình học.
- **Ngôn ngữ (Language)**: Chọn `Tiếng Việt` để toàn bộ thuật ngữ được Việt hóa chuẩn xác.

---

## 3. Bước 1: Nạp tệp Thiết kế Gerber & Khảo sát Bố cục

1. Nhấp vào menu **Tệp → Mở Gerber** (hoặc nhấn phím tắt `Ctrl+G`), duyệt tới thư mục chứa tệp thiết kế của bạn và chọn tệp đường mạch (ví dụ `test.gbr`).
2. Tệp Gerber sẽ được phân tích tự động và hiển thị trực tiếp trên khung vẽ:

![Mở tệp Gerber](img/02_open_gerber.png)

3. Nhấn phím `V` trên bàn phím (hoặc nút **Zoom Fit** trên thanh công cụ) để toàn bộ bo mạch vừa khít tầm nhìn màn hình.
4. **Lưu ý đối với mạch 1 lớp (Mặt đáy - Bottom Layer)**:
   - Nếu bạn phay mặt đáy của bo mạch, các đường mạch cần được lật đối xứng gương qua trục Y.
   - Để lật: Chọn đối tượng Gerber trong tab **Dự án**, chuyển sang menu **Công cụ → Lấy đối xứng** (hoặc chọn công cụ Mirror trên thanh công cụ bên phải), chọn trục `Y` và bấm **Thực hiện**.

---

## 4. Bước 2: Tạo Đường Phay Cách ly Mạch (Isolation Routing)

Đây là bước cốt lõi: FlatCAM sẽ tính toán đường viền bao quanh toàn bộ các đường mạch và chân pad với một khoảng bù dao (tool offset) chính xác.

1. Tại tab **Dự án**, nhấp chọn đối tượng Gerber vừa nạp (`bot_copper`).
2. Chuyển sang tab **Thuộc tính** ở ngăn bên trái:

![Cấu hình Phay cách ly](img/03_gerber_selected_tab.png)

3. Cuộn xuống mục **Định tuyến cách ly (Isolation Routing)** và điền các thông số kỹ thuật:
   - **Đường kính dao (Tool Dia)**: Nhập đường kính đầu mũi dao thực tế. Với dao chữ V 20°/30° ăn sâu 0.04 mm, đường kính vết cắt thực tế là khoảng `0.2 mm`.
   - **Số lượt cắt (Passes)**: Đặt `2` (hoặc `3`). 
     > [!TIP]
     > Phay 1 lượt rãnh cách ly chỉ rộng 0.2 mm, khi hàn chì bằng mỏ hàn tay rất dễ bị lem thiếc gây chập mạch. Đặt 2 lượt sẽ tạo rãnh rộng 0.35 – 0.4 mm, giúp mối hàn cực kỳ sạch đẹp và an toàn.
   - **Độ chồng lấn (Overlap)**: Đặt `15%` (hoặc `20%`) để các đường chạy dao liền kề gối lên nhau, đảm bảo không để sót sợi đồng li ti ở giữa.
   - **Kết hợp các đường chạy (Combine)**: Tích chọn để gom tất cả các lượt chạy dao vào chung một đối tượng hình học duy nhất.
4. Nhấp vào nút **Tạo hình học cách ly (Generate Geometry)** ở cuối mục.
5. Sau vài giây tính toán, một đối tượng hình học mới có tên `bot_copper_iso` xuất hiện trong tab Dự án, kèm các đường bao màu đỏ/đỏ cam hiển thị rõ ràng trên khung vẽ:

![Đường hình học cách ly](img/04_isolation_toolpaths.png)

---

## 5. Bước 3: Xuất Mã G-Code Phay Đường Mạch

Sau khi đã có đường hình học cách ly, ta tiến hành cấu hình độ sâu cắt, tốc độ chạy dao và bộ tiền xử lý để sinh mã G-Code điều khiển máy CNC.

1. Tại tab **Dự án**, nhấp chọn đối tượng hình học vừa tạo (`bot_copper_iso`).
2. Chuyển sang tab **Thuộc tính**:

![Cấu hình CNC Job](img/05_geometry_cncjob_tab.png)

3. Thiết lập các thông số cắt gọt trong mục **Tạo việc gia công CNC (Create CNC Job)**:
   - **Độ sâu cắt (Z Cut)**: Nhập `-0.04` (hoặc `-0.05 mm`).
     > [!IMPORTANT]
     > Lớp lá đồng trên phíp FR4 chỉ dày 35 µm (0.035 mm). Chỉ cần cắt sâu đúng 0.04 – 0.05 mm là đã cách ly hoàn toàn. Cắt quá sâu sẽ làm mòn nhanh mũi nhọn của dao chữ V và khiến vết cắt bị bavia to.
   - **Độ cao chạy dao an toàn (Z Move / Travel Z)**: Nhập `2.0 mm`. Đây là độ cao trục Z nhấc lên khi chạy không cắt giữa các vị trí.
   - **Tốc độ tiến dao cắt XY (Feedrate X-Y)**: Đặt `120` đến `150 mm/phút`.
   - **Tốc độ hạ trục Z (Feedrate Z)**: Đặt `30` đến `60 mm/phút` (trục Z cần hạ từ từ để tránh mẻ đầu nhọn của dao khắc carbide).
   - **Tốc độ trục chính (Spindle Speed)**: Đặt `10000` đến `12000 RPM` (tốc độ cao giúp vết cắt đồng sắc nét, không để lại xỉ bavia).
   - **Bộ tiền xử lý (Preprocessor)**: Chọn `grbl_11` nếu máy dùng mạch điều khiển GRBL (hoặc chọn `Marlin`, `Mach3` tùy theo firmware máy của bạn).
4. Nhấp vào nút **Tạo CNC Job**.
5. Màn hình sẽ hiển thị mô phỏng 3D đường chạy dao G-Code:
   - Các đường màu đỏ: Chuyển động cắt ăn vào phôi (G01).
   - Các đường màu xanh lam: Chuyển động nhấc dao di chuyển nhanh trên không (G00).

![Đường chạy dao CNC G-Code](img/06_cncjob_toolpath_canvas.png)

6. Tại tab Thuộc tính của đối tượng `bot_copper_iso_cnc`, nhấp vào nút **Lưu G-Code (Save G-Code)** và lưu tệp thành `1_isolation.nc`.

---

## 6. Bước 4: Xử lý Tệp Khoan Lỗ (Excellon Drilling to G-Code)

Mạch in cần các lỗ để cắm chân linh kiện (DIP) và các lỗ via xuyên mạch.

1. Nhấp vào menu **Tệp → Mở Excellon** (hoặc nhấn phím tắt `Ctrl+E`), chọn tệp khoan (ví dụ `Drills.drl`).
2. Chọn đối tượng Excellon trong tab **Dự án**, chuyển sang tab **Thuộc tính**.
3. Bạn sẽ thấy danh sách toàn bộ các cỡ mũi khoan có trong bo mạch (ví dụ Tool 1: 0.8 mm, Tool 2: 1.0 mm, Tool 3: 3.0 mm).

### Lựa chọn phương pháp gia công lỗ:
- **Cách 1: Khoan trực tiếp từng mũi (Drill CNC Job)**:
  - Chọn các mũi khoan cần khoan trong bảng.
  - Điền độ sâu khoan `Z Cut = -1.6 mm` (nếu phíp dày 1.6 mm, hãy đặt `-1.8 mm` để mũi khoan xuyên thủng hoàn toàn qua mặt dưới).
  - Tốc độ hạ trục Z: `Feedrate Z = 250 - 300 mm/phút`.
  - Bấm **Tạo CNC Job** → Xuất file `2_drilling.nc`.
- **Cách 2: Phay lỗ khoan bằng dao nhỏ (Milling Drills)**:
  - Nếu máy của bạn không có hệ thống thay dao tự động và bạn không muốn tháo lắp thay mũi khoan thủ công nhiều lần:
  - Sử dụng một dao phay ngón nhỏ (ví dụ Endmill 0.8 mm), FlatCAM sẽ tự động chạy nội suy xoắn ốc để khoét tất cả các lỗ có đường kính lớn hơn 0.8 mm.

---

## 7. Bước 5: Cắt Biên dạng Bo Mạch Kèm Mấu Giữ (Board Cutout with Tabs)

Sau khi phay mạch và khoan lỗ, bước cuối cùng là cắt rời bo mạch ra khỏi tấm phíp đồng lớn. Để bo mạch không bị rung giật hoặc văng ra gây gãy dao ở những milimet cắt cuối cùng, FlatCAM tích hợp tính năng tạo các **mấu giữ (tabs/bridges)** thông minh.

1. Vào menu **Công cụ → Cắt viền bo mạch (Tool Cutout)**:

![Công cụ Cắt viền Bo mạch](img/07_board_cutout_tool.png)

2. Cấu hình các thông số cắt biên dạng:
   - **Đường kính dao (Tool Dia)**: Nhập `2.0 mm` (sử dụng dao phay ngón Endmill 2.0 mm carbide).
   - **Khoảng lề biên (Margin)**: Nhập `0.1 mm` hoặc `0.5 mm` tính từ mép mạch ngoài cùng.
   - **Kích thước mấu giữ (Gap Size)**: Nhập `2.0 mm` (độ dài của đoạn phay bỏ qua để giữ mạch dính vào phôi).
   - **Số lượng mấu giữ (Gaps)**: Chọn `4` (mỗi cạnh chữ nhật có 1 mấu giữ).
3. Nhấp nút **Tạo hình học cắt viền (Create Cutout Geometry)**.
4. Chuyển sang tab Thuộc tính của đối tượng hình học cắt viền vừa sinh ra:
   - **Độ sâu cắt (Z Cut)**: Nhập `-1.7 mm` (xuyên qua phíp 1.6 mm).
   - **Cắt nhiều lớp (Multidepth)**: Tích chọn và nhập độ sâu mỗi lớp `Depth/pass = 0.5 mm` (chia 1.7 mm thành 4 lượt phay để tránh quá tải gãy dao).
   - **Bộ tiền xử lý**: `grbl_11`.
5. Nhấp **Tạo CNC Job** → Lưu tệp thành `3_cutout.nc`.

---

## 8. Ví dụ Thực tế 1: Dự án Mạch Nguồn Ổn áp Altium Designer (`VoltageRegulator.FlatPrj`)

Dự án này nằm tại thư mục `\excams\altium\VoltageRegulator.FlatPrj`. Đây là một bo mạch nguồn tuyến tính hoàn chỉnh được thiết kế trên phần mềm Altium Designer, sử dụng IC ổn áp (như LM78xx hoặc LM317), tụ lọc dung lượng lớn, diode chỉnh lưu và cọc đấu dây (Terminal Blocks).

### 8.1. Cấu trúc Tệp Đầu ra của Altium Designer:
- `VoltageRegulator.GBL`: Lớp đồng đáy (Bottom Copper Layer) chứa các đường dẫn dòng điện lớn.
- `VoltageRegulator.GTL`: Lớp đồng đỉnh (Top Copper Layer) chứa các đường liên kết phụ.
- `VoltageRegulator-RoundHoles.TXT`: Tệp khoan lỗ tròn (Excellon) cho chân linh kiện DIP.
- `VoltageRegulator-SlotHoles.TXT`: Tệp khoan rãnh dẹt (Excellon Slots) cho chân cắm nguồn DC hoặc tản nhiệt IC TO-220.
- `VoltageRegulator.GKO`: Lớp đường viền bao mạch (Keep-out Layer).

### 8.2. Các bước Xử lý & Xuất G-Code trong FlatCAM:

#### Bước 1: Nạp dự án vào FlatCAM
Vào menu **Tệp → Mở dự án...** và chọn `excams/altium/VoltageRegulator.FlatPrj`. FlatCAM sẽ nạp đồng thời toàn bộ các lớp Gerber và tệp khoan Excellon lên khung vẽ:

![Nạp Dự án Altium VoltageRegulator](img/case_altium_01_loaded.png)

#### Bước 2: Tạo đường phay cách ly cho lớp Bottom (`VoltageRegulator.GBL`)
1. Trong tab **Dự án**, chọn đối tượng `VoltageRegulator.GBL`.
2. Tại tab **Thuộc tính**, thiết lập:
   - **Đường kính dao**: `0.2 mm`.
   - **Số lượt phay**: `2` lượt.
   - **Độ chồng lấn**: `15%`.
   - Bật tùy chọn **Kết hợp (Combine)**.
3. Bấm **Tạo hình học cách ly** → Tạo ra đối tượng `VoltageRegulator_iso`:

![Phay cách ly mạch Altium](img/case_altium_02_isolation.png)

#### Bước 3: Xuất mã G-Code phay đường mạch
1. Chọn đối tượng `VoltageRegulator_iso`.
2. Tại tab Thuộc tính:
   - `Z Cut = -0.04 mm`, `Z Move = 2.0 mm`.
   - `Feedrate X-Y = 150 mm/phút`, `Feedrate Z = 60 mm/phút`.
   - `Spindle Speed = 12000 RPM`.
   - `Preprocessor`: `grbl_11`.
3. Bấm **Tạo CNC Job** → Mô phỏng đường chạy dao xuất hiện sắc nét trên khung vẽ:

![Đường chạy dao CNC cho Altium](img/case_altium_03_cncjob.png)

4. Bấm **Lưu G-Code** → Lưu thành `VoltageRegulator_iso.nc`.

#### Bước 4: Xử lý lỗ khoan tròn và rãnh dẹt
1. Chọn đối tượng `VoltageRegulator-RoundHoles.TXT` trong tab Dự án để xem bảng danh sách các mũi khoan:

![Xử lý lỗ khoan và rãnh Altium](img/case_altium_04_drills.png)

2. Cấu hình độ sâu `Z Cut = -1.7 mm` (xuyên qua phíp 1.6 mm), `Feedrate Z = 300 mm/phút`, bấm **Tạo CNC Job** → Lưu `VoltageRegulator_drills.nc`.
3. Đối với đối tượng `VoltageRegulator-SlotHoles.TXT`: Chọn công cụ **Phay rãnh (Mill Slots)** với dao phay ngón 1.0 mm để chạy theo biên dạng dẹt của chân linh kiện → Lưu `VoltageRegulator_slots.nc`.

---

## 9. Ví dụ Thực tế 2: Dự án Mạch Tạo Sóng Sin Proteus (`SinWave_1KHz.FlatPrj`)

Dự án này nằm tại thư mục `\excams\proteus\SinWave_1KHz.FlatPrj`. Đây là mạch tạo tín hiệu sin tần số 1KHz được thiết kế trên phần mềm Labcenter Proteus (ARES PCB Layout), sử dụng IC khuếch đại thuật toán op-amp DIP-8, mạng cầu Wien RC và cọc cắm tín hiệu đầu ra.

### 9.1. Cấu trúc Tệp Đầu ra của Proteus ARES:
- `SIN_1KHz - CADCAM Bottom Copper.GBR`: Đường mạch đồng mặt dưới.
- `SIN_1KHz - CADCAM Drill.DRL`: Toàn bộ tọa độ mũi khoan IC và linh kiện thụ động.
- `SIN_1KHz - CADCAM Profile.GBR`: Đường bao biên dạng thực của bo mạch do Proteus xuất ra.
- `SIN_1KHz - CADCAM Top Silk Screen.GBR`: Lớp in chữ và ký hiệu linh kiện mặt trên.

### 9.2. Các bước Xử lý & Xuất G-Code trong FlatCAM:

#### Bước 1: Nạp dự án Proteus
Vào menu **Tệp → Mở dự án...** và chọn `excams/proteus/SinWave_1KHz.FlatPrj`:

![Nạp Dự án Proteus SinWave](img/case_proteus_01_loaded.png)

Toàn bộ đường đồng màu xanh, đường viền bo mạch màu vàng (`Profile.GBR`) và các điểm khoan hiển thị đồng bộ trên cùng một gốc tọa độ.

#### Bước 2: Tạo đường phay cách ly cho mạch Proteus
1. Chọn đối tượng `SIN_1KHz - CADCAM Bottom Copper.GBR`.
2. Thiết lập: Dao chữ V `0.25 mm`, số lượt cắt `2` pass, độ chồng `15%`.
3. Bấm **Tạo hình học cách ly** → FlatCAM tạo ra đối tượng `Sin1K_iso` bao phủ toàn bộ các chân IC DIP-8 và đường tín hiệu:

![Phay cách ly mạch Proteus](img/case_proteus_02_isolation.png)

#### Bước 3: Cắt viền bo mạch chuẩn theo lớp Profile của Proteus
1. Mở công cụ **Cắt viền bo mạch (Tool Cutout)**.
2. Chọn đối tượng nguồn là `SIN_1KHz - CADCAM Profile.GBR`.
3. Đặt đường kính dao phay ngón `2.0 mm`, khoảng lề `Margin = 0.1 mm`, mấu giữ `Gaps = 4` với độ dài `Gap Size = 2.5 mm`:

![Cắt biên dạng theo Profile Proteus](img/case_proteus_03_profile_cutout.png)

4. Bấm **Tạo hình học cắt viền**, sau đó thiết lập `Z Cut = -1.7 mm` với chế độ `Multidepth = 0.5 mm/lượt` → Lưu file `SinWave_cutout.nc`.

#### Bước 4: Tạo G-Code phay đường mạch và khoan lỗ
1. Chọn `Sin1K_iso`, cấu hình `Z Cut = -0.04 mm`, `Feedrate = 150 mm/phút`, `Spindle = 12000 RPM`, Preprocessor `grbl_11`.
2. Bấm **Tạo CNC Job** → Mô phỏng đường chạy dao hoàn chỉnh trên khung vẽ:

![Đường chạy dao CNC cho mạch Proteus](img/case_proteus_04_cnc_toolpaths.png)

3. Lưu mã G-Code `SinWave_iso.nc` và file khoan `SinWave_drills.nc`.

---

## 10. Kỹ thuật Dò Cân bằng Bề mặt (Autoleveling / Z-Probe)

> [!CAUTION]
> Bề mặt tấm phíp đồng FR4 thực tế **không bao giờ phẳng tuyệt đối** (thường vênh 0.05 – 0.15 mm trên chiều dài 10 cm). Vì độ sâu phay cách ly của chúng ta chỉ là 0.04 mm, nếu không quét bù trừ độ cong bề mặt (Autoleveling / Heightmap), dao sẽ bị cày quá sâu ở chỗ phồng (làm đứt nét mạch nhỏ) và bị phay hụt không đứt đồng ở chỗ trũng!

### Hướng dẫn thiết lập kẹp dò Z (Z-Probe):
1. **Đấu nối dây tín hiệu Probe trên máy CNC**:
   - Dây kẹp cá sấu thứ nhất (chân Probe / A5 trên Arduino GRBL): Kẹp trực tiếp vào bề mặt lá đồng của phíp mạch.
   - Dây kẹp cá sấu thứ hai (chân GND): Kẹp vào thân dao phay (hoặc collet kẹp mũi khoan).
2. **Sử dụng phần mềm gửi mã (Candle hoặc bCNC)**:
   - Mở phần mềm điều khiển (ví dụ Candle).
   - Nạp tệp G-Code phay mạch `1_isolation.nc`.
   - Di chuyển đầu dao về góc dưới bên trái của bo mạch và nhấn **Zero X**, **Zero Y**, **Zero Z**.
   - Bật chức năng **Heightmap → Edit**: Thiết lập lưới dò tọa độ (ví dụ lưới 5 × 5 điểm trên diện tích bo mạch).
   - Nhấn **Probe**: Máy CNC sẽ tự động hạ đầu dao chạm vào mặt đồng ở từng điểm lưới, ghi nhận độ cao chênh lệch từng micromet.
   - Bật tích chọn **Use Heightmap**: Phần mềm sẽ tự động nội suy độ cong và bù trừ độ cao trục Z trong suốt quá trình chạy tệp G-code!

---

## 11. Thực hành Gia công tại Máy CNC & Hoàn thiện Mạch

### 9.1. Quy trình Gia công Chuẩn 3 Giai đoạn:
1. **Giai đoạn 1 - Phay đường mạch**:
   - Lắp dao chữ V 20°/30°.
   - Nạp `1_isolation.nc`, áp dụng Heightmap đã dò, bật trục chính và cho máy chạy.
   - Quan sát tiếng phay êm và rãnh đồng sáng bóng lộ lớp phíp thủy tinh bên dưới.
2. **Giai đoạn 2 - Khoan lỗ**:
   - Tháo kẹp probe, lắp mũi khoan mạch (hoặc chạy phay lỗ bằng dao nhỏ).
   - Lấy lại tọa độ Z0 (chạm đỉnh mặt phíp) mà **giữ nguyên tọa độ gốc X0, Y0**.
   - Nạp `2_drilling.nc` và bấm chạy.
3. **Giai đoạn 3 - Cắt biên dạng bo mạch**:
   - Lắp dao phay ngón Endmill 2.0 mm.
   - Lấy lại tọa độ Z0.
   - Nạp `3_cutout.nc` và cho máy cắt đứt viền mạch theo từng lớp ăn sâu dần.

### 9.2. Hoàn thiện Sản phẩm sau Gia công:
1. **Tách bo mạch**: Dùng kìm cắt móng hoặc dao trổ khẽ ấn vào 4 mấu giữ (tabs) để tách bo mạch rời khỏi phôi.
2. **Làm sạch bavia**: Dùng giấy nhám nước độ mịn cao (P1000 hoặc P1500) chà nhẹ dưới vòi nước để gạt sạch toàn bộ bavia đồng ở mép rãnh phay.
3. **Rửa mạch**: Lau khô và dùng bông tẩm cồn IPA (Isopropanol) hoặc axeton lau sạch bụi dầu mỡ bám trên bề mặt.
4. **Bảo vệ chống oxy hóa**:
   - Quét một lớp nhựa thông pha cồn (Flux liquid) lên toàn bộ bề mặt đồng để trợ hàn và ngăn đồng bị ố đen.
   - (Tùy chọn) Quét mực phủ UV Solder Mask để làm mặt nạ hàn chuyên nghiệp như bo mạch công nghiệp.

---

## 12. Bảng Xử lý Sự cố & Lỗi thường gặp

| Hiện tượng | Nguyên nhân chính | Biện pháp khắc phục |
|---|---|---|
| **Rãnh phay chỗ đứt đồng, chỗ vẫn dính liền** | Phíp đồng bị vênh hoặc bàn máy không phẳng tuyệt đối | Bắt buộc phải sử dụng tính năng **Autoleveling (Heightmap)** trong Candle/bCNC trước khi phay. |
| **Đường mạch bị cày toét, bavia đồng dựng đứng** | Mũi dao bị mẻ đầu, phay quá sâu, hoặc tốc độ trục chính quá chậm | Thay mũi dao mới; giảm độ sâu `Z Cut` về đúng `-0.04 mm`; tăng tốc độ Spindle lên tối đa (10000+ RPM). |
| **Gãy mũi nhọn dao chữ V ngay khi cắm xuống** | Tốc độ cắm dao `Feedrate Z` quá cao | Giảm `Feedrate Z` xuống `30 - 50 mm/phút` trong FlatCAM để dao hạ thật êm ái. |
| **Lỗ khoan bị lệch tâm so với pad hàn** | Tọa độ gốc X0/Y0 bị xê dịch khi thay dao | Tuyệt đối **không được bấm Zero X/Y** khi thay mũi dao; chỉ được phép lấy lại Z0. |
| **Mạch bị xê dịch hoặc bật lên khi đang cắt viền** | Băng dính cố định bị bong hoặc không bật mấu giữ (tabs) | Luôn tạo tối thiểu 4 mấu giữ trong `Tool Cutout` và sử dụng băng dính 2 mặt chuyên dụng độ dính cao. |

---

*Chúc các bạn chế tạo thành công những sản phẩm mạch in PCB chất lượng cao, sắc nét và chuyên nghiệp với FlatCAM!*
