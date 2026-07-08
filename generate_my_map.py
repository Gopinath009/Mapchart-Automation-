import requests
import json

# Yeh wahi groups data hai jo aapne provide kiya hai
payload = {
    "title": "",
    "groups": {
        "#004d00": {
            "label": "Tier 1: Ultra-Wealthy Nations (GDP per capita PPP >$70,000)",
            "paths": ["Brunei", "Denmark", "Hong Kong", "Hong_Kong", "Ireland", "Luxembourg", "Norway", "Qatar", "San Marino", "San_Marino", "Singapore", "Svalbard", "Switzerland", "UAE", "USA", "United Arab Emirates", "United States", "United_Arab_Emirates", "United_States"]
        },
        "#3CB371": {
            "label": "Tier 2: High-Income Economies (GDP per capita PPP $40,000 - $70,000)",
            "paths": ["Andorra", "Australia", "Austria", "Bahamas", "Bahrain", "Belgium", "Canada", "Cyprus", "Czech Republic", "Czechia", "Czech_Republic", "Estonia", "Falkland Islands", "Falkland_Islands", "Faroe Islands", "Faroe_Islands", "Finland", "France", "Germany", "Great_Britain", "Greenland", "Iceland", "Israel", "Italy", "Japan", "Kuwait", "Liechtenstein", "Malta", "Monaco", "Netherlands", "New Caledonia", "New Zealand", "New_Caledonia", "New_Zealand", "Puerto Rico", "Puerto_Rico", "Saudi Arabia", "Saudi_Arabia", "Slovenia", "South Korea", "South_Korea", "Spain", "Sweden", "Taiwan", "The Bahamas", "The_Bahamas", "UK", "United Kingdom", "United_Kingdom"]
        },
        "#ffff66": {
            "label": "Tier 3: Upper-Middle Income (GDP per capita PPP $15,000 - $40,000)",
            "paths": ["Argentina", "Azerbaijan", "Belarus", "Botswana", "Brazil", "Bulgaria", "Chile", "China", "Colombia", "Costa Rica", "Costa_Rica", "Croatia", "Dominican Republic", "Dominican_Republic", "French Guiana", "French_Guiana", "Gabon", "Greece", "Hungary", "Kazakhstan", "Macedonia", "Malaysia", "Maldives", "Mauritius", "Mexico", "Montenegro", "North Macedonia", "North_Macedonia", "Panama", "Poland", "Portugal", "Romania", "Russia", "Serbia", "Slovakia", "Thailand", "Turkey", "Turkiye", "Türkiye", "Uruguay"]
        },
        "#ff9933": {
            "label": "Tier 4: Lower-Middle Income (GDP per capita PPP $4,000 - $15,000)",
            "paths": ["Algeria", "Angola", "Armenia", "Bangladesh", "Belize", "Bhutan", "Bolivia", "Cape Verde", "Cape_Verde", "Cuba", "Ecuador", "Egypt", "El Salvador", "El_Salvador", "Equatorial Guinea", "Equatorial_Guinea", "Fiji", "Georgia", "Guatemala", "Honduras", "India", "Indonesia", "Iran", "Iraq", "Jamaica", "Jordan", "Kiribati", "Lebanon", "Marshall Islands", "Marshall_Islands", "Micronesia", "Mongolia", "Morocco", "Nauru", "Nicaragua", "Palau", "Palestine", "Paraguay", "Peru", "Philippines", "Samoa", "South Africa", "South_Africa", "Sri Lanka", "Sri_Lanka", "State_of_Palestine", "Suriname", "Syria", "Tonga", "Tunisia", "Tuvalu", "Ukraine", "Uzbekistan", "Vanuatu", "Vietnam"]
        },
        "#cc0000": {
            "label": "Tier 5: Lowest-Income Nations (GDP per capita PPP <$4,000)",
            "paths": ["Afghanistan", "Albania", "Antarctica", "Barbados", "Benin", "Bosnia", "Bosnia and Herzegovina", "Bosnia_and_Herzegovina", "Burkina Faso", "Burkina_Faso", "Burundi", "CAR", "Cambodia", "Cameroon", "Central African Republic", "Central_African_Republic", "Chad", "Comoros", "Congo", "Cote_d_Ivoire", "Côte d'Ivoire", "DR Congo", "DR_Congo", "Democratic Republic of the Congo", "Democratic_Republic_of_the_Congo", "Djibouti", "Dominica", "East Timor", "East_Timor", "Eritrea", "Eswatini", "Ethiopia", "Gambia", "Ghana", "Grenada", "Guinea", "Guinea-Bissau", "Guinea_Bissau", "Guyana", "Haiti", "Ivory Coast", "Ivory_Coast", "Kenya", "Kosovo", "Kyrgyzstan", "Laos", "Latvia", "Lesotho", "Liberia", "Libya", "Lithuania", "Madagascar", "Malawi", "Mali", "Mauritania", "Moldova", "Mozambique", "Myanmar", "Namibia", "Nepal", "Niger", "Nigeria", "North Korea", "North_Korea", "Northern Cyprus", "Northern_Cyprus", "Oman", "Pakistan", "Papua New Guinea", "Papua_New_Guinea", "Republic of the Congo", "Republic_of_the_Congo", "Rwanda", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Saint_Kitts_and_Nevis", "Saint_Lucia", "Saint_Vincent_and_the_Grenadines", "Sao Tome and Principe", "Sao_Tome_and_Principe", "Senegal", "Seychelles", "Sierra Leone", "Sierra_Leone", "Solomon Islands", "Solomon_Islands", "Somalia", "Somaliland", "South Sudan", "South_Sudan", "Sudan", "Swaziland", "Tajikistan", "Tanzania", "The Gambia", "The_Gambia", "Timor_Leste", "Togo", "Trinidad and Tobago", "Trinidad_and_Tobago", "Turkmenistan", "Uganda", "Vatican City", "Vatican_City", "Yemen", "Zambia", "Zimbabwe"]
        }
    }
}

# API endpoint jahan FastAPI server chal raha hai
url = "http://127.0.0.1:8000/generate-map"

print("🔄 Sending data to Map Generator API...")

try:
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        # Final image ko save karna
        output_filename = "GDP_Tier_Map.png"
        with open(output_filename, "wb") as f:
            f.write(response.content)
        print(f"✅ Success! Map saved as '{output_filename}'.")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"⚠️ Connection Error: Please make sure your FastAPI server is running. Detail: {e}")