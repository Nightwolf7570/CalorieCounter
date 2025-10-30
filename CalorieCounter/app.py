import os
import json
import asyncio
import pandas as pd
import streamlit as st
from pipelex.pipelex import Pipelex
from pipelex.pipeline.execute import execute_pipeline
from pipelex.exceptions import PipelexSetupError
from dotenv import load_dotenv
load_dotenv()


st.set_page_config(page_title="CalorieCounter", page_icon="🍽️", layout="wide")
st.title("CalorieCounter")

# --- Initialize Pipelex exactly once ---
@st.cache_resource(show_spinner=False)
def init_pipelex():
    try:
        Pipelex.make()
    except PipelexSetupError:
        # Already initialized; safe to ignore
        pass
    return True

init_pipelex()

# ---------- Helpers ----------

def run_pipe_text(meal_text: str) -> str:
    async def _run():
        result = await execute_pipeline(
            pipe_code="process_meal_nutrition",
            inputs={"meal_description": {"concept": "MealDescription", "content": meal_text}},
        )
        return result.main_stuff_as_str
    return asyncio.run(_run())

def run_pipe_image(image_url: str) -> str:
    async def _run():
        result = await execute_pipeline(
            pipe_code="analyze_food_nutrition",
            inputs={"image_url": {"concept": "ImageURL", "content": image_url}},
        )
        return result.main_stuff_as_str
    return asyncio.run(_run())

def render_results(raw: str):
    try:
        data = json.loads(raw)
    except Exception:
        st.error("❌ Output was not valid JSON. Showing raw text below:")
        st.code(raw, language="json")
        return

    # Items table
    items = data.get("items", [])
    if isinstance(items, list) and items:
        df = pd.DataFrame(items)
        preferred = ["name", "portion", "calories", "protein_g", "carbs_g", "fat_g", "fiber_g"]
        cols = [c for c in preferred if c in df.columns] + [c for c in df.columns if c not in preferred]
        st.subheader("🍽️ Items")
        st.dataframe(df[cols], use_container_width=True)
    else:
        st.info("No items found in output.")

    # Totals
    totals = data.get("totals", {}) or {}
    st.subheader("📊 Totals")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Calories", f"{totals.get('calories', 0):,.0f}")
    c2.metric("Protein (g)", f"{totals.get('protein_g', 0):,.1f}")
    c3.metric("Carbs (g)", f"{totals.get('carbs_g', 0):,.1f}")
    c4.metric("Fat (g)", f"{totals.get('fat_g', 0):,.1f}")

    # Simple bar chart
    chart_df = pd.DataFrame({
        "metric": ["calories", "protein_g", "carbs_g", "fat_g"],
        "value": [
            float(totals.get("calories", 0) or 0),
            float(totals.get("protein_g", 0) or 0),
            float(totals.get("carbs_g", 0) or 0),
            float(totals.get("fat_g", 0) or 0),
        ],
    }).set_index("metric")
    st.bar_chart(chart_df)

    # Confidence + observations
    meta1, meta2 = st.columns([1, 3])
    meta1.markdown(f"**Overall confidence:** {data.get('overall_confidence','—')}")
    if data.get("observations"):
        meta2.markdown(f"**Observations:** {data['observations']}")

    # Raw JSON toggle
    with st.expander("🔍 Show raw JSON"):
        st.code(json.dumps(data, indent=2), language="json")

# ---------- Tabs ----------

tab_text, tab_image = st.tabs(["📝 Text (Blackbox)", "🖼️ Image URL (Claude Vision)"])

with tab_text:
    st.caption("Use Blackbox AI for text input (e.g., '2 scrambled eggs, toast with butter, and orange juice').")
    meal = st.text_area("Describe your meal", height=140)
    if st.button("Analyze Text"):
        if not os.getenv("BLACKBOX_API_KEY"):
            st.error("Please add your BLACKBOX_API_KEY to .env")
        elif not meal.strip():
            st.warning("Please enter a meal description.")
        else:
            with st.spinner("Analyzing text with Blackbox AI..."):
                raw = run_pipe_text(meal)
            st.success("✅ Analysis complete!")
            render_results(raw)

with tab_image:
    st.caption("Use Claude Vision for an image URL. (Switch backend to Anthropic first!)")
    image_url = st.text_input("Image URL (https://...)")
    if st.button("Analyze Image URL"):
        if not os.getenv("ANTHROPIC_API_KEY"):
            st.error("Please add your ANTHROPIC_API_KEY to .env")
        elif not image_url.strip():
            st.warning("Please enter a valid image URL.")
        else:
            st.info("⚙️ Ensure Anthropic is active: run `pipelex init` → choose 7] Anthropic before using this tab.")
            with st.spinner("Analyzing image with Claude Vision..."):
                raw = run_pipe_image(image_url)
            st.success("✅ Analysis complete!")
            render_results(raw)
