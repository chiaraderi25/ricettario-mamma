import docx
import re
import json

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

recipes_data = []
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
            recipes_data.append(current_recipe)
        current_recipe = {
            "title_raw": text,
            "category": current_cat,
            "paragraphs": []
        }
        continue
        
    if current_recipe and text:
        current_recipe["paragraphs"].append({
            "text": text,
            "style": style
        })

if current_recipe:
    recipes_data.append(current_recipe)

print(f"Total recipes collected: {len(recipes_data)}")

# Let's inspect a few recipes from different categories
for r in [recipes_data[0], recipes_data[10], recipes_data[25], recipes_data[50], recipes_data[80], recipes_data[127]]:
    print("="*60)
    print(f"RECIPE: {r['title_raw']} ({r['category']})")
    print(f"Total lines: {len(r['paragraphs'])}")
    for line in r['paragraphs'][:8]:
        print(f"  [{line['style']}] {line['text']}")
