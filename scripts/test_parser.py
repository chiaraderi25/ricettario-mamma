import docx
import re
import json

doc_path = r"d:\regalo mamma\Ricettario_14.06_revisione_parziale 2.docx"
doc = docx.Document(doc_path)

# Image mapping based on XML inspection:
IMAGE_MAP = {
    "NIDI DI RONDINE": "assets/image2.jpeg",
    "SFOGLIA DI ZUCCHINE E POMODORI": "assets/image3.jpeg",
    "VITELLO TONNATO (per 4 persone)": "assets/image4.png",
    "PAN BRIOCHE AI SALUMI E FORMAGGIO": "assets/image5.jpeg",
    "PANZEROTTI": "assets/image6.jpeg",
    "CHIFFON CAKE ARANCIA E CIOCCOLATO": "assets/image7.jpeg",
    "CHIFFONCAKE CAFFÈ E CIOCCOLATO": "assets/image8.jpeg",
    "SBRICIOLATA DI RICOTTA": "assets/image9.png",
    "SERPE (circa 1 metro)": "assets/image10.png",
    "TORTA RAFFAELLO (per 12 porzioni)": "assets/image11.jpeg",
    "WALNUT CARAMEL CHEESECAKE": "assets/image12.jpeg",
    "BIGNÈ": "assets/image13.png",
    "BISCOTTI PAN DI ZENZERO (circa 15 biscotti)": "assets/image14.jpeg",
    "TOPINI DI CIOCCOLATO": "assets/image15.jpeg"
}

# Verbs or phrases that clearly signal a step or procedure:
STEP_STARTERS = [
    r'^(mettete|mettere|versate|versare|fate|fare|unite|unire|tagliate|tagliare|setacciate|setacciare)\b',
    r'^(sbattete|sbattere|mescolate|mescolare|infornate|infornare|cuocete|cuocere|scaldate|scaldare)\b',
    r'^(lavate|lavare|spuntate|spuntare|rosolate|rosolare|aggiungete|aggiungere|lasciate|lasciare)\b',
    r'^(lessate|lessare|prendete|prendere|distribuite|distribuire|arrotolate|arrotolare|spennellate|spennellare)\b',
    r'^(stendete|stendere|impastate|impastare|lavorate|lavorare|sbriciolate|sbriciolare|montate|montare)\b',
    r'^(foderate|foderare|disponete|disporre|decorare|decorate|spolverizzate|spolverizzare|bucherellare)\b',
    r'^(portare|portate|sciogliete|sciogliere|immergete|immergere|frullate|frullare|pelate|pelare)\b',
    r'^(sgonfiate|sgonfiare|sgusciate|sgusciare|togliete|togliere|scolate|scolare|servite|servire)\b',
    r'^(far appassire|far rosolare|far cuocere|far scaldare|far sciogliere|far raffreddare)\b',
    r'^(per prima cosa|per la preparazione|in una ciotola|in un pentolino|in una padella|in un tegame)\b',
    r'^(dalla ripresa|trascorso il tempo|dopo circa|una volta|appena l|quando l|nel frattempo)\b',
    r'^(💡|consiglio|programma:|peso:|doratura:)',
    r'^(non soffritto|terminare con|coprite con|coprire con|passate metà|et voilà|potete prepararli)\b'
]

def is_step_line(line_text):
    lt = line_text.strip().lower()
    for pattern in STEP_STARTERS:
        if re.search(pattern, lt, re.IGNORECASE):
            return True
    return False

def is_ingredient_heading(line_text):
    lt = line_text.strip().lower()
    if re.search(r'^(per (la|il|le|gli|lo)|ingredienti|frolla|ripieno|glassa|crema|base|farcitura|copertura|decorazione)', lt):
        # make sure it's not a step like "Per prima cosa"
        if not re.search(r'^(per prima cosa|per la preparazione)', lt):
            return True
    return False

def slugify(text):
    text = text.lower()
    text = re.sub(r'\(.*?\)', '', text) # remove parenthesis
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return text

recipes = []
current_cat = ""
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
        
        # Extract title and subtitle/servings
        raw_title = text
        subtitle = ""
        m = re.search(r'(\(.*?\))', raw_title)
        clean_title = raw_title
        if m:
            subtitle = m.group(1).strip('()')
            clean_title = re.sub(r'\s*\(.*?\)', '', raw_title).strip()
            
        current_recipe = {
            "id": slugify(clean_title),
            "raw_title": raw_title,
            "title": clean_title,
            "subtitle": subtitle,
            "category": current_cat,
            "image": IMAGE_MAP.get(raw_title, IMAGE_MAP.get(clean_title, None)),
            "ingredients": [],
            "steps": [],
            "notes": []
        }
        continue
        
    if current_recipe and text:
        # Categorize line
        # If we have already started steps and this line is a step or general text
        # Check if line is note/tip
        if text.startswith('💡') or text.lower().startswith('consiglio:') or text.lower().startswith('programma:') or text.lower().startswith('peso:') or text.lower().startswith('doratura:'):
            current_recipe["notes"].append(text)
        elif len(current_recipe["steps"]) > 0:
            # Already in steps
            current_recipe["steps"].append(text)
        elif is_step_line(text):
            # First step line
            current_recipe["steps"].append(text)
        elif style == 'List Paragraph' or is_ingredient_heading(text) or any(char.isdigit() for char in text[:6]) or text.lower().startswith(('q.b.', 'sale', 'olio', 'pepe', 'burro', 'latte', 'farina', 'zucchero', 'uova', 'uovo', 'un pizzico', 'pizzico', 'noce moscata', 'alici', 'tonno', 'carciofini', 'funghetti', 'olive', 'prezzemolo', 'aglio', 'maionese', 'rosso', 'maggiorana', 'cognac', 'rosmarino', 'polpo', 'pomodori', 'basilico', 'melanzane', 'prosciutto', 'formaggio', 'passata', 'alcol', 'limoni', 'fiale')):
            # Ingredient
            current_recipe["ingredients"].append(text)
        else:
            # If not clearly ingredient, could be start of step
            if len(text) > 80: # Long sentence is usually a step
                current_recipe["steps"].append(text)
            else:
                current_recipe["ingredients"].append(text)

if current_recipe:
    recipes.append(current_recipe)

print(f"Parsed {len(recipes)} recipes successfully.")

# Validate recipes
no_ing = [r['title'] for r in recipes if len(r['ingredients']) == 0]
no_steps = [r['title'] for r in recipes if len(r['steps']) == 0]

print(f"Recipes with NO ingredients: {len(no_ing)} -> {no_ing}")
print(f"Recipes with NO steps: {len(no_steps)} -> {no_steps}")
