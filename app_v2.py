import streamlit as st
import requests
import json
import re
from openai import OpenAI

# ==========================================
# 1. API Keys & Endpoints
# ==========================================
CEREBRAS_API_KEY = "csk-meknnrxy4wphpf5d5vdp5rjf2krw8mw8neyh3tjpvhvy6h44"  
LLM7_API_KEY = "V1lPFknizz71+bC82F+vsWUbyIG3i1PSe/CyI9lOplg6af0H9//bqiot8EJjSVkqDm0xqFY4/sq2cYPAPQTZPELqmrR460YgW9BN26YOuQlNuRSASQc6zSltqKcbyNtzn2cEnnvtmnFFJjCWh+kAqqzN7pjh"          

MAP_API_URL = "http://127.0.0.1:8000/generate-map"

# ==========================================
# 2. API CLIENT SETUP
# ==========================================
primary_client = OpenAI(api_key=CEREBRAS_API_KEY, base_url="https://api.cerebras.ai/v1")
secondary_client = OpenAI(api_key=LLM7_API_KEY)

PROVIDERS = [
    {"name": "Cerebras", "client": primary_client, "model": "gpt-oss-120b"}, 
    {"name": "LLM7", "client": secondary_client, "model": "default"}
]

MASTER_COUNTRIES = [c.strip() for c in "Afghanistan, Albania, Algeria, Andorra, Angola, Antigua_and_Barbuda, Argentina, Armenia, Australia, Austria, Azerbaijan, Bahamas, Bahrain, Bangladesh, Barbados, Belarus, Belgium, Belize, Benin, Bhutan, Bolivia, Bosnia_and_Herzegovina, Botswana, Brazil, Brunei, Bulgaria, Burkina_Faso, Burundi, Cambodia, Cameroon, Canada, Cape_Verde, Central_African_Republic, Chad, Chile, China, Colombia, Comoros, Republic_of_the_Congo, Costa_Rica, Croatia, Cuba, Cyprus, Czech_Republic, Democratic_Republic_of_the_Congo, Denmark, Djibouti, Dominica, Dominican_Republic, Timor_Leste, Ecuador, Egypt, El_Salvador, Equatorial_Guinea, Eritrea, Estonia, Eswatini, Ethiopia, Fiji, Finland, France, Gabon, Gambia, Georgia, Germany, Ghana, Greece, Greenland, Grenada, Guatemala, Guinea, Guinea_Bissau, Guyana, Haiti, Honduras, Hungary, Iceland, India, Indonesia, Iran, Iraq, Ireland, Israel, Italy, Ivory_Coast, Jamaica, Japan, Jordan, Kazakhstan, Kenya, Kiribati, Kosovo, Kuwait, Kyrgyzstan, Laos, Latvia, Lebanon, Lesotho, Liberia, Libya, Liechtenstein, Lithuania, Luxembourg, Madagascar, Malawi, Malaysia, Maldives, Mali, Malta, Marshall_Islands, Mauritania, Mauritius, Mexico, Micronesia, Moldova, Monaco, Mongolia, Montenegro, Morocco, Mozambique, Myanmar, Namibia, Nauru, Nepal, Netherlands, New_Caledonia, New_Zealand, Nicaragua, Niger, Nigeria, North_Korea, North_Macedonia, Norway, Oman, Pakistan, Palau, Palestine, Panama, Papua_New_Guinea, Paraguay, Peru, Philippines, Poland, Portugal, Puerto_Rico, Qatar, Romania, Russia, Rwanda, Saint_Kitts_and_Nevis, Saint_Lucia, Saint_Vincent_and_the_Grenadines, Samoa, San_Marino, Sao_Tome_and_Principe, Saudi_Arabia, Senegal, Serbia, Seychelles, Sierra_Leone, Singapore, Slovakia, Slovenia, Solomon_Islands, Somalia, South_Africa, South_Korea, South_Sudan, Spain, Sri_Lanka, Sudan, Suriname, Svalbard, Sweden, Switzerland, Syria, Taiwan, Tajikistan, Tanzania, Thailand, Togo, Tonga, Trinidad_and_Tobago, Tunisia, Türkiye, Turkmenistan, Tuvalu, Uganda, Ukraine, United_Arab_Emirates, United_Kingdom, United_States, Uruguay, Uzbekistan, Vanuatu, Vatican_City, Venezuela, Vietnam, Western_Sahara, Yemen, Zambia, Zimbabwe".split(",")]

