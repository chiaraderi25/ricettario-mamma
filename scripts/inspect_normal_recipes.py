import docx

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

recipes = []
current_cat = None
current_recipe = None

for i, p in enumerate(doc.paragraphs[140:], start=140):
    text = p.text.strip()
    style = p.style.name
    
    if style == 'Heading 1':
        current_cat = text
        continue
        
    if style == 'Heading 2':
        if current_recipe:
            recipes.append(current_recipe)
        current_recipe = {
            "title_raw": text,
            "category": current_cat,
            "raw_lines": []
        }
        continue
        
    if current_recipe and text:
        current_recipe["raw_lines"].append({
            "text": text,
            "style": style
        })

if current_recipe:
    recipes.append(current_recipe)

# Inspect these recipes
check_indices = [9, 12, 13, 14, 18, 21, 23, 27, 30, 40, 41, 71, 74, 98, 109, 121]
for idx in check_indices:
    r = recipes[idx]
    print("="*60)
    print(f"#{idx} {r['title_raw']}")
    for l in r['raw_lines']:
        print(f"  {repr(l['text'])}")
