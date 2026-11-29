import os
import zipfile
import re
import json
import docx

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"

# 1. Inspect images in the zip
with zipfile.ZipFile(doc_path, 'r') as z:
    media_files = [f for f in z.namelist() if f.startswith('word/media/')]
    print("Media files in docx:")
    for m in media_files:
        info = z.getinfo(m)
        print(f"  {m} ({info.file_size} bytes)")

doc = docx.Document(doc_path)

# Let's inspect paragraphs with drawings/images
print("\n--- Checking paragraphs with images ---")
for i, p in enumerate(doc.paragraphs):
    xml = p._p.xml
    if "drawing" in xml or "blip" in xml:
        embeds = re.findall(r'r:embed="([^"]+)"', xml)
        print(f"P{i} (style={p.style.name}, text={p.text[:30]}): embeds={embeds}")

# Let's map relationship IDs to filenames
rels = doc.part.rels
for rel_id, rel in rels.items():
    if "image" in rel.target_ref:
        print(f"Rel ID {rel_id} -> {rel.target_ref}")