def clean_name(n): return n.replace("_", " ").lower().strip()

# ==========================================
# 3. MAGIC AUTO-CORRECTOR
# ==========================================
def extract_and_clean_json(raw_text):
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()
    start_idx = raw_text.find('{')
    if start_idx != -1: raw_text = raw_text[start_idx:]
        
    raw_text = re.sub(r'\d+\s*:\s*(?=")', '', raw_text)
    raw_text = re.sub(r'"\s*\n\s*"', '",\n"', raw_text)
    raw_text = re.sub(r'\}\s*\n\s*"', '},\n"', raw_text)
    raw_text = re.sub(r'\]\s*\n\s*"', '],\n"', raw_text)
    if raw_text.count('"') % 2 != 0: raw_text += '"'

    ai_data = None
    for suffix in ["", "}", "}}", "]}}", "} } }"]:
        try:
            ai_data = json.loads(raw_text + suffix)
            break  
        except json.JSONDecodeError: continue

    if ai_data is None: raise Exception("AI format fix fail!")

    if "groups" in ai_data:
        if isinstance(ai_data["groups"], list):
            fixed_groups = {}
            for item in ai_data["groups"]:
                color = item.get("color", item.get("hex", "#333333"))
                label = item.get("name", item.get("label", "Group"))
                paths = item.get("items", item.get("paths", []))
                fixed_groups[color] = {"label": label, "paths": paths}
            ai_data["groups"] = fixed_groups

        for hex_color, group in ai_data["groups"].items():
            if "paths" in group:
                group["paths"] = [str(c).strip().replace(" ", "_") for c in group["paths"]]
    return ai_data

# ==========================================
# 4. THE 4-STEP PIPELINE ENGINE
# ==========================================
def call_ai(system_prompt, user_prompt):
    for provider in PROVIDERS:
        try:
            response = provider['client'].chat.completions.create(
                model=provider['model'], 
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                temperature=0.2, max_tokens=8000
            )
            return extract_and_clean_json(response.choices[0].message.content), provider['name']
        except Exception as e:
            continue
    raise Exception("Saari APIs down hain!")

SYSTEM_PROMPT = """
You are an expert data geographer for 'Bharat Statistics'. Output ONLY valid JSON.
No markdown, no conversation, no array indices.
1. FACTUAL RIGOR: Make highly educated estimates based on regional economy if exact data is missing. DO NOT skip countries.
2. LABELS: Punchy, under 3-5 words, use symbols (%, $, >).
3. FLAT ARRAYS ONLY: paths: ["India", "China"]. 
=== COLOR VAULTS ===
VAULT 1 (High/Best): "#00B359", "#00FF66", "#00E5FF", "#1A73E8"
VAULT 2 (Mid/Avg): "#FFC000", "#FFEA00", "#FF9900"
VAULT 3 (Low/Worst): "#D91414", "#FF004D", "#8B0000"
VAULT 4 (Distinct): "#B500FF", "#FFFFFF", "#FF69B4", "#00FA9A"
"""

# ENGINE 1: Fetch D1
def fetch_D1(topic):
    user_prompt = f"Topic: {topic}\n\nCRITICAL: Categorize ALL of these countries. Do not leave any out:\n{', '.join(MASTER_COUNTRIES)}"
    return call_ai(SYSTEM_PROMPT, user_prompt)

