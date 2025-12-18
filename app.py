import streamlit as st
import pandas as pd
import numpy as np
import random
from datetime import datetime

# --- Configuration & Setup ---
st.set_page_config(
    page_title="GutGuide AI",
    page_icon="🥗",
    layout="wide"
)

## Hardcoded data for persona
PERSONAS = {
    "The Diversity Seeker": {
        "description": "Your gut microbiome diversity is in the lower 20th percentile. You need to eat a wider variety of plants.",
        "metrics": {
            "Diversity Score": "Low (3.2/10)",
            "Fiber Fermenters": "Low",
            "Inflammation Markers": "Moderate"
        },
        "goals": ["Eat 30 different plants per week", "Increase prebiotic fiber"],
        "focus_foods": ["Garlic", "Onions", "Leeks", "Asparagus", "Bananas", "Oats"]
    },
    "The Inflammation Fighter": {
        "description": "We detected markers associated with gut inflammation. Focus on anti-inflammatory foods and reducing processed items.",
        "metrics": {
            "Diversity Score": "Moderate (5.8/10)",
            "Fiber Fermenters": "Moderate",
            "Inflammation Markers": "High"
        },
        "goals": ["Reduce ultra-processed foods", "Increase Omega-3s and polyphenols"],
        "focus_foods": ["Berries", "Green Tea", "Fatty Fish", "Turmeric", "Leafy Greens"]
    },
    "The Metabolic Optimizer": {
        "description": "Your gut bacteria are efficient at extracting energy, which might make weight management harder. Focus on fiber and protein.",
        "metrics": {
            "Diversity Score": "High (8.1/10)",
            "Fiber Fermenters": "High",
            "Inflammation Markers": "Low"
        },
        "goals": ["Stabilize blood sugar", "High protein breakfast"],
        "focus_foods": ["Legumes", "Nuts", "Seeds", "Whole Grains", "Lean Protein"]
    }
}

# 2. Food Knowledge Base (Simple Keyword Matching)
FOOD_DB = {
    "yogurt": {"type": "fermented", "score": "supportive", "tags": ["probiotic", "calcium"]},
    "kimchi": {"type": "fermented", "score": "supportive", "tags": ["probiotic", "spicy", "fiber"]},
    "sauerkraut": {"type": "fermented", "score": "supportive", "tags": ["probiotic", "fiber"]},
    "kefir": {"type": "fermented", "score": "supportive", "tags": ["probiotic"]},
    "oats": {"type": "fiber", "score": "supportive", "tags": ["prebiotic", "fiber"]},
    "garlic": {"type": "fiber", "score": "supportive", "tags": ["prebiotic"]},
    "onion": {"type": "fiber", "score": "supportive", "tags": ["prebiotic"]},
    "banana": {"type": "fiber", "score": "supportive", "tags": ["prebiotic", "potassium"]},
    "apple": {"type": "fiber", "score": "supportive", "tags": ["fiber", "pectin"]},
    "lentils": {"type": "fiber", "score": "supportive", "tags": ["fiber", "protein"]},
    "beans": {"type": "fiber", "score": "supportive", "tags": ["fiber", "protein"]},
    "spinach": {"type": "fiber", "score": "supportive", "tags": ["fiber", "iron"]},
    "broccoli": {"type": "fiber", "score": "supportive", "tags": ["fiber", "sulforaphane"]},
    
    "white bread": {"type": "refined", "score": "limiting", "tags": ["low-fiber", "simple-carb"]},
    "pasta": {"type": "refined", "score": "neutral", "tags": ["simple-carb"]},
    "pizza": {"type": "processed", "score": "limiting", "tags": ["high-fat", "refined"]},
    "burger": {"type": "processed", "score": "limiting", "tags": ["high-fat", "red-meat"]},
    "fries": {"type": "fried", "score": "limiting", "tags": ["high-fat", "fried"]},
    "soda": {"type": "sugar", "score": "limiting", "tags": ["high-sugar"]},
    "candy": {"type": "sugar", "score": "limiting", "tags": ["high-sugar"]},
    
    "chicken": {"type": "protein", "score": "neutral", "tags": ["protein"]},
    "fish": {"type": "protein", "score": "supportive", "tags": ["protein", "omega-3"]},
    "egg": {"type": "protein", "score": "neutral", "tags": ["protein"]},
    "rice": {"type": "grain", "score": "neutral", "tags": ["carb"]},
    "chilly chicken": {"type": "protein", "score": "neutral", "tags": ["protein" , "spicy"]},
}

# 3. Nudge Templates
NUDGES = {
    "supportive": [
        "Great choice! Your gut bugs are throwing a party. 🎉",
        "Excellent! This helps build a resilient microbiome.",
        "Keep it up! Consistency is key for gut health."
    ],
    "neutral": [
        "Not bad. Could you add a side of veggies to boost the fiber?",
        "Okay! Maybe sprinkle some seeds on top for extra crunch and gut benefits?",
        "Solid base. Next time, try the whole grain version for a prebiotic boost."
    ],
    "limiting": [
        "Enjoy it! Maybe balance it out with a fiber-rich meal later?",
        "Tasty! Consider adding a fermented side (like kimchi) to help digestion.",
        "No stress. Just try to get back to your plants at the next meal."
    ]
}

