from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.concurrency import run_in_threadpool 
from pydantic import BaseModel
from playwright.sync_api import sync_playwright
import json
import time

# ==========================================
# FastAPI Application Initialization
# ==========================================
app = FastAPI(title="Map Generator API")

class MapRequest(BaseModel):
    title: str
    groups: dict

# ==========================================
# Core Playwright Bot Automation Function
# ==========================================
def run_bot(mapchart_data, output_filename):
    json_str = json.dumps(mapchart_data)
        
    with sync_playwright() as p:
        print("🚀 Launching Browser in separate thread...")
        browser = p.chromium.launch(headless=False) 
        page = browser.new_page()
        
        print("🌍 Going to MapChart...")
        page.goto("https://www.mapchart.net/world.html", wait_until="domcontentloaded", timeout=60000)
        
        print("🧹 Clearing Welcome Popups...")
        time.sleep(2) 
        page.keyboard.press("Escape")
        page.keyboard.press("Escape")

        print("📝 Forcing Data Load via Input Event...")
        # MapChart ke naye React framework ko data read karwane ke liye dispatchEvent zaruri hai
        page.evaluate("""(data) => {
            const ta = document.getElementById('upload-config-textarea');
            ta.value = data;
            ta.dispatchEvent(new Event('input', { bubbles: true }));
            ta.dispatchEvent(new Event('change', { bubbles: true }));
        }""", json_str)
        time.sleep(1)
        
        print("🔄 Clicking 'Load Configuration'...")
        page.evaluate("document.getElementById('upload-config').click();")
        
        print("🎨 Waiting 5 seconds for map data and colors to render completely...")
        time.sleep(5)
        
        print("🧹 Clearing 'Config Loaded' Popup...")
        page.keyboard.press("Escape")
        time.sleep(1)

        print("🎛️ Clicking 'Legend options...' button...")
        page.locator("#advanced-legend-btn").click(force=True)
        time.sleep(1)

        print("🎨 Forcing Colors (White Text, Black BG)...")
        # Native spectrum color picker jQuery override
        page.evaluate("""() => {
            if (window.jQuery) {
                window.jQuery('#legend_font_color').spectrum('set', '#ffffff').trigger('change');
                window.jQuery('#legend_bg_color').spectrum('set', '#000000').trigger('change');
            }
        }""")
        time.sleep(2)

        print("🔠 Selecting 'Century Gothic' and '600' Bold via JS (Bypassing Visibility Check)...")
        # Step 1: Open the font picker dropdown
        page.evaluate("""() => {
            let fontDropdown = document.querySelector('#advanced-legend .font-picker.fp-select');
            if (fontDropdown) fontDropdown.click();
        }""")
        time.sleep(1)
        
        # Step 2: Select the 600 weight pill for Century Gothic
        page.evaluate("""() => {
            let weightBtn = document.querySelector('li[data-font-family="Century Gothic"] span[data-font-weight="600"]');
            if (weightBtn) weightBtn.click();
        }""")
        time.sleep(1)
        
        # Step 3: Click the apply button
        page.evaluate("""() => {
            let applyBtn = document.querySelector('li[data-font-family="Century Gothic"] button.apply');
            if (applyBtn) applyBtn.click();
        }""")
        time.sleep(2)

