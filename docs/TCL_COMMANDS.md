# Hướng dẫn Lệnh Tcl & Tự động hóa (Tcl Commands Reference)

FlatCAM tích hợp một shell thông dịch Tcl hoàn chỉnh, cho phép tự động hóa toàn bộ quy trình từ nạp tệp thiết kế, phay cách ly, khoan lỗ, cắt biên dạng cho đến xuất G-Code mà không cần thao tác thủ công qua chuột.

---

## 1. Cách thức Thực thi Lệnh Tcl

1. **Trên Giao diện đồ họa (GUI Shell)**:
   - Mở thanh dock **Command Line / Shell** ở cạnh dưới giao diện FlatCAM.
   - Nhập trực tiếp các câu lệnh Tcl và nhấn `Enter`.
2. **Chạy kịch bản Tcl từ tệp**:
   - Trong Shell: gõ `source path/to/script.tcl`.
3. **Chế độ không đầu (Headless / Dòng lệnh)**:
   - Khởi chạy FlatCAM ở chế độ shell trực tiếp:
     ```powershell
     python FlatCAM.py --shell
     ```
   - Chạy tự động một file kịch bản khi mở ứng dụng:
     ```powershell
     python FlatCAM.py --shell --shell-script=my_production_pipeline.tcl
     ```

---

## 2. Tra cứu Lệnh Tcl theo Nhóm Chức năng

### A. Nhóm Quản lý Tệp & Dự án (File I/O & Projects)

| Lệnh | Cú pháp & Tùy chọn | Mô tả |
|---|---|---|
| `open_gerber` | `open_gerber <filepath> -outname <tên>` | Nạp tệp Gerber RS-274X vào dự án |
| `open_excellon` | `open_excellon <filepath> -outname <tên>` | Nạp tệp khoan Excellon vào dự án |
| `open_gcode` | `open_gcode <filepath> -outname <tên>` | Nạp tệp mã CNC G-Code để mô phỏng |
| `open_dxf` | `open_dxf <filepath> -outname <tên>` | Nạp bản vẽ AutoCAD DXF |
| `open_svg` | `open_svg <filepath> -outname <tên>` | Nạp tệp đồ họa vector SVG |
| `open_project` | `open_project <filepath>` | Mở tệp dự án FlatCAM (`.FlatPrj`) |
| `save_project` | `save_project <filepath>` | Lưu toàn bộ trạng thái dự án hiện tại |
| `export_dxf` | `export_dxf <tên_đối_tượng> -filename <đường_dẫn>` | Xuất đối tượng ra tệp DXF R2010 |
| `export_svg` | `export_svg <tên_đối_tượng> -filename <đường_dẫn>` | Xuất đối tượng ra tệp đồ họa SVG |
| `write_gcode` | `write_gcode <tên_cncjob> <đường_dẫn_lưu>` | Ghi mã G-Code của đối tượng CNCJob ra đĩa |

### B. Nhóm Quản lý Đối tượng (Object Management)

| Lệnh | Cú pháp & Tùy chọn | Mô tả |
|---|---|---|
| `new` | `new` | Xóa sạch dự án hiện tại, tạo dự án mới |
| `delete` | `delete <tên_đối_tượng>` | Xóa đối tượng khỏi danh sách dự án |
| `get_names` | `get_names` | Trả về danh sách tên tất cả đối tượng đang mở |
| `set_active` | `set_active <tên_đối_tượng>` | Chọn đối tượng làm đối tượng kích hoạt hiện thời |
| `bounds` | `bounds <tên_đối_tượng>` | Trả về tọa độ chữ nhật bao `xmin ymin xmax ymax` |

### C. Nhóm Biến đổi Hình học (Geometric Transformations)

| Lệnh | Cú pháp & Tùy chọn | Mô tả |
|---|---|---|
| `offset` | `offset <tên> -distance <khoảng_cách>` | Offset biên dạng vào trong hoặc ra ngoài |
| `scale` | `scale <tên> -factor <hệ_số> [-origin <x,y>]` | Phóng to / thu nhỏ đối tượng |
| `skew` | `skew <tên> -x <góc_x> -y <góc_y>` | Làm xiên đối tượng theo góc |
| `mirror` | `mirror <tên> -axis <X/Y>` | Lấy đối xứng đối tượng (dùng khi phay mặt Bottom) |
| `set_origin` | `set_origin <tên> -origin <x,y>` | Đặt lại điểm gốc tọa độ $(0, 0)$ của đối tượng |
| `geo_union` | `geo_union <đối_tượng_1> <đối_tượng_2> -outname <tên>` | Hợp nhất 2 đối tượng hình học thành một |
| `subtract_poly` | `subtract_poly <nguồn> <đối_tượng_trừ> -outname <tên>` | Trừ diện tích đa giác |

### D. Nhóm Gia công Mạch in (CAM Operations)

