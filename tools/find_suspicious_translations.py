import ast
import re
from pathlib import Path

po_file = Path("locale/vi/LC_MESSAGES/strings.po")
entries = []
msgid = msgstr = None
start_line = 0
field = None

lines = po_file.read_text(encoding="utf-8").splitlines()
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

print(f"Total entries: {len(entries)}")

# Categories of suspicious terms
checks = {
    "RMB/currency": ["nhân dân tệ", "tệ"],
    "feed/food/feedrate": ["thức ăn", "nạp", "nguồn cấp", "tốc độ thức ăn", "tốc độ nạp", "tỷ lệ nạp", "thức ăn gia súc"],
    "plunge": ["lao", "lao dốc", "tỷ lệ lao", "tốc độ lao"],
    "margin/financial": ["ký quỹ", "quỹ"],
    "mil/million": ["triệu", "hàng triệu"],
    "inch/in": ["trong", "inch"],
    "trace/track": ["dấu vết", "truy vết"],
    "pad/cushion": ["miếng đệm", "tập đệm"],
    "via": ["thông qua"],
    "mouse bites": ["chuột cắn", "vết cắn", "cắn"],
    "copper thieving": ["trộm đồng", "kẻ trộm"],
    "silkscreen": ["màn hình lụa"],
    "clearance": ["giải phóng mặt bằng"],
    "snap": ["chụp", "chụp lưới"],
    "union/labor": ["công đoàn", "hiệp hội", "nghiệp đoàn"],
    "intersection": ["ngã tư", "giao lộ"],
    "bounding box": ["hộp giới hạn", "hộp tổ hợp"],
    "bridge": ["cây cầu"],
    "pass/step": ["vượt qua", "bước qua"],
    "drill/military": ["cuộc tập trận"],
    "panelize": ["bảng hóa"],
    "isolation": ["cô lập"],
    "pocket": ["bỏ túi"],
    "lead-in/out": ["dẫn vào", "dẫn dắt"],
    "cutout": ["cắt bỏ"],
    "travel": ["du lịch"],
    "rapid": ["nhanh chóng"],
    "dwell": ["ở lại", "trú ngụ", "cư trú"],
    "jog": ["chạy bộ"],
    "spindle": ["trục xoay", "trục chính"],
    "thermal": ["nhiệt"],
    "climb/conventional": ["leo núi", "thông thường"],
    "origin": ["nguồn gốc"],
    "home": ["nhà"],
    "tool": ["công cụ"],
}

found = {}
for cat, words in checks.items():
    found[cat] = []
    for lnum, mi, ms in entries:
        if not mi or not ms:
            continue
        ms_l = ms.lower()
        matched = [w for w in words if re.search(r'\b' + re.escape(w) + r'\b', ms_l)]
        if matched:
            found[cat].append((lnum, mi, ms, matched))

for cat, items in found.items():
    if items:
        print(f"\n=== Category: {cat} ({len(items)} items) ===")
        for lnum, mi, ms, matched in items[:15]:
            mi_clean = mi.replace('\n', ' ')[:70]
            ms_clean = ms.replace('\n', ' ')[:70]
            print(f"L{lnum:5d} [{','.join(matched)}]: {mi_clean}  ==>  {ms_clean}")
