import zipfile
import xml.etree.ElementTree as ET
import re

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"

with zipfile.ZipFile(doc_path, 'r') as z:
    doc_xml = z.read('word/document.xml')
    rels_xml = z.read('word/_rels/document.xml.rels')

rels_tree = ET.fromstring(rels_xml)
rel_map = {}
for r in rels_tree:
    rid = r.attrib.get('Id')
    target = r.attrib.get('Target')
    if rid and target:
        rel_map[rid] = target.replace('media/', '')

print("Rel map:", rel_map)

# Parse document.xml element by element
root = ET.fromstring(doc_xml)

# We can walk through all w:p and keep track of current Heading 1 and Heading 2
current_h1 = ""
current_h2 = ""

recipe_images = {}

for p in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    # Check pStyle
    pStyle = p.find('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pStyle')
    text = "".join(p.itertext()).strip()
    
    if pStyle is not None:
        val = pStyle.attrib.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '')
        if 'Heading1' in val or val == '1' or val == 'Titolo1':
            current_h1 = text
            current_h2 = ""
        elif 'Heading2' in val or val == '2' or val == 'Titolo2':
            current_h2 = text
            
    # Check for imagedata or blip
    xml_str = ET.tostring(p, encoding='utf-8').decode('utf-8')
    rids = re.findall(r'r:id="([^"]+)"', xml_str) + re.findall(r'r:embed="([^"]+)"', xml_str)
    for rid in rids:
        if rid in rel_map:
            img_file = rel_map[rid]
            print(f"Image {img_file} ({rid}) found in: H1='{current_h1}' | H2='{current_h2}' | Text preview='{text[:50]}'")
            if current_h2:
                if current_h2 not in recipe_images:
                    recipe_images[current_h2] = []
                recipe_images[current_h2].append(img_file)
            else:
                print(f"  -> Cover or top image: {img_file}")

print("\nRecipe images mapping summary:")
for rec, imgs in recipe_images.items():
    print(f"  {rec}: {imgs}")
