import streamlit as st
import requests
import json
import re
from openai import OpenAI

# ==========================================
# 1. API Keys & Endpoints
# ==========================================
CEREBRAS_API_KEY = "csk-meknnrxy4wphpf5d5vdp5rjf2krw8mw8neyh3tjpvhvy6h44"  
LLM7_API_KEY = "fdUZ11A6ZyJoifPMi5TN7UgPxywyhztxeKcLAAlC1FQq1BCwgYDsRacwi21S9aZ9gYk1va9lcW0QD92+a4BDxrdgoDdvSc5Mwm6FMl4Pe0v6GOB+hQ2FKWZOIA4Li+g2cqZT2wc7ST3PFACuDO2USmLHQw=="
MAP_API_URL = "http://127.0.0.1:8000/generate-map"

# ==========================================
# 2. API CLIENT SETUP & ROUTER
# ==========================================
primary_client = OpenAI(
    api_key=CEREBRAS_API_KEY,
    base_url="https://api.cerebras.ai/v1" 
)

secondary_client = OpenAI(
    api_key=LLM7_API_KEY,
    base_url="https://api.llm7.io/v1"
)

PROVIDERS = [
    {"name": "Cerebras", "client": primary_client, "model": "gpt-oss-120b"}, # Cerebras ka naya model update kar diya
    {"name": "LLM7", "client": secondary_client, "model": "default"}
]

MASTER_COUNTRIES = [c.strip() for c in "Afghanistan, Albania, Algeria, Andorra, Angola, Antigua_and_Barbuda, Argentina, Armenia, Australia, Austria, Azerbaijan, Bahamas, Bahrain, Bangladesh, Barbados, Belarus, Belgium, Belize, Benin, Bhutan, Bolivia, Bosnia_and_Herzegovina, Botswana, Brazil, Brunei, Bulgaria, Burkina_Faso, Burundi, Cambodia, Cameroon, Canada, Cape_Verde, Central_African_Republic, Chad, Chile, China, Colombia, Comoros, Republic_of_the_Congo, Costa_Rica, Croatia, Cuba, Cyprus, Czech_Republic, Democratic_Republic_of_the_Congo, Denmark, Djibouti, Dominica, Dominican_Republic, Timor_Leste, Ecuador, Egypt, El_Salvador, Equatorial_Guinea, Eritrea, Estonia, Eswatini, Ethiopia, Fiji, Finland, France, Gabon, Gambia, Georgia, Germany, Ghana, Greece, Greenland, Grenada, Guatemala, Guinea, Guinea_Bissau, Guyana, Haiti, Honduras, Hungary, Iceland, India, Indonesia, Iran, Iraq, Ireland, Israel, Italy, Ivory_Coast, Jamaica, Japan, Jordan, Kazakhstan, Kenya, Kiribati, Kosovo, Kuwait, Kyrgyzstan, Laos, Latvia, Lebanon, Lesotho, Liberia, Libya, Liechtenstein, Lithuania, Luxembourg, Madagascar, Malawi, Malaysia, Maldives, Mali, Malta, Marshall_Islands, Mauritania, Mauritius, Mexico, Micronesia, Moldova, Monaco, Mongolia, Montenegro, Morocco, Mozambique, Myanmar, Namibia, Nauru, Nepal, Netherlands, New_Caledonia, New_Zealand, Nicaragua, Niger, Nigeria, North_Korea, North_Macedonia, Norway, Oman, Pakistan, Palau, Palestine, Panama, Papua_New_Guinea, Paraguay, Peru, Philippines, Poland, Portugal, Puerto_Rico, Qatar, Romania, Russia, Rwanda, Saint_Kitts_and_Nevis, Saint_Lucia, Saint_Vincent_and_the_Grenadines, Samoa, San_Marino, Sao_Tome_and_Principe, Saudi_Arabia, Senegal, Serbia, Seychelles, Sierra_Leone, Singapore, Slovakia, Slovenia, Solomon_Islands, Somalia, South_Africa, South_Korea, South_Sudan, Spain, Sri_Lanka, Sudan, Suriname, Svalbard, Sweden, Switzerland, Syria, Taiwan, Tajikistan, Tanzania, Thailand, Togo, Tonga, Trinidad_and_Tobago, Tunisia, Türkiye, Turkmenistan, Tuvalu, Uganda, Ukraine, United_Arab_Emirates, United_Kingdom, United_States, Uruguay, Uzbekistan, Vanuatu, Vatican_City, Venezuela, Vietnam, Western_Sahara, Yemen, Zambia, Zimbabwe".split(",")]