# ENGINE 2: Filter & Skeleton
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

# ENGINE 3: Fetch D2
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

# ENGINE 4: Grand Merge & Fallback
def grand_merge_and_fallback(d1, d2):
    # Merge D2 into D1
    if d2 and "groups" in d2:
        for hex_color, group in d2["groups"].items():
            if hex_color in d1.get("groups", {}):
                d1["groups"][hex_color]["paths"].extend(group.get("paths", []))
                d1["groups"][hex_color]["paths"] = list(set(d1["groups"][hex_color]["paths"]))
    
    # Fallback checking
    final_colored = []
    for group in d1.get("groups", {}).values():
        final_colored.extend(group.get("paths", []))
        
    absolute_missing = [c for c in MASTER_COUNTRIES if clean_name(c) not in [clean_name(x) for x in final_colored]]
    
    if absolute_missing:
        if "#333333" not in d1["groups"]:
            d1["groups"]["#333333"] = {"label": "Unclassified / No Data", "paths": []}
        d1["groups"]["#333333"]["paths"].extend(absolute_missing)
        d1["groups"]["#333333"]["paths"] = list(set(d1["groups"]["#333333"]["paths"]))

    # Add MapChart Config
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
# 5. STREAMLIT UI (2-Step Data Control)
# ==========================================
st.set_page_config(page_title="Bharat Stats Map Generator", layout="centered")
st.title("🌍 Bharat Statistics - AI Map Generator V2")
st.write("Step 1: AI Data Generation (D1+D2) ➡️ Step 2: Draw Map")

if "map_data" not in st.session_state: st.session_state.map_data = None
if "api_info" not in st.session_state: st.session_state.api_info = ""

topic = st.text_input("Enter Topic (e.g., 'Countries by Population Growth')")

if st.button("🧠 Step 1: Generate AI Data (D1 + D2)"):
    if not topic:
        st.warning("Pehle topic toh daalo!")
    else:
        try:
            st.session_state.map_data = None # Reset
            
            with st.spinner("📥 Phase 1 (D1): Fetching primary data..."):
                d1_data, api1 = fetch_D1(topic)
                
            missing_list, skeleton = create_skeleton_and_filter(d1_data)
            
            d2_data, api2 = None, "Skipped"
            if missing_list:
                with st.spinner(f"🕵️‍♂️ Phase 2 (D2): AI missed {len(missing_list)} countries. Running Rescue Mission..."):
                    try:
                        d2_data, api2 = fetch_D2(topic, missing_list, skeleton)
                    except Exception:
                        pass # Ignore D2 fail, let fallback handle it
            
            with st.spinner("⚙️ Phase 3: Merging data and checking Fallbacks..."):
                final_json = grand_merge_and_fallback(d1_data, d2_data)
                
            st.session_state.map_data = final_json
            st.session_state.api_info = f"D1: {api1} | D2: {api2}"
            st.rerun()
            
        except Exception as e:
            st.error(f"Generation Failed: {e}")

if st.session_state.map_data:
    st.success(f"✅ Data Generation 100% Complete!\n**APIs Used:** {st.session_state.api_info}")
    with st.expander("👀 Check Final Merged JSON", expanded=False):
        st.json(st.session_state.map_data)
    st.markdown("---")
    
    if st.button("🎨 Step 2: Draw Map on MapChart"):
        try:
            with st.spinner("🎨 Sending 100% complete data to MapChart..."):
                response = requests.post(MAP_API_URL, json=st.session_state.map_data)
            if response.status_code == 200:
                st.balloons()
                st.image(response.content, use_container_width=True)
                st.download_button(label="📥 Download HD Map", data=response.content, file_name=f"{topic}.png", mime="image/png")
            else:
                st.error(f"Map API Error: {response.text}")
        except Exception as e:
            st.error(f"Drawing failed: {e}")
            
    if st.button("🔄 Clear Data"):
        st.session_state.map_data = None
        st.rerun()