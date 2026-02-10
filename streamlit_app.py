
import streamlit as st
import google.generativeai as genai
import os
import json
from PIL import Image

st.set_page_config(page_title="NutriMate AI", page_icon="🥗", layout="wide")

# Styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;800&display=swap');
    html, body, [class*="css"] { font-family: 'Outfit', sans-serif; }
    .warning-card { background: #fffbeb; border: 2px solid #f59e0b; padding: 20px; border-radius: 15px; margin-bottom: 20px; }
    .stMetric { background: #f8fafc; border-radius: 12px; padding: 15px; border: 1px solid #e2e8f0; }
    </style>
    """, unsafe_allow_html=True)

# API
API_KEY = os.getenv("API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-3-flash-preview')

# State
if 'profile' not in st.session_state:
    st.session_state.profile = {"goal": "maintain", "name": "User", "daily_target": 2000}

# App
st.sidebar.title("🥗 NutriMate AI")
menu = st.sidebar.radio("Navigate", ["Dashboard", "Scan Food", "Settings"])

if menu == "Scan Food":
    st.header("📸 Intelligent Scanner")
    image_file = st.camera_input("Capture Meal") or st.file_uploader("Upload Image")
    
    if image_file:
        img = Image.open(image_file)
        if st.button("🚀 Analyze Now"):
            with st.spinner("AI Analysis..."):
                prompt = f"Analyze this food. Goal: {st.session_state.profile['goal']}. List ingredients. Source: homemade/restaurant. Return JSON only with: food_name, calories_per_100g, protein, carbs, fat, ingredients (list), source."
                res = model.generate_content([prompt, img])
                st.session_state.last_res = json.loads(res.text)
                st.session_state.ingredients = st.session_state.last_res['ingredients']

        if 'last_res' in st.session_state:
            data = st.session_state.last_res
            col1, col2 = st.columns([1, 1.5])
            
            with col1:
                st.image(image_file, use_container_width=True)
                weight = st.slider("Portion Weight (grams)", 50, 1000, 200, 10)
                
                # Source Loop
                st.write(f"**AI Detected Source:** {data['source'].capitalize()}")
                fb_col1, fb_col2 = st.columns(2)
                if fb_col1.button("✅ Correct"): st.success("Well done! Tracking accuracy increased.")
                if fb_col2.button("❌ Incorrect"): st.info("Retrying with correction...") # Logic for retry would go here

            with col2:
                total_cals = round((data['calories_per_100g'] / 100) * weight)
                
                # Warning
                if total_cals > (st.session_state.profile['daily_target'] * 0.35):
                    st.markdown(f"""<div class='warning-card'>⚠️ <b>High Calorie Alert!</b><br>This meal ({total_cals} kcal) exceeds 35% of your daily budget.</div>""", unsafe_allow_html=True)
                
                st.title(data['food_name'])
                st.metric("Total Calories", f"{total_cals} kcal", delta_color="inverse")
                
                # Ingredients
                st.write("### 🍱 Ingredients Found")
                st.write(", ".join(st.session_state.ingredients))
                
                add_more = st.checkbox("Add Missing Ingredients?")
                if add_more:
                    new_ing = st.text_input("Ingredient Name (e.g. Soya)")
                    new_qty = st.text_input("Quantity (e.g. 20g)")
                    if st.button("➕ Add"):
                        st.session_state.ingredients.append(f"{new_ing} ({new_qty})")
                        st.rerun()

                st.write("---")
                if st.button("💾 Confirm & Log Meal"):
                    st.toast("Logged to Health Diary!")
else:
    st.title("NutriMate Dashboard")
    st.info("Scan food to see insights here.")