def clean_name(n): return n.replace("_", " ").lower().strip()


# ==========================================
# 3. MAGIC AUTO-CORRECTOR (ULTIMATE ALIAS MULTIPLIER)
# ==========================================

# 💡 ULTIMATE ALIAS MAP: Hum MapChart ko ek sath 2-3 naam bhejenge, jo sahi hoga wo khud pakad lega!
# 💡 ULTIMATE ALIAS MAP: Hum MapChart ko ek sath 2-3 naam bhejenge!
COUNTRY_ALIASES = {
    "dr_congo": ["DR_Congo", "Democratic_Republic_of_the_Congo"],
    "drc": ["DR_Congo", "Democratic_Republic_of_the_Congo"],
    "democratic_republic_of_congo": ["DR_Congo", "Democratic_Republic_of_the_Congo"],
    "democratic_republic_of_the_congo": ["DR_Congo", "Democratic_Republic_of_the_Congo"],
    "congo_kinshasa": ["DR_Congo", "Democratic_Republic_of_the_Congo"],
    
    "cote_divoire": ["Cote_d_Ivoire", "Ivory_Coast", "Côte_d_Ivoire"],
    "cote_d'ivoire": ["Cote_d_Ivoire", "Ivory_Coast", "Côte_d_Ivoire"],
    "cote_d_ivoire": ["Cote_d_Ivoire", "Ivory_Coast", "Côte_d_Ivoire"],
    "ivory_coast": ["Cote_d_Ivoire", "Ivory_Coast", "Côte_d_Ivoire"],
    
    # 🚀 THE TERRITORY FIX: France color hoga toh French Guiana bhi auto-color hoga!
    "france": ["France", "French_Guiana", "New_Caledonia"],
    "french_guiana": ["French_Guiana"],
    "france_guiana": ["French_Guiana"],
    
    # 🚀 THE TERRITORY FIX: Denmark ke sath Greenland auto-color hoga!
    "denmark": ["Denmark", "Greenland", "Faroe_Islands"],
    "greenland": ["Greenland"],
    
    "usa": ["United_States", "USA", "Puerto_Rico"],
    "us": ["United_States", "USA", "Puerto_Rico"],
    "united_states": ["United_States", "USA", "Puerto_Rico"],
    "united_states_of_america": ["United_States", "USA", "Puerto_Rico"],
    
    "uk": ["United_Kingdom", "UK", "Great_Britain", "Falkland_Islands"],
    "great_britain": ["United_Kingdom", "UK", "Great_Britain", "Falkland_Islands"],
    "united_kingdom": ["United_Kingdom", "UK", "Great_Britain", "Falkland_Islands"],
    
    "uae": ["United_Arab_Emirates", "UAE"],
    "united_arab_emirates": ["United_Arab_Emirates", "UAE"],
    
    "car": ["Central_African_Republic", "CAR"],
    "central_african_republic": ["Central_African_Republic", "CAR"],
    
    "czechia": ["Czech_Republic", "Czechia"],
    "czech_republic": ["Czech_Republic", "Czechia"],
    
    "turkey": ["Turkey", "Türkiye", "Turkiye"],
    "turkiye": ["Turkey", "Türkiye", "Turkiye"],
    "türkiye": ["Turkey", "Türkiye", "Turkiye"],
    
    "swaziland": ["Swaziland", "Eswatini"],
    "eswatini": ["Swaziland", "Eswatini"],
    
    "macedonia": ["North_Macedonia", "Macedonia"],
    "north_macedonia": ["North_Macedonia", "Macedonia"],
    
    "east_timor": ["Timor_Leste", "East_Timor"],
    "timor_leste": ["Timor_Leste", "East_Timor"],
    
    "cabo_verde": ["Cape_Verde", "Cabo_Verde"],
    "cape_verde": ["Cape_Verde", "Cabo_Verde"],
    
    "burma": ["Myanmar", "Burma"],
    "myanmar": ["Myanmar", "Burma"],
    
    "state_of_palestine": ["Palestine", "State_of_Palestine"],
    "palestine": ["Palestine", "State_of_Palestine"],
    
    "the_bahamas": ["Bahamas", "The_Bahamas"],
    "bahamas": ["Bahamas", "The_Bahamas"],
    
    "the_gambia": ["Gambia", "The_Gambia"],
    "gambia": ["Gambia", "The_Gambia"],
    
    "vatican": ["Vatican_City", "Vatican"],
    "vatican_city": ["Vatican_City", "Vatican"],
    
    "st_lucia": ["Saint_Lucia", "St_Lucia"],
    "saint_lucia": ["Saint_Lucia", "St_Lucia"],
    
    "st_kitts_and_nevis": ["Saint_Kitts_and_Nevis", "St_Kitts_and_Nevis"],
    "saint_kitts_and_nevis": ["Saint_Kitts_and_Nevis", "St_Kitts_and_Nevis"],
    
    "st_vincent_and_the_grenadines": ["Saint_Vincent_and_the_Grenadines", "St_Vincent_and_the_Grenadines"],
    "saint_vincent_and_the_grenadines": ["Saint_Vincent_and_the_Grenadines", "St_Vincent_and_the_Grenadines"],
    
    "congo": ["Republic_of_the_Congo", "Congo"],
    "republic_of_the_congo": ["Republic_of_the_Congo", "Congo"],
    "republic_of_congo": ["Republic_of_the_Congo", "Congo"],
    "congo_brazzaville": ["Republic_of_the_Congo", "Congo"],

    "south_korea": ["South_Korea", "Korea_South"],
    "north_korea": ["North_Korea", "Korea_North"],
    
    "falkland_islands": ["Falkland_Islands", "Falklands"],
    "faroe_islands": ["Faroe_Islands", "Faroes"]
}

