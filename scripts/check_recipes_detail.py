import docx
import re
import json

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

# Let's inspect the paragraphs for each recipe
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

print(f"Total recipes: {len(recipes)}")

# Let's check recipes with very few lines or unusual patterns
for idx, r in enumerate(recipes):
    lines = r["raw_lines"]
    if len(lines) < 3:
        print(f"Warning: Recipe #{idx} '{r['title_raw']}' has only {len(lines)} lines!")
    # check styles
    styles = set(l["style"] for l in lines)
    # print if no List Paragraph
    if 'List Paragraph' not in styles:
        print(f"Recipe #{idx} '{r['title_raw']}' has NO List Paragraph! Styles: {styles}")
