import zipfile
import re
import xml.etree.ElementTree as ET

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"

with zipfile.ZipFile(doc_path, 'r') as z:
    for name in z.namelist():
        if name.endswith('.xml'):
            content = z.read(name).decode('utf-8', errors='ignore')
            for rid in ['rId8', 'rId9', 'rId10', 'rId11', 'rId12', 'rId13', 'rId14', 'rId15', 'rId16', 'rId17', 'rId18', 'rId19', 'rId20', 'rId21', 'rId23']:
                if rid in content:
                    print(f"Found {rid} in {name}")
                    # find surrounding text
                    pos = 0
                    while True:
                        idx = content.find(rid, pos)
                        if idx == -1:
                            break
                        start = max(0, idx - 200)
                        end = min(len(content), idx + 200)
                        snippet = content[start:end]
                        print(f"   Context for {rid} in {name}:\n   {snippet}\n")
                        pos = idx + len(rid)
