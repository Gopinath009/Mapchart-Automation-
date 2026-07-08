import streamlit as st
import requests
import json
import re
from openai import OpenAI

# ==========================================
# 1. API Keys & Endpoints
# ==========================================
CEREBRAS_API_KEY = "csk-meknnrxy4wphpf5d5vdp5rjf2krw8mw8neyh3tjpvhvy6h44"  
LLM7_API_KEY = "V1lPFknizz71+bC82F+vsWUbyIG3i1PSe/CyI9lOplg6af0H9//bqiot8EJjSVkqDm0xqFY4/sq2cYPAPQTZPELqmrR460YgW9BN26YOuQlNuRSASQc6zSltqKcbyNtzn2cEnnvtmnFFJjCWh+kAqqzN7pjh 21:6 till 11 pm"          

MAP_API_URL = "http://127.0.0.1:8000/generate-map"

primary_client = OpenAI(
    api_key=CEREBRAS_API_KEY,
    base_url="https://api.cerebras.ai/v1" 
)

secondary_client = OpenAI(
    api_key=LLM7_API_KEY,
)

# ==========================================
# 2. THE MAGIC AUTO-CORRECTOR (New Fix)
# ==========================================
def extract_and_clean_json(raw_text):
    """AI ki saari formatting galtiyon ko Python se zabardasti theek karna"""
    # 1. Pehle sirf { } ke andar ka data nikalna
    match = re.search(r'\{.*\}', raw_text, re.DOTALL)
    if match:
        raw_text = match.group(0)
        
    # 2. AI ke gande numbers (0: "IN") ko delete karke sirf ("IN") chhodna
    raw_text = re.sub(r'\d+\s*:\s*(?=")', '', raw_text)
    
    # 3. Agar AI lines ke beech comma lagana bhool jaye, toh wo add karna
    # Jaise "title": "abc" "groups": {...} ko "title": "abc", "groups": {...} banana
    raw_text = re.sub(r'"\s*\n\s*"', '",\n"', raw_text)
    raw_text = re.sub(r'\}\s*\n\s*"', '},\n"', raw_text)
    raw_text = re.sub(r'\]\s*\n\s*"', '],\n"', raw_text)

    try:
        return json.loads(raw_text)
    except Exception as e:
        raise Exception(f"AI ka output itna kharab tha ki Auto-Correct bhi fail ho gaya! Raw: {raw_text}")

