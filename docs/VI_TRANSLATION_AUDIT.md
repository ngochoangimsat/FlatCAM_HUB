# Báo cáo rà soát bản dịch tiếng Việt

Ngày rà soát: 2026-11-28

Phạm vi: toàn bộ `locale/vi/LC_MESSAGES/strings.po`, đối chiếu với các chuỗi `_()` trong mã nguồn Python của FlatCAM.

## Kết quả

- Tổng số mục trong catalog: **3.200** (gồm 1 phần header).
- Số mục có bản dịch: **3.199**.
- Số mục bản dịch đã hiệu chỉnh nâng cao thuật ngữ đợt này: **140+**.
- Số bản dịch rỗng: **0**.
- Số chuỗi được gọi từ mã nguồn: **3.191**.
- Số chuỗi mã nguồn chưa có trong catalog: **0**.
- Số lỗi placeholder/format: **0**.
- Số cụm dịch máy bị bộ lọc chất lượng đánh dấu: **0**.

## Các nhóm thuật ngữ chuyên ngành đã chuẩn hóa

1. **Gia công phay / CNC (CAM & Milling):**
   - `Tool` / `Tool type` / `Endmill` / `Ball endmill`: Dao cắt, dao phay, dao phay ngón, dao phay cầu (thay vì "công cụ", "máy nghiền", "máy nghiền bi", "bóng(B)").
   - `Teeth` / `Flutes`: Me cắt / lưỡi cắt (thay vì "răng").
   - `Toolpath`: Đường chạy dao (thay vì "đường dẫn công cụ").
   - `Fast Plunge`: Hạ dao nhanh (thay vì "lao nhanh").
   - `Pocket`: Hốc phay (thay vì "túi").
   - `Mill Drills`: Phay mở rộng lỗ khoan (thay vì "máy khoan").
   - `Drills`: Lỗ khoan / khoan (thay vì "máy khoan").
   - `Home cycle`: Chu kỳ về gốc máy (homing) (thay vì "chu kỳ tại nhà").
   - `Origin`: Gốc tọa độ (thay vì "nguồn gốc").
   - `Snap`: Bắt điểm (thay vì "chụp").

2. **Chế tạo mạch in PCB (Gerber / Excellon / Solder / Plating):**
   - `Pad` / `Pads`: Pad hàn / chân hàn (thay vì "miếng đệm", "miếng đồng").
   - `Trace` / `Traces`: Đường mạch đồng (thay vì "dấu vết").
   - `Isolation`: Phay cách ly (thay vì "cô lập", "sự cô lập").
   - `Annular Ring`: Vành khuyên pad (thay vì "vòng hình khuyên", "đã sửa lỗi").
   - `Robber Bar`: Thanh viền cân bằng mạ (thay vì "thanh cướp", "quán bar cướp").
   - `Copper Thieving`: Bù đồng / cân bằng đồng (thay vì "trộm cắp", "ăn cắp đồng").
   - `Silkscreen`: Lớp in lụa (thay vì "màn hình lụa", "màn lụa").
   - `Solder Paste Dispensing`: Bơm kem hàn (thay vì "phân phối dán hàn", "chất hàn dán").
   - `Punch holes`: Tạo lỗ mồi khoan / lỗ định vị (thay vì "đục lỗ").
   - `Panelize` / `Panelization`: Ghép panel / tạo panel mạch (thay vì "bảng điều khiển", "phân loại").
   - `In current units`: Tính theo đơn vị hiện tại (thay vì "ở các đơn vị hiện nay").

## Kiểm tra đã chạy

```powershell
python tools/audit_vi_translation.py
git diff --check
```
