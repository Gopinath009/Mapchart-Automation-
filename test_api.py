import requests

url = "http://127.0.0.1:8000/generate-map"

# AI ka generated dummy data
payload = {
    "title": "Countries Where You Don't Pay Taxes",
    "groups": {
        "#2ecc71": {
            "label": "0% Tax", 
            "paths": ["Saudi_Arabia", "United_Arab_Emirates", "Bahamas", "Qatar", "Kuwait", "Oman"]
        },
        "#e74c3c": {
            "label": "Pays Income Tax", 
            "paths": ["India", "United_States", "Canada", "United_Kingdom", "China"]
        }
    }
}

print("🚀 Sending request to API...")
try:
    response = requests.post(url, json=payload)

    # Agar response successful raha (Status 200), toh image save kar lo
    if response.status_code == 200:
        with open("final_downloaded_map.png", "wb") as f:
            f.write(response.content)
        print("✅ Success! Image perfectly downloaded as 'final_downloaded_map.png'")
    else:
        print(f"❌ Error from Server: {response.text}")
        
except Exception as e:
    print(f"❌ Connection Error: Pura sure karein ki FastAPI server chal raha hai! Detail: {e}")