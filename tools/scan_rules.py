import ast
import re
from pathlib import Path

po_file = Path("locale/vi/LC_MESSAGES/strings.po")
lines = po_file.read_text(encoding="utf-8").splitlines()

entries = []
msgid = msgstr = None
start_line = 0
field = None

for idx, line in enumerate(lines + [""], start=1):
    if not line.strip():
        if msgid is not None:
            entries.append((start_line, msgid, msgstr or ""))
        msgid = msgstr = None
        field = None
        continue
    if line.startswith("msgid "):
        field = "msgid"
        start_line = idx
        msgid = ast.literal_eval(line[6:])
    elif line.startswith("msgstr "):
        field = "msgstr"
        msgstr = ast.literal_eval(line[7:])
    elif line.startswith('"'):
        val = ast.literal_eval(line)
        if field == "msgid" and msgid is not None:
            msgid += val
        elif field == "msgstr" and msgstr is not None:
            msgstr += val

out_issues = []

# List of regex checks or heuristics for inappropriate machine translation:
rules = [
    # (pattern_in_msgstr, pattern_in_msgid, description)
    (r"nguồn gốc", r"origin", "Origin should be 'gốc tọa độ' or 'gốc'"),
    (r"chu kỳ tại nhà", r"home cycle", "Home cycle should be 'chu kỳ về gốc (homing)'"),
    (r"tại nhà", r"home", "Home should be 'về gốc' or 'gốc máy'"),
    (r"máy khoan", r"drill", "Drill (tool/hole) translated as 'máy khoan' instead of 'mũi khoan'/'khoan'/'lỗ khoan'"),
    (r"miếng đệm", r"pad", "Pad translated as 'miếng đệm' instead of 'chân hàn'/'pad'"),
    (r"tập đệm", r"pad", "Pad translated as 'tập đệm'"),
    (r"dấu vết", r"trace", "PCB trace translated as 'dấu vết' instead of 'đường mạch'"),
    (r"truy vết", r"trace", "PCB trace translated as 'truy vết' instead of 'đường mạch'"),
    (r"ký quỹ", r"margin", "Margin translated as 'ký quỹ'"),
    (r"lao nhanh", r"fast plunge", "Fast plunge translated as 'lao nhanh'"),
    (r"tốc độ lao", r"plunge", "Plunge rate translated as 'tốc độ lao'"),
    (r"tỷ lệ lao", r"plunge", "Plunge rate translated as 'tỷ lệ lao'"),
    (r"lao dốc", r"plunge", "Plunge translated as 'lao dốc'"),
    (r"thức ăn", r"feed", "Feed/feedrate translated as 'thức ăn'"),
    (r"tỷ lệ thức ăn", r"feed", "Feedrate translated as 'tỷ lệ thức ăn'"),
    (r"tốc độ nạp", r"feed", "Feedrate translated as 'tốc độ nạp'"),
    (r"tỷ lệ nạp", r"feed", "Feedrate translated as 'tỷ lệ nạp'"),
    (r"nguồn cấp", r"feed", "Feedrate translated as 'nguồn cấp'"),
    (r"nhân dân tệ", r"rmb", "RMB translated as 'nhân dân tệ'"),
    (r"chuột cắn", r"mouse bite", "Mouse bites translated as 'chuột cắn'"),
    (r"vết cắn", r"mouse bite", "Mouse bites translated as 'vết cắn'"),
    (r"kẻ trộm", r"thieving", "Thieving translated as 'kẻ trộm'"),
    (r"trộm đồng", r"copper thieving", "Copper thieving translated as 'trộm đồng'"),
    (r"màn hình lụa", r"silkscreen", "Silkscreen translated as 'màn hình lụa'"),
    (r"giải phóng mặt bằng", r"clearance", "Clearance translated as 'giải phóng mặt bằng'"),
    (r"công đoàn", r"union", "Union translated as 'công đoàn'"),
    (r"nghiệp đoàn", r"union", "Union translated as 'nghiệp đoàn'"),
    (r"giao lộ", r"intersect", "Intersection translated as 'giao lộ'"),
    (r"ngã tư", r"intersect", "Intersection translated as 'ngã tư'"),
    (r"hộp giới hạn", r"bounding", "Bounding box translated as 'hộp giới hạn'"),
    (r"hộp tổ hợp", r"combo", "Combobox translated as 'hộp tổ hợp'"),
    (r"bảng hóa", r"paneliz", "Panelize translated as 'bảng hóa'"),
    (r"cô lập", r"isolat", "Isolation translated as 'cô lập' (in PCB it's cách ly)"),
    (r"bỏ túi", r"pocket", "Pocketing translated as 'bỏ túi'"),
    (r"du lịch", r"travel", "Travel translated as 'du lịch'"),
    (r"chạy bộ", r"jog", "Jog translated as 'chạy bộ' (CNC jog = nhích trục / di chuyển thủ công)"),
    (r"kéo các yêu cầu", r"pull request", "Pull requests translated as 'kéo các yêu cầu'"),
    (r"với dia", r"with dia", "Dia translated as 'dia' instead of 'đường kính'"),
    (r"đường dẫn công cụ", r"tool\s*path", "Toolpath translated as 'đường dẫn công cụ'"),
    (r"đường dẫn", r"path", "Path (toolpath or shape) translated as 'đường dẫn'"),
    (r"công cụ", r"drill\b", "Drill translated as 'công cụ'"),
    (r"công cụ", r"mill\b", "Mill translated as 'công cụ'"),
    (r"vượt qua", r"pass", "Multi-pass / pass translated as 'vượt qua'"),
    (r"bước qua", r"stepover", "Stepover translated as 'bước qua'"),
    (r"bước nhảy", r"stepover", "Stepover translated as 'bước nhảy'"),
    (r"cầu nối", r"bridge", "Bridge"),
    (r"khoảng cách cầu", r"bridge gap", "Bridge gap"),
    (r"khoảng trống cầu", r"bridge gap", "Bridge gap"),
    (r"mảng khe", r"slot array", "Slot array translated as 'mảng khe'"),
    (r"mảng khoan", r"drill array", "Drill array translated as 'mảng khoan'"),
    (r"cắt bỏ", r"cutout", "Cutout translated as 'cắt bỏ'"),
    (r"cắt đứt", r"cutout", "Cutout translated as 'cắt đứt'"),
    (r"độ sâu cắt", r"cut z", "Cut Z"),
    (r"chiều cao", r"clearance", "Clearance"),
    (r"hàn", r"solder", "Solder"),
]

matched_lines = set()
with open("tools/audit_details.txt", "w", encoding="utf-8") as out:
    for str_pat, id_pat, desc in rules:
        out.write(f"\n======================================================\nRULE: {desc}\n")
        count = 0
        for lnum, mi, ms in entries:
            if not mi or not ms:
                continue
            if re.search(str_pat, ms, re.IGNORECASE) and re.search(id_pat, mi, re.IGNORECASE):
                count += 1
                matched_lines.add(lnum)
                out.write(f"L{lnum:5d}:\n  EN: {mi}\n  VI: {ms}\n")
        out.write(f"Total matches: {count}\n")

print(f"Total unique entry lines flagged: {len(matched_lines)}")