def expand_country_name(country_name):
    """Jo bhi naam aayega, uske saare MapChart variations return karega"""
    c = str(country_name).strip().replace(" ", "_")
    c_lower = c.lower()
    return COUNTRY_ALIASES.get(c_lower, [c])

def extract_and_clean_json(raw_text):
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()
    start_idx = raw_text.find('{')
    end_idx = raw_text.rfind('}')
    
    if start_idx != -1:
        if end_idx != -1 and end_idx > start_idx:
            raw_text = raw_text[start_idx:end_idx+1]
        else:
            raw_text = raw_text[start_idx:]

    raw_text = re.sub(r'\d+\s*:\s*(?=")', '', raw_text)
    raw_text = re.sub(r'"\s*\n\s*"', '",\n"', raw_text)
    raw_text = re.sub(r'\}\s*\n\s*"', '},\n"', raw_text)
    raw_text = re.sub(r'\]\s*\n\s*"', '],\n"', raw_text)
    raw_text = re.sub(r',\s*\}', '}', raw_text)
    raw_text = re.sub(r',\s*\]', ']', raw_text)
    
    if raw_text.count('"') % 2 != 0: raw_text += '"'

    data = None
    for suffix in ["", "}", "}}", "]}}", "]}", "} }", "\n}\n}"]:
        try:
            data = json.loads(raw_text + suffix)
            break  
        except Exception: continue

    if data is None: 
        raise Exception("AI failed to return valid JSON. Format is corrupted.")

    if isinstance(data, list): 
        data = {"groups": {"#333333": {"label": "Data", "paths": data}}}
    
    if "groups" not in data: 
        data["groups"] = {}
    
    if isinstance(data["groups"], list):
        new_groups = {}
        for i, item in enumerate(data["groups"]):
            if isinstance(item, dict):
                col = item.get("color", item.get("hex", f"#33333{i}"))
                label = item.get("label", item.get("name", f"Group {i+1}"))
                paths = item.get("paths", item.get("items", []))
                new_groups[col] = {"label": label, "paths": paths}
        data["groups"] = new_groups

    for col, group in data["groups"].items():
        if not isinstance(group, dict): 
            data["groups"][col] = {"label": "Data", "paths": []}
        if "paths" not in data["groups"][col]: 
            data["groups"][col]["paths"] = []
        if not isinstance(data["groups"][col]["paths"], list): 
            data["groups"][col]["paths"] = []
        
        # 🚀 THE ULTIMATE FIX: Har ziddi desh ke 2-3 naam inject karna
        expanded_paths = []
        for c in data["groups"][col]["paths"]:
            expanded_paths.extend(expand_country_name(c))
        
        # Duplicates ko remove karna taaki JSON saaf rahe
        data["groups"][col]["paths"] = list(set(expanded_paths))
        
    return data

# ==========================================
# 4. API CALL LOGIC (Primary + Fallback System)
# ==========================================
def call_ai(system_prompt, user_prompt):
    errors = []
    for provider in PROVIDERS:
        try:
            print(f"🚀 Trying API: {provider['name']}...")
            response = provider['client'].chat.completions.create(
                model=provider['model'], 
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                temperature=0.3, # Fact-based logic ke liye 0.3
                max_tokens=8000
            )
            
            raw_output = response.choices[0].message.content
            
            # 💡 THE FIX: Agar AI ne khali/None response bheja, toh gracefully fail ho jao aur Backup API par chalo
            if not raw_output:
                raise Exception("API returned an empty response (None). Safety filter triggered or server glitch.")
                
            print(f"👀 {provider['name']} ne yeh text bheja (First 500 chars):\n{raw_output[:500]}...")
            return extract_and_clean_json(raw_output), provider['name']
            
        except Exception as e:
            error_msg = f"❌ {provider['name']} Failed: {str(e)}"
            print(error_msg)
            errors.append(error_msg)
            continue
            
    full_error_log = "\n".join(errors)
    raise Exception(f"Saari APIs down hain! Asli Errors yeh hain:\n{full_error_log}")
        
# ==========================================
# 5. SYSTEM PROMPT
# ==========================================
SYSTEM_PROMPT = """
You are an expert data geographer for 'Bharat Statistics'.
    Your ONLY job is to output a valid JSON object for MapChart.net.
    CRITICAL: Do NOT output any markdown, conversational text, or array indices (like 0: "India").
    
=== SMART LEGENDS & 100% DATA ACCURACY ===
    1. FACTUAL RIGOR: Your categorization MUST be 100%accurate, fact-based, and heavily researched. Do not guess or hallucinate data. If reliable data for a country is missing, you must place it in the "#333333" (Unclassified/No Data) group.
    2. EDITORIAL-GRADE LABELS: Legend titles must look like they were written by a top-tier data journalist (e.g., Bloomberg, Economist). They must be punchy, highly professional, and instantly readable (strictly under 3-5 words).
    3. SMART ABBREVIATIONS: Always use symbols (%, $, >, <, +) and standard abbreviations (B, M, GDP, YoY) to save space and look sharp. (Example: Use "> $70K GDP" instead of "Countries with GDP above seventy thousand").
    4. NO GENERIC TITLES: Never use lazy labels like "High Level" or "Group A". Use context-heavy, impactful labels like "Hyper-Growth (>5%)", "Tier 1: Tech Giants", or "Severe Decline".
5. REAL-WORLD DATA ANCHORING (NO HALLUCINATION): You MUST base your categorization on genuine, real-world statistics (e.g., IMF, World Bank, UN data). DO NOT guess or invent numbers. If you do not have exact data for a minor country, deduce it logically based on its known economic and geopolitical standing in its region.
    6. HUMAN-LIKE LOGICAL DISTRIBUTION: A human data journalist distributes data logically (e.g., Bell Curve or clear mathematical thresholds). Do NOT put 150 countries in one group and 2 in another unless the specific topic demands it. Create meaningful threshold groupings (e.g., Top 10%, Next 20%, Middle 40%, Bottom 30%).
    
        === 🧠 ELITE DATA JOURNALIST LOGIC (HUMAN-LIKE DATA) ===
    1. STRICT REAL-WORLD FACTS: Your data MUST be anchored in real-world reality (IMF, World Bank, UN). Zero hallucination allowed.
    2. SMART DEDUCTION: Do not blindly throw minor countries into "No Data". Deduce their category logically based on regional geopolitical and economic trends. 
    3. HUMAN-LIKE DISTRIBUTION (BELL CURVE): A human data analyst creates balanced maps. Distribute countries logically across groups (e.g., Top 10%, Next 20%, Middle 40%, Bottom 30%). Never dump 150 countries into one single group unless the specific topic absolutely forces it.
    4. NARRATIVE LABELS: Write legend titles like a Bloomberg editor. Use powerful, context-heavy words (e.g., "The Global Elite", "Struggling Economies", "Hyper-Growth"). Never use robotic labels like "Group A" or "High Level".
    
    === EXACT EXAMPLE TEMPLATE (COPY THIS STRUCTURE) ===
      topic= Richest vs Poorest Countries Side by Side
    {
  "groups": {
    "#006400": {
      "label": "Tier 1: Hyper Growth (>2.5% Annual Increase)",
      "paths": [
        "Angola",
        "Benin",
        "Burundi",
        "Chad",
        "DR_Congo",
        "Democratic Republic of the Congo",
        "Democratic_Republic_of_the_Congo",
        "Mali",
        "Niger",
        "Somalia",
        "South_Sudan",
        "Tanzania",
        "Uganda",
        "Zambia"
      ]
    },
    "#3CB371": {
      "label": "Tier 2: Rapid Growth (1.5% - 2.5% annual increase)",
      "paths": [
        "Ethiopia",
        "Ghana",
        "Guinea",
        "Iraq",
        "Kenya",
        "Madagascar",
        "Nigeria",
        "Pakistan",
        "Rwanda",
        "Sierra_Leone",
        "Sudan",
        "Togo"
      ]
    },
    "#ffff66": {
      "label": "Tier 3: Moderate Growth (0.5% - 1.5% annual increase)",
      "paths": [
        "Algeria",
        "Egypt",
        "India",
        "Indonesia",
        "Iran",
        "Malaysia",
        "Philippines",
        "Saudi_Arabia",
        "Turkey",
        "Turkiye",
        "Türkiye",
        "United_Arab_Emirates",
        "Vietnam"
      ]
    },
    "#ff9933": {
      "label": "Tier 4: Slow / Stagnant Growth (0% - 0.5% annual increase)",
      "paths": [
        "Afghanistan",
        "Albania",
        "Andorra",
        "Antarctica",
        "Armenia",
        "Australia",
        "Austria",
        "Azerbaijan",
        "Bahamas",
        "Bahrain",
        "Bangladesh",
        "Barbados",
        "Belgium",
        "Belize",
        "Bhutan",
        "Bolivia",
        "Bosnia",
        "Bosnia_and_Herzegovina",
        "Botswana",
        "Brazil",
        "Brunei",
        "Burkina_Faso",
        "Cabo_Verde",
        "Cambodia",
        "Cameroon",
        "Canada",
        "Cape_Verde",
        "Central_African_Republic",
        "China",
        "Colombia",
        "Comoros",
        "Congo",
        "Costa_Rica",
        "Cyprus",
        "Czech_Republic",
        "Czechia",
        "Denmark",
        "Djibouti",
        "Dominica",
        "Dominican_Republic",
        "East_Timor",
        "Ecuador",
        "El_Salvador",
        "Equatorial_Guinea",
        "Eritrea",
        "Falkland_Islands",
        "Faroe_Islands",
        "Fiji",
        "Finland",
        "France",
        "French_Guiana",
        "Gabon",
        "Gambia",
        "Georgia",
        "Germany",
        "Great_Britain",
        "Greece",
        "Greenland",
        "Grenada",
        "Guatemala",
        "Guinea_Bissau",
        "Guyana",
        "Haiti",
        "Honduras",
        "Hong_Kong",
        "Iceland",
        "Ireland",
        "Israel",
        "Ivory_Coast",
        "Jamaica",
        "Jordan",
        "Kazakhstan",
        "Kiribati",
        "Kosovo",
        "Kuwait",
        "Kyrgyzstan",
        "Laos",
        "Lebanon",
        "Lesotho",
        "Liberia",
        "Libya",
        "Liechtenstein",
        "Luxembourg",
        "Macedonia",
        "Malawi",
        "Maldives",
        "Mali",
        "Malta",
        "Marshall_Islands",
        "Mauritania",
        "Mauritius",
        "Mexico",
        "Micronesia",
        "Moldova",
        "Monaco",
        "Mongolia",
        "Montenegro",
        "Morocco",
        "Mozambique",
        "Myanmar",
        "Namibia",
        "Nauru",
        "Nepal",
        "New_Caledonia",
        "New_Zealand",
        "Nicaragua",
        "North_Korea",
        "North_Macedonia",
        "Northern_Cyprus",
        "Norway",
        "Oman",
        "Palau",
        "Palestine",
        "Panama",
        "Papua_New_Guinea",
        "Paraguay",
        "Peru",
        "Puerto_Rico",
        "Qatar",
        "Republic_of_the_Congo",
        "Saint Vincent and the Grenadines",
        "Saint_Kitts_and_Nevis",
        "Saint_Lucia",
        "Saint_Vincent_and_the_Grenadines",
        "Samoa",
        "San Marino",
        "San_Marino",
        "Sao_Tome_and_Principe",
        "Senegal",
        "Seychelles",
        "Singapore",
        "Slovakia",
        "Slovenia",
        "Solomon_Islands",
        "Somaliland",
        "Sri Lanka",
        "Sri_Lanka",
        "State_of_Palestine",
        "Suriname",
        "Svalbard",
        "Swaziland",
        "Sweden",
        "Switzerland",
        "Syria",
        "Taiwan",
        "Tajikistan",
        "Thailand",
        "The_Bahamas",
        "The_Gambia",
        "Timor_Leste",
        "Tonga",
        "Trinidad_and_Tobago",
        "Tunisia",
        "Turkmenistan",
        "Tuvalu",
        "United_Kingdom",
        "United_States",
        "Uruguay",
        "Uzbekistan",
        "Vanuatu",
        "Vatican_City",
        "Venezuela",
        "Western_Sahara",
        "Yemen",
        "Zimbabwe"
      ]
    },
    "#cc0000": {
      "label": "Tier 5: Declining / Negative Growth (<0%)",
      "paths": [
        "Belarus",
        "Bulgaria",
        "Croatia",
        "Estonia",
        "Greece",
        "Hungary",
        "Italy",
        "Japan",
        "Latvia",
        "Lithuania",
        "Poland",
        "Portugal",
        "Romania",
        "Russia",
        "Serbia",
        "Argentina",
        "Chile",
        "South_Africa",
        "South_Korea",
        "Spain",
        "Taiwan",
        "Ukraine"
      ]
    }
  },
  "title": "",
  "hidden": [],
  "background": "#ffffff",
  "borders": "#000",
  "legendFont": "Century Gothic",
  "legendFontColor": "#000",
  "legendBorderColor": "#00000000",
  "legendBgColor": "#00000000",
  "legendWidth": 150,
  "legendBoxShape": "square",
  "legendTitleMode": "attached",
  "areBordersShown": true,
  "defaultColor": "#d1dbdd",
  "labelsColor": "#6a0707",
  "labelsFont": "Arial",
  "strokeWidth": "medium",
  "areLabelsShown": false,
  "uncoloredScriptColor": "#ffff33",
  "zoomLevel": "1.00",
  "zoomX": "0.00",
  "zoomY": "0.00",
  "v6": true,
  "mapTitleScale": 1,
  "page": "world",
  "legendPosition": "bottom_left",
  "legendSize": "medium",
  "scalingPatterns": true,
  "legendRowsSameColor": true,
  "legendColumnCount": 1
}
 

=== THE BHARAT STATS COLOR VAULT ===
    Do not use rigid palettes. Instead, dynamically build your own color scheme for each map by selecting hex codes from the vaults below.

    VAULT 1: POSITIVE / HIGH-VALUE (Use for Growth, Wealth, Top Ranks)
    - "#00FF66" (Neon Spring Green)
    - "#00B359" (Rich Bold Green)
    - "#00E5FF" (Vibrant Cyan)
    - "#1A73E8" (Professional Royal Blue)

    VAULT 2: NEUTRAL / MID-VALUE (Use for Average, Transition, Stable)
    - "#FFEA00" (Cyber Yellow)
    - "#FFC000" (Pure Bold Gold)
    - "#FF9900" (Vibrant Orange)
    - "#F0B429" (Golden Amber)

    VAULT 3: NEGATIVE / LOW-VALUE (Use for Decline, Poverty, Bottom Ranks)
    - "#FF004D" (Electric Crimson)
    - "#D91414" (Deep Crimson Red)
    - "#8B0000" (Dark Blood Red)
    - "#9D00FF" (Deep Neon Purple - Extreme Outlier)

    VAULT 4: HIGHLIGHTS & DIVERSITY (Use for distinct categories / Continents)
    - "#B500FF" (Neon Purple)
    - "#FF69B4" (Hot Pink)
    - "#FFFFFF" (Pure White)
    - "#00FA9A" (Medium Spring Green)

    BASE CONFIGURATION:
    - Background: "#1A1A1A" (Warm Charcoal)
    - Borders: "#000000" (Pitch Black)
    - Unclassified/No Data: "#333333" (Stealth Grey)

    === COLOR SELECTION FORMULAS ===
    1. FOR RANKED DATA (Sequential): You MUST build a logical psychological flow. Pick 1-2 colors from Vault 1, 1 color from Vault 2, and 1-2 colors from Vault 3. (Example Flow: Green -> Gold -> Crimson).
    2. FOR CATEGORICAL DATA (Distinct Groups): Pick highly contrasting colors across all 4 vaults to ensure no two adjacent countries look identical.
    3. NEVER invent colors. Only use the exact hex codes provided in these vaults. 
"""