# --- START OF ALIGNED BLOCK ---
        print("🥷 COMPACT SPACING & TITLE FIX: Adjusting legend title and items...")
        page.evaluate("""() => {
            try {
                let legendSvg = document.getElementById('legend-svg');
                let data = [];
                let titleText = "";
                
                if (legendSvg) {
                    let rects = Array.from(legendSvg.querySelectorAll('rect')).filter(r => 
                        r.getAttribute('fill') && r.getAttribute('fill') !== 'none' && 
                        r.getAttribute('fill') !== '#000000' && !r.id.includes('bg') && !r.id.includes('handle')
                    );
                    
                    let validTexts = Array.from(legendSvg.querySelectorAll('text')).map(t => {
                        let tspans = Array.from(t.querySelectorAll('tspan'));
                        if(tspans.length > 0) {
                            return tspans.map(ts => ts.textContent.trim()).join(' ').replace(/\\s+/g, ' ').trim();
                        }
                        return t.textContent.replace(/\\s+/g, ' ').trim();
                    }).filter(t => t.length > 1);
                    
                    // 🔥 THE FIX: Separate Title from Legend Items
                    if (validTexts.length > rects.length) {
                        titleText = validTexts[0]; // Pehla text Legend ka Title hota hai
                        validTexts = validTexts.slice(-rects.length); // Baaki bache hue actual labels hain
                    }
                    
                    let count = Math.min(rects.length, validTexts.length);
                    for (let i = 0; i < count; i++) {
                        data.push({ color: rects[i].getAttribute('fill'), text: validTexts[i] });
                    }
                    
                    legendSvg.style.display = 'none';
                    legendSvg.setAttribute('opacity', '0');
                }

                if (data.length === 0) return;

                // 1. CANVAS CROP
                let wrapper = document.getElementById('wrapper');
                let vb = wrapper.getAttribute('viewBox').split(' ');
                let oldW = parseFloat(vb[2]); 
                let oldH = parseFloat(vb[3]); 
                
                let newW = Math.max(oldW, 1150); 
                // Agar title hai toh canvas ki height thodi aur badha do taaki wo kate na
                let heightAdd = titleText ? 230 : 190; 
                let newH = oldH + heightAdd; 
                let xOffset = (oldW - newW) / 2; 
                
                wrapper.setAttribute('viewBox', `${xOffset} 0 ${newW} ${newH}`);
                
                let bgRect = wrapper.querySelector('rect');
                if (bgRect) {
                    bgRect.setAttribute('x', xOffset.toString());
                    bgRect.setAttribute('width', newW.toString());
                    bgRect.setAttribute('height', newH.toString());
                }

                // 2. BUILD CUSTOM LEGEND
                let myLegend = document.createElementNS("http://www.w3.org/2000/svg", "g");
                myLegend.setAttribute("id", "bharat-stats-custom-legend");
                
                let legendX = 270; 
                myLegend.setAttribute("transform", `translate(${legendX}, ${oldH + 30})`);

                let startY = 0;

                // 🏆 Title ko bina box ke upar render karna
                if (titleText !== "") {
                    let titleNode = document.createElementNS("http://www.w3.org/2000/svg", "text");
                    titleNode.setAttribute("fill", "#ffffff");
                    titleNode.setAttribute("font-family", "Century Gothic, Arial, sans-serif");
                    titleNode.setAttribute("font-weight", "bold");
                    titleNode.setAttribute("font-size", "22px"); 
                    titleNode.setAttribute("x", "0"); 
                    titleNode.setAttribute("y", "16"); 
                    titleNode.textContent = titleText; 
                    myLegend.appendChild(titleNode);
                    
                    startY = 40; // Title ke baad items ke liye thoda gap chhodna
                }

                data.forEach((d, i) => {
                    let g = document.createElementNS("http://www.w3.org/2000/svg", "g");
                    g.setAttribute("transform", `translate(0, ${startY + (i * 25)})`); 

                    // COLOR BOX (20x20)
                    let r = document.createElementNS("http://www.w3.org/2000/svg", "rect");
                    r.setAttribute("width", "20"); 
                    r.setAttribute("height", "20"); 
                    r.setAttribute("fill", d.color);
                    r.setAttribute("stroke", "#ffffff");
                    r.setAttribute("stroke-width", "1.5");
                    r.setAttribute("y", "0");

                    // TEXT (18px)
                    let t = document.createElementNS("http://www.w3.org/2000/svg", "text");
                    t.setAttribute("fill", "#ffffff");
                    t.setAttribute("font-family", "Century Gothic, Arial, sans-serif");
                    t.setAttribute("font-weight", "600");
                    t.setAttribute("font-size", "18px"); 
                    t.setAttribute("x", "30"); 
                    t.setAttribute("y", "16"); 
                    
                    t.textContent = d.text; 

                    g.appendChild(r);
                    g.appendChild(t);
                    myLegend.appendChild(g);
                });

                wrapper.appendChild(myLegend);

            } catch (e) {
                console.error("Compact Builder Failed:", e);
            }
        }""")
        time.sleep(3)
# --- END OF ALIGNED BLOCK ---
        print("📸 Scrolling to Download button and generating image...")
        page.locator("#download").scroll_into_view_if_needed()
        time.sleep(1)
        
        with page.expect_download(timeout=90000) as download_info:
            page.evaluate("document.getElementById('download').click();")
            
        print("📥 Downloading final stylized map...")    
        download = download_info.value
        download.save_as(output_filename)
        
        browser.close()
        print(f"✅ SUCCESS: Premium Map perfectly saved as '{output_filename}'")


# ==========================================
# API Endpoint Definition
# ==========================================
@app.post("/generate-map")
async def create_map(payload: MapRequest):
    # Setting the base JSON configuration for standard rendering
    mapchart_data = {
        "groups": payload.groups,
        "title": payload.title,
        "hidden": [],
        "background": "#000000",             
        "borders": "#000000",                
        "strokeWidth": "thick",              
        "legendFont": "Century Gothic",      
        "legendFontColor": "#ffffff",        
        "legendBgColor": "#000000",          
        "areBordersShown": True
    }
    
    output_file = "generated_map.png"
    
    try:
        await run_in_threadpool(run_bot, mapchart_data, output_file)
        return FileResponse(output_file, media_type="image/png", filename="custom_map.png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed: {repr(e)}")

# End of file - Ensured structural stability and logical flow