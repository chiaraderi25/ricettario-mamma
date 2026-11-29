import docx
import re
import xml.etree.ElementTree as ET

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

rel_to_file = {}
for rel_id, rel in doc.part.rels.items():
    if 'image' in rel.target_ref:
        rel_to_file[rel_id] = rel.target_ref.split('/')[-1]

print("Rel map:", rel_to_file)

# Inspect all paragraphs
current_cat = ""
current_recipe = ""

for i, p in enumerate(doc.paragraphs):
    xml = p._p.xml
    text = p.text.strip()
    
    if p.style.name == 'Heading 1':
        current_cat = text
        current_recipe = ""
    elif p.style.name == 'Heading 2':
        current_recipe = text
        
    embeds = re.findall(r'embed="([^"]+)"', xml)
    if embeds:
        images = [rel_to_file.get(e, e) for e in embeds]
        print(f"Paragraph {i}: Image(s) {images} -> Cat: '{current_cat}' | Recipe: '{current_recipe}' | Text: '{text[:40]}'")