# ==========================================
# 6. DATA GENERATION PIPELINE
# ==========================================
def fetch_D1(topic):
    import time
    # 💡 Cache Buster: Har baar naya time ID jayega taaki AI data repeat na kare
    unique_run_id = time.time()
    user_prompt = f"Topic: {topic}\n[System Run ID: {unique_run_id} - INSTRUCTION: Generate a fresh grouping with different tier titles, unique perspectives, and distinct color choices from previous runs.]\n\nCRITICAL: Categorize ALL of these countries based on the rules. Do not leave any out:\n{', '.join(MASTER_COUNTRIES)}"
    
    return call_ai(SYSTEM_PROMPT, user_prompt)

def create_skeleton_and_filter(d1_data):
    colored = []
    skeleton = {}
    if "groups" in d1_data:
        for hex_color, group in d1_data["groups"].items():
            colored.extend(group.get("paths", []))
            skeleton[hex_color] = {"label": group.get("label", "Group"), "paths": []}
    colored_clean = [clean_name(c) for c in colored]
    missing = [c for c in MASTER_COUNTRIES if clean_name(c) not in colored_clean]
    return missing, skeleton

def fetch_D2(topic, missing_list, skeleton):
    user_prompt = f"""Topic: {topic}
Your previous run missed exactly {len(missing_list)} countries.
Below is the EXACT JSON structure (Colors and Titles) you created. 

YOUR JOB:
1. ONLY categorize the MISSING COUNTRIES listed below.
2. Place them into the correct "paths" arrays inside the JSON structure provided below.
3. DO NOT change the hex colors or the labels. 

MISSING COUNTRIES: {", ".join(missing_list)}
JSON SKELETON TO FILL:
{json.dumps({"groups": skeleton}, indent=2)}
"""
    return call_ai(SYSTEM_PROMPT, user_prompt)