#### 1. Cách ly đường mạch (`isolate`)
Tạo đường chạy dao phay rãnh cách ly quanh đường đồng:
```tcl
isolate <tên_gerber> -dia <đường_kính_dao> [-passes <số_đường>] [-overlap <tỉ_lệ_chồng>] [-outname <tên_mới>]
```
*Ví dụ*: `isolate top_copper -dia 0.2 -passes 2 -overlap 15 -outname top_iso`

#### 2. Dọn đồng không dùng (`paint` / `copper_clear`)
Phay bỏ toàn bộ các vùng đồng thừa giữa các đường mạch:
```tcl
paint <tên_đối_tượng> -dia <đường_kính> [-overlap <tỉ_lệ>] [-outname <tên>]
```

#### 3. Tạo việc gia công CNC (`cncjob`)
Chuyển đổi đường hình học sang đường chạy dao CNC:
```tcl
cncjob <tên_geometry> -z_cut -0.05 -z_move 2.0 -feedrate 120 -tooldia 0.2 -spindlespeed 10000 -pp grbl_11 -outname top_cnc
```

#### 4. Khoan lỗ CNC (`drillcncjob`)
Tạo đường chạy dao khoan lỗ từ đối tượng Excellon:
```tcl
drillcncjob <tên_excellon> -tools all -z_cut -1.6 -z_move 2.0 -feedrate_z 300 -spindlespeed 12000 -pp grbl_11 -outname drill_cnc
```

#### 5. Phay lỗ khoan bằng dao nhỏ (`milldrills`)
Sử dụng một dao phay ngón nhỏ (endmill) duy nhất để phay xoắn ốc các lỗ khoan có đường kính lớn hơn:
```tcl
milldrills <tên_excellon> -tooldia 0.8 -outname milled_holes
```

#### 6. Cắt biên dạng bo mạch (`cutout`)
Cắt viền chữ nhật quanh bo mạch kèm cầu nối giữ phôi (tabs/bridges):
```tcl
cutout <tên_đối_tượng> -dia 2.0 -margin 0.5 -gapsize 2.0 -gaps 4 -outname board_cutout
```

#### 7. Ghép mảng Panel (`panelize`)
Xếp nhiều bo mạch thành một mảng gia công hàng loạt:
```tcl
panelize <tên_đối_tượng> -box <tên_viền> -spacing_x 2 -spacing_y 2 -rows 2 -columns 3 -outname my_panel
```

---

## 3. Kịch bản Tự động hóa Mẫu (Complete Pipeline Example)

Lưu đoạn mã sau thành tệp `automate_pcb.tcl` và thực thi để tự động gia công hoàn chỉnh một bo mạch 1 lớp:

```tcl
# Thiết lập đơn vị và xóa sạch môi trường
set_sys units MM
new

# 1. Nạp tệp Gerber mặt Bottom và tệp Khoan Excellon
open_gerber "demo/Bottom_Copper.gbr" -outname bot_copper
open_excellon "demo/Drills.drl" -outname bot_drills

# 2. Lấy đối xứng qua trục Y để phay mặt đáy bo mạch
mirror bot_copper -axis Y
mirror bot_drills -axis Y

# 3. Tạo đường phay cách ly (dao v-bit 0.2mm, 2 pass cắt)
isolate bot_copper -dia 0.2 -passes 2 -overlap 20 -outname bot_iso

# 4. Tạo đường phay rãnh/lỗ cho các mũi khoan > 1.0mm
milldrills bot_drills -tooldia 1.0 -outname holes_milled

# 5. Tạo đường cắt biên dạng bo mạch (dao 2mm, viền cách 1mm, 4 mấu giữ)
cutout bot_copper -dia 2.0 -margin 1.0 -gapsize 2.5 -gaps 4 -outname board_outline

# 6. Tạo CNC Job cho từng công đoạn
# 6.1. Phay mạch cách ly (độ sâu 0.04mm)
cncjob bot_iso -tooldia 0.2 -z_cut -0.04 -z_move 2.0 -feedrate 150 -spindlespeed 12000 -pp grbl_11 -outname bot_iso_cnc

# 6.2. Khoan lỗ (độ sâu 1.6mm ăn thủng phôi)
drillcncjob bot_drills -tools all -z_cut -1.6 -z_move 2.5 -feedrate_z 300 -spindlespeed 12000 -pp grbl_11 -outname bot_drills_cnc

# 6.3. Cắt viền bo mạch (chia 3 lớp cắt: multidepth 0.6mm)
cncjob board_outline -tooldia 2.0 -z_cut -1.6 -z_move 3.0 -feedrate 200 -multidepth 1 -depthpercut 0.6 -spindlespeed 12000 -pp grbl_11 -outname cutout_cnc

# 7. Xuất toàn bộ file G-Code thành phẩm
write_gcode bot_iso_cnc "output/1_isolation.nc"
write_gcode bot_drills_cnc "output/2_drilling.nc"
write_gcode cutout_cnc "output/3_cutout.nc"

puts "==> QUY TRINH GIA CONG TU DONG HOAN TAT THANH CONG!"
```