# ==========================================
# 3. The AI Brain
# ==========================================
def get_map_data_from_ai(topic):
    system_prompt = """
    You are an expert data geographer for 'Bharat Statistics'.
    Your ONLY job is to output a valid JSON object for MapChart.net.
    CRITICAL: Do NOT output any markdown, conversational text, or array indices (like 0: "India").
    
=== SMART LEGENDS & 100% DATA ACCURACY ===
    1. FACTUAL RIGOR: Your categorization MUST be 100% accurate, fact-based, and heavily researched. Do not guess or hallucinate data. If reliable data for a country is missing, you must place it in the "#333333" (Unclassified/No Data) group.
    2. EDITORIAL-GRADE LABELS: Legend titles must look like they were written by a top-tier data journalist (e.g., Bloomberg, Economist). They must be punchy, highly professional, and instantly readable (strictly under 3-5 words).
    3. SMART ABBREVIATIONS: Always use symbols (%, $, >, <, +) and standard abbreviations (B, M, GDP, YoY) to save space and look sharp. (Example: Use "> $70K GDP" instead of "Countries with GDP above seventy thousand").
    4. NO GENERIC TITLES: Never use lazy labels like "High Level" or "Group A". Use context-heavy, impactful labels like "Hyper-Growth (>5%)", "Tier 1: Tech Giants", or "Severe Decline".

    === EXACT EXAMPLE TEMPLATE (COPY THIS STRUCTURE) ===
      topic= Richest vs Poorest Countries Side by Side
    {
  "groups": {
    "#004d00": {
      "label": "Tier 1: Ultra-Wealthy Nations (GDP per capita PPP >$70,000)",
      "paths": [
        "Brunei",
        "Denmark",
        "Hong Kong",
        "Hong_Kong",
        "Ireland",
        "Luxembourg",
        "Norway",
        "Qatar",
        "San Marino",
        "San_Marino",
        "Singapore",
        "Svalbard",
        "Switzerland",
        "UAE",
        "USA",
        "United Arab Emirates",
        "United States",
        "United_Arab_Emirates",
        "United_States"
      ]
    },
    "#3CB371": {
      "label": "Tier 2: High-Income Economies (GDP per capita PPP $40,000 - $70,000)",
      "paths": [
        "Andorra",
        "Australia",
        "Austria",
        "Bahamas",
        "Bahrain",
        "Belgium",
        "Canada",
        "Cyprus",
        "Czech Republic",
        "Czechia",
        "Czech_Republic",
        "Estonia",
        "Falkland Islands",
        "Falkland_Islands",
        "Faroe Islands",
        "Faroe_Islands",
        "Finland",
        "France",
        "Germany",
        "Great_Britain",
        "Greenland",
        "Iceland",
        "Israel",
        "Italy",
        "Japan",
        "Kuwait",
        "Liechtenstein",
        "Malta",
        "Monaco",
        "Netherlands",
        "New Caledonia",
        "New Zealand",
        "New_Caledonia",
        "New_Zealand",
        "Puerto Rico",
        "Puerto_Rico",
        "Saudi Arabia",
        "Saudi_Arabia",
        "Slovenia",
        "South Korea",
        "South_Korea",
        "Spain",
        "Sweden",
        "Taiwan",
        "The Bahamas",
        "The_Bahamas",
        "UK",
        "United Kingdom",
        "United_Kingdom"
        "Venezuela",
      ]
    },
    "#ffff66": {
      "label": "Tier 3: Upper-Middle Income (GDP per capita PPP $15,000 - $40,000)",
      "paths": [
        "Argentina",
        "Azerbaijan",
        "Belarus",
        "Botswana",
        "Brazil",
        "Bulgaria",
        "Chile",
        "China",
        "Colombia",
        "Costa Rica",
        "Costa_Rica",
        "Croatia",
        "Dominican Republic",
        "Dominican_Republic",
        "French Guiana",
        "French_Guiana",
        "Gabon",
        "Greece",
        "Hungary",
        "Kazakhstan",
        "Macedonia",
        "Malaysia",
        "Maldives",
        "Mauritius",
        "Mexico",
        "Montenegro",
        "North Macedonia",
        "North_Macedonia",
        "Panama",
        "Poland",
        "Portugal",
        "Romania",
        "Russia",
        "Serbia",
        "Slovakia",
        "Thailand",
        "Turkey",
        "Turkiye",
        "Türkiye",
        "Uruguay"

      ]
    },
    "#ff9933": {
      "label": "Tier 4: Lower-Middle Income (GDP per capita PPP $4,000 - $15,000)",
      "paths": [
        "Algeria",
        "Angola",
        "Armenia",
        "Bangladesh",
        "Belize",
        "Bhutan",
        "Bolivia",
        "Cape Verde",
        "Cape_Verde",
        "Cuba",
        "Ecuador",
        "Egypt",
        "El Salvador",
        "El_Salvador",
        "Equatorial Guinea",
        "Equatorial_Guinea",
        "Fiji",
        "Georgia",
        "Guatemala",
        "Honduras",
        "India",
        "Indonesia",
        "Iran",
        "Iraq",
        "Jamaica",
        "Jordan",
        "Kiribati",
        "Lebanon",
        "Marshall Islands",
        "Marshall_Islands",
        "Micronesia",
        "Mongolia",
        "Morocco",
        "Nauru",
        "Nicaragua",
        "Palau",
        "Palestine",
        "Paraguay",
        "Peru",
        "Philippines",
        "Samoa",
        "South Africa",
        "South_Africa",
        "Sri Lanka",
        "Sri_Lanka",
        "State_of_Palestine",
        "Suriname",
        "Syria",
        "Tonga",
        "Tunisia",
        "Tuvalu",
        "Ukraine",
        "Uzbekistan",
        "Vanuatu",
        "Vietnam"
      ]
    },
    "#cc0000": {
      "label": "Tier 5: Lowest-Income Nations (GDP per capita PPP <$4,000)",
      "paths": [
        "Afghanistan",
        "Albania",
        "Antarctica",
        "Barbados",
        "Benin",
        "Bosnia",
        "Bosnia and Herzegovina",
        "Bosnia_and_Herzegovina",
        "Burkina Faso",
        "Burkina_Faso",
        "Burundi",
        "CAR",
        "Cambodia",
        "Cameroon",
        "Central African Republic",
        "Central_African_Republic",
        "Chad",
        "Comoros",
        "Congo",
        "Cote_d_Ivoire",
        "Côte d'Ivoire",
        "DR Congo",
        "DR_Congo",
        "Democratic Republic of the Congo",
        "Democratic_Republic_of_the_Congo",
        "Djibouti",
        "Dominica",
        "East Timor",
        "East_Timor",
        "Eritrea",
        "Eswatini",
        "Ethiopia",
        "Gambia",
        "Ghana",
        "Grenada",
        "Guinea",
        "Guinea-Bissau",
        "Guinea_Bissau",
        "Guyana",
        "Haiti",
        "Ivory Coast",
        "Ivory_Coast",
        "Kenya",
        "Kosovo",
        "Kyrgyzstan",
        "Laos",
        "Latvia",
        "Lesotho",
        "Liberia",
        "Libya",
        "Lithuania",
        "Madagascar",
        "Malawi",
        "Mali",
        "Mauritania",
        "Moldova",
        "Mozambique",
        "Myanmar",
        "Namibia",
        "Nepal",
        "Niger",
        "Nigeria",
        "North Korea",
        "North_Korea",
        "Northern Cyprus",
        "Northern_Cyprus",
        "Oman",
        "Pakistan",
        "Papua New Guinea",
        "Papua_New_Guinea",
        "Republic of the Congo",
        "Republic_of_the_Congo",
        "Rwanda",
        "Saint Kitts and Nevis",
        "Saint Lucia",
        "Saint Vincent and the Grenadines",
        "Saint_Kitts_and_Nevis",
        "Saint_Lucia",
        "Saint_Vincent_and_the_Grenadines",
        "Sao Tome and Principe",
        "Sao_Tome_and_Principe",
        "Senegal",
        "Seychelles",
        "Sierra Leone",
        "Sierra_Leone",
        "Solomon Islands",
        "Solomon_Islands",
        "Somalia",
        "Somaliland",
        "South Sudan",
        "South_Sudan",
        "Sudan",
        "Swaziland",
        "Tajikistan",
        "Tanzania",
        "The Gambia",
        "The_Gambia",
        "Timor_Leste",
        "Togo",
        "Trinidad and Tobago",
        "Trinidad_and_Tobago",
        "Turkmenistan",
        "Türkiye",
        "Uganda",
        "Vatican City",
        "Vatican_City",
        "Yemen",
        "Zambia",
        "Zimbabwe"
        "Western_Sahara",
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
  "mapVersion": null,
  "usaStatesShown": false,
  "canadaStatesShown": false,
  "splitUK": false,
  "legendPosition": "bottom_left",
  "legendSize": "medium",
  "legendTranslateX": "0.00",
  "legendStatus": "show",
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
    3. NEVER invent colors. Only use the exact hex codes provided in these vaults. """
    
    
    
    try:
        print("🚀 Trying Primary API (Cerebras)...")
        response = primary_client.chat.completions.create(
            model="gpt-oss-120b", 
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Topic: {topic}"}
            ],
            temperature=0.2
        )
        raw_text = response.choices[0].message.content
        return extract_and_clean_json(raw_text), "Cerebras (Primary)"
        
    except Exception as e1:
        print(f"⚠️ Primary API Failed: {e1}")
        print("🔄 Switching to Secondary API (LLM7)...")
        
        try:
            response = secondary_client.chat.completions.create(
                model="default", 
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Topic: {topic}"}
                ],
                temperature=0.2
            )
            raw_text = response.choices[0].message.content
            return extract_and_clean_json(raw_text), "LLM7 (Secondary)"
            
        except Exception as e2:
            raise Exception(f"Dono APIs down hain! Error: {e2}")