# --- Helper Functions ---

def analyze_food(food_text):
    """Simple keyword analysis of the food input."""
    food_text = food_text.lower()
    detected_foods = []
    overall_score = "neutral" # Default
    
    # Check for matches in our DB
    for key, data in FOOD_DB.items():
        if key in food_text:
            detected_foods.append((key, data))
    
    if not detected_foods:
        return None, "unknown"

    # Determine overall score (simplistic logic: if any limiting, it's limiting; else if any supportive, it's supportive)
    scores = [d[1]['score'] for d in detected_foods]
    if "limiting" in scores:
        overall_score = "limiting"
    elif "supportive" in scores:
        overall_score = "supportive"
    
    return detected_foods, overall_score

def generate_nudge(persona_name, detected_foods, overall_score):
    """Generates a personalized nudge."""
    persona = PERSONAS[persona_name]
    
    # 1. Generic feedback based on score
    base_nudge = random.choice(NUDGES[overall_score])
    
    # 2. Specific advice based on Persona
    specific_nudge = ""
    
    if overall_score == "limiting":
        if persona_name == "The Diversity Seeker":
            specific_nudge = " Since you're aiming for diversity, try adding a new veggie next time!"
        elif persona_name == "The Inflammation Fighter":
            specific_nudge = " Remember, processed foods can trigger inflammation. Try to pair this with some green tea."
    
    elif overall_score == "neutral":
        focus_food = random.choice(persona['focus_foods'])
        specific_nudge = f" Want to level up? Try adding some **{focus_food}** next time!"
        
    elif overall_score == "supportive":
        specific_nudge = " You're hitting your goals! 🌟"

    return f"{base_nudge}{specific_nudge}"

# --- UI Layout ---

# Sidebar
st.sidebar.title("👤 User Profile")
selected_persona = st.sidebar.selectbox("Select Persona", list(PERSONAS.keys()))
persona_data = PERSONAS[selected_persona]

st.sidebar.divider()
st.sidebar.subheader("🧬 Your Gut Report")
st.sidebar.info(persona_data['description'])
for metric, value in persona_data['metrics'].items():
    st.sidebar.text(f"{metric}: {value}")

st.sidebar.subheader("🎯 Your Goals")
for goal in persona_data['goals']:
    st.sidebar.checkbox(goal, value=False)

# Main Content
st.title("🥗 GutGuide AI")
st.markdown("### *Your Personal Gut Health Companion*")
st.markdown("Translate your gut insights into simple, everyday food actions.")

# Tabs
tab1, tab2, tab3 = st.tabs(["🍽️ Food Logger", "📊 Weekly Progress", "ℹ️ About"])

with tab1:
    st.subheader("What did you eat?")
    
    # Input
    col1, col2 = st.columns([3, 1])
    with col1:
        food_input = st.text_input("Type your meal here (e.g., 'I had yogurt with oats')", placeholder="e.g., Burger and fries...")
    with col2:
        st.write("") # Spacer
        st.write("")
        analyze_btn = st.button("Analyze Meal", type="primary")

    if analyze_btn and food_input:
        with st.spinner("Analyzing gut impact..."):
            detected, score = analyze_food(food_input)
            
            st.divider()
            
            if detected:
                # Display Result
                if score == "supportive":
                    st.success("### ✅ Gut Supportive Meal")
                elif score == "limiting":
                    st.warning("### ⚠️ Gut Limiting Meal")
                else:
                    st.info("### ⚖️ Neutral Meal")
                
                # Breakdown
                st.write("**Detected Ingredients:**")
                cols = st.columns(len(detected))
                for idx, (name, data) in enumerate(detected):
                    with cols[idx % len(cols)]:
                        st.caption(f"{data['type'].upper()}")
                        st.write(f"**{name.title()}**")
                        st.write(f"Tags: {', '.join(data['tags'])}")
                
                # The Nudge
                st.markdown("---")
                st.subheader("💡 Your Micro-Nudge")
                nudge_text = generate_nudge(selected_persona, detected, score)
                st.markdown(f"> #### *{nudge_text}*")
                
                # Action Buttons
                st.write("")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.button("👍 I'll try that!")
                with c2:
                    st.button("👎 Not for me")
                
            else:
                st.error("Could not identify specific foods. Try simpler terms like 'yogurt', 'burger', 'spinach'.")

with tab2:
    st.subheader("Your Gut Health Journey")
    
    # Hardcoded Chart
    st.write("### Fiber Diversity (Last 7 Days)")
    chart_data = pd.DataFrame(
        np.random.randint(10, 30, size=(7, 1)),
        columns=["Plant Points"],
        index=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    )
    st.bar_chart(chart_data)
    
    st.write("### Recent Wins")
    st.success("🏆 You ate 5 fermented foods this week!")
    st.info("ℹ️ You swapped white bread for sourdough 2 times.")

with tab3:
    st.markdown("""
    ### How it works
    1. **Gut Analysis:** We use your microbiome test results to understand your unique needs.
    2. **Food Logging:** You tell us what you eat.
    3. **Smart Nudges:** We give you tiny, actionable tips to improve your next meal.
    
    *Prototype for Hackathon Demo*
    """)

