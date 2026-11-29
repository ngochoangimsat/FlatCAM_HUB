#!/usr/bin/env python3
import sys
import struct
import ast
from pathlib import Path

def parse_po(po_path):
    catalog = {}
    msgid = None
    msgstr = None
    field = None
    
    with open(po_path, 'r', encoding='utf-8') as f:
        lines = f.readlines() + ["\n"]
        
    for line in lines:
        line_s = line.strip()
        if not line_s:
            if msgid is not None and msgstr is not None:
                catalog[msgid] = msgstr
            msgid = msgstr = None
            field = None
            continue
            
        if line.startswith("msgid "):
            field = "msgid"
            try:
                msgid = ast.literal_eval(line[6:].strip())
            except Exception:
                msgid = line[6:].strip().strip('"')
        elif line.startswith("msgstr "):
            field = "msgstr"
            try:
                msgstr = ast.literal_eval(line[7:].strip())
            except Exception:
                msgstr = line[7:].strip().strip('"')
        elif line.startswith('"'):
            try:
                val = ast.literal_eval(line.strip())
            except Exception:
                val = line.strip().strip('"')
            if field == "msgid" and msgid is not None:
                msgid += val
            elif field == "msgstr" and msgstr is not None:
                msgstr += val
                
    if msgid is not None and msgstr is not None:
        catalog[msgid] = msgstr
    return catalog

def write_mo(catalog, mo_path):
    # Sort keys for binary search support in gettext
    keys = sorted(catalog.keys())
    # Ensure empty key (header) is first if present
    if "" in keys:
        keys.remove("")
        keys.insert(0, "")
        
    num_strings = len(keys)
    orig_table_offset = 28
    trans_table_offset = 28 + num_strings * 8
    
    orig_bytes = []
    trans_bytes = []
    for k in keys:
        orig_bytes.append(k.encode('utf-8') + b'\x00')
        trans_bytes.append(catalog[k].encode('utf-8') + b'\x00')
        
    current_offset = trans_table_offset + num_strings * 8
    orig_table = []
    for b in orig_bytes:
        orig_table.append((len(b) - 1, current_offset))
        current_offset += len(b)
        
    trans_table = []
    for b in trans_bytes:
        trans_table.append((len(b) - 1, current_offset))
        current_offset += len(b)
        
    with open(mo_path, 'wb') as f:
        # Magic: 0x950412de
        f.write(struct.pack('<Iiiiiii',
            0x950412de, # magic
            0,          # revision
            num_strings,
            orig_table_offset,
            trans_table_offset,
            0,          # hash table size
            0           # hash table offset
        ))
        for length, offset in orig_table:
            f.write(struct.pack('<ii', length, offset))
        for length, offset in trans_table:
            f.write(struct.pack('<ii', length, offset))
        for b in orig_bytes:
            f.write(b)
        for b in trans_bytes:
            f.write(b)
    print(f"Compiled {num_strings} strings into {mo_path}")

if __name__ == '__main__':
    po_file = Path('locale/vi/LC_MESSAGES/strings.po')
    mo_file = Path('locale/vi/LC_MESSAGES/strings.mo')
    cat = parse_po(po_file)
    write_mo(cat, mo_file)