# ==========================================
# 4. Streamlit UI
# ==========================================
st.set_page_config(page_title="Bharat Stats Map Generator", layout="centered")

st.title("🌍 Bharat Statistics - AI Map Generator")
st.write("Bas topic daalo, aur AI (Cerebras + LLM7) khud data nikal kar map draw karega!")

topic = st.text_input("Enter Topic (e.g., 'Countries by Population Growth', 'BRICS vs G7')")

if st.button("🚀 Generate Map"):
    if not topic:
        st.warning("Bhai, pehle koi topic toh daalo!")
    else:
        try:
            with st.spinner("🧠 AI is researching and assigning colors..."):
                map_json, used_api = get_map_data_from_ai(topic)
            
            st.success(f"✅ AI Data Generated successfully using **{used_api}** API!")
            with st.expander("Show Cleaned JSON Sent to MapChart"):
                st.json(map_json) 
                
            with st.spinner("🎨 Drawing the high-res map via Playwright (Takes 15-20 seconds)..."):
                response = requests.post(MAP_API_URL, json=map_json)
                
            if response.status_code == 200:
                st.balloons()
                # 🚨 STREAMLIT WARNING FIX: use_column_width ki jagah use_container_width
                st.image(response.content, caption=map_json["title"], use_container_width=True)
                
                st.download_button(
                    label="📥 Download HD Map",
                    data=response.content,
                    file_name=f"{topic.replace(' ', '_')}.png",
                    mime="image/png"
                )
            else:
                st.error(f"API Error: {response.text}")
                
        except Exception as e:
            st.error(f"Something went wrong: {e}")