def grand_merge_and_fallback(d1, d2):
    if d1 is None: d1 = {}
    if "groups" not in d1: d1["groups"] = {}

    if d2 and "groups" in d2:
        for hex_color, group in d2["groups"].items():
            if hex_color in d1["groups"]:
                d1["groups"][hex_color]["paths"].extend(group.get("paths", []))
                d1["groups"][hex_color]["paths"] = list(set(d1["groups"][hex_color]["paths"]))
            else:
                d1["groups"][hex_color] = group 
    
    final_colored = []
    for group in d1["groups"].values():
        final_colored.extend(group.get("paths", []))
        
    absolute_missing = [c for c in MASTER_COUNTRIES if clean_name(c) not in [clean_name(x) for x in final_colored]]
    
    if absolute_missing:
        if "#333333" not in d1["groups"]:
            d1["groups"]["#333333"] = {"label": "Unclassified / No Data", "paths": []}
        d1["groups"]["#333333"]["paths"].extend(absolute_missing)
        d1["groups"]["#333333"]["paths"] = list(set(d1["groups"]["#333333"]["paths"]))

    config = {
        "title": "", "hidden": [], "background": "#1A1A1A", "borders": "#000000",
        "legendFont": "Century Gothic", "legendFontColor": "#FFFFFF",
        "legendBorderColor": "#00000000", "legendBgColor": "#1A1A1A",
        "legendWidth": 150, "legendBoxShape": "square", "legendTitleMode": "attached",
        "areBordersShown": True, "defaultColor": "#333333", "labelsColor": "#6a0707",
        "labelsFont": "Arial", "strokeWidth": "medium", "areLabelsShown": False,
        "uncoloredScriptColor": "#ffff33", "zoomLevel": "1.00", "zoomX": "0.00",
        "zoomY": "0.00", "v6": True, "mapTitleScale": 1, "page": "world",
        "legendPosition": "bottom_left", "legendSize": "medium", "scalingPatterns": True,
        "legendRowsSameColor": True, "legendColumnCount": 1
    }
    return {**d1, **config}


