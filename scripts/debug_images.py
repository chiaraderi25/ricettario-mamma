import zipfile
import xml.etree.ElementTree as ET

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"

with zipfile.ZipFile(doc_path, 'r') as z:
    doc_xml = z.read('word/document.xml')

root = ET.fromstring(doc_xml)

ns = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'v': 'urn:schemas-microsoft-com:vml',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
}

paragraphs = root.findall('.//w:p', ns)
print(f"Total paragraphs in XML: {len(paragraphs)}")

current_heading = ""
for idx, p in enumerate(paragraphs):
    # Get all text
    p_text = "".join(p.itertext()).strip()
    
    # Check pStyle
    pStyle = p.find('.//w:pStyle', ns)
    style_val = pStyle.attrib.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '') if pStyle is not None else ''
    
    if 'Heading' in style_val or 'Titolo' in style_val:
        current_heading = f"[{style_val}] {p_text}"
        
    # Check for v:imagedata
    imagedata = p.findall('.//v:imagedata', ns)
    for img in imagedata:
        rid = img.attrib.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id', '')
        title = img.attrib.get('title', '')
        print(f"Para #{idx}: rid={rid}, title={title}, under heading: {current_heading}, text={p_text[:50]}")