# ==========================================
# 7. STREAMLIT UI 
# ==========================================
st.set_page_config(page_title="Bharat Stats Map Generator", layout="centered")

st.title("🌍 Bharat Statistics - AI Map Generator V2")
st.write("Step 1: AI Data Generation (D1+D2) ➡️ Step 2: Draw Map")

if "map_data" not in st.session_state: st.session_state.map_data = None
if "api_info" not in st.session_state: st.session_state.api_info = None

topic = st.text_input("Enter Topic (e.g., 'Countries by Population Growth', 'BRICS vs G7')")

if st.button("🧠 Step 1: Generate AI Data (D1 + D2)"):
    if not topic:
        st.warning("Bhai, pehle koi topic toh daalo!")
    else:
        try:
            st.session_state.map_data = None
            
            with st.spinner("📥 Phase 1 (D1): Fetching primary data..."):
                d1_data, api1 = fetch_D1(topic)
                
            missing_list, skeleton = create_skeleton_and_filter(d1_data)
            
            d2_data, api2 = None, "Skipped"
            if missing_list:
                with st.spinner(f"🕵️‍♂️ Phase 2 (D2): AI missed {len(missing_list)} countries. Running Rescue Mission..."):
                    try:
                        d2_data, api2 = fetch_D2(topic, missing_list, skeleton)
                    except Exception:
                        pass 
            
            with st.spinner("⚙️ Phase 3: Merging data and applying Fallbacks..."):
                final_json = grand_merge_and_fallback(d1_data, d2_data)
                
            st.session_state.map_data = final_json
            st.session_state.api_info = f"D1: {api1} | D2: {api2}"
            st.rerun() 
            
        except Exception as e:
            st.error(f"Data Generation Failed: {e}")

if st.session_state.map_data:
    st.success(f"✅ Data Generation 100% Complete!\n**APIs Used:** {st.session_state.api_info}")
    
    with st.expander("👀 Check Final Merged JSON", expanded=False):
        st.json(st.session_state.map_data)

    st.markdown("---")
    
    if st.button("🎨 Step 2: Draw Map on MapChart"):
        try:
            with st.spinner("🎨 Sending 100% complete data to MapChart (Takes 15-20 sec)..."):
                response = requests.post(MAP_API_URL, json=st.session_state.map_data)
                
            if response.status_code == 200:
                st.balloons()
                st.image(response.content, caption=st.session_state.map_data.get("title", topic), use_container_width=True)
                
                st.download_button(
                    label="📥 Download HD Map",
                    data=response.content,
                    file_name=f"{topic.replace(' ', '_')}.png",
                    mime="image/png"
                )
            else:
                st.error(f"Map API Error: {response.text}")
                
        except Exception as e:
            st.error(f"Something went wrong while drawing: {e}")
            
    if st.button("🔄 Clear Data & Start New Topic"):
        st.session_state.map_data = None
        st.session_state.api_info = None
        st.rerun()