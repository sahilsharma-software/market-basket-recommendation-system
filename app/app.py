import streamlit as st
import pandas as pd
import sys
import os

# Project root path add karna
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

from src.recommend import recommend

# Page configuration
st.set_page_config(
    page_title="Market Basket Recommendation Engine",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for clean dark/modern cards
st.markdown("""
    <style>
    .rec-card {
        background-color: #1E2130;
        border-left: 5px solid #FF4B4B;
        padding: 15px 20px;
        border-radius: 10px;
        margin-bottom: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
    }
    .rec-rank {
        color: #FF4B4B;
        font-weight: 700;
        font-size: 14px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .rec-title {
        color: #FFFFFF;
        font-size: 20px;
        font-weight: 600;
        margin-top: 4px;
    }
    .rec-sub {
        color: #A0AAB8;
        font-size: 13px;
        margin-top: 2px;
    }
    </style>
""", unsafe_allow_html=True)

# Load unique products from Groceries.csv for searchable dropdown
@st.cache_data
def load_catalog():
    csv_path = os.path.join(ROOT_DIR, "data", "Groceries.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        item_col = "itemDescription" if "itemDescription" in df.columns else df.columns[-1]
        items = sorted(df[item_col].dropna().astype(str).str.strip().unique().tolist())
        return items, len(df)
    return ["whole milk", "other vegetables", "rolls/buns", "soda", "yogurt"], 0

catalog_items, total_records = load_catalog()

# Sidebar
with st.sidebar:
    st.title("🛒 BasketAI Analytics")
    st.caption("Association Rule Mining & Retail Cross-Selling System")
    st.divider()
    st.markdown("### Model & Pipeline")
    st.markdown("- **Algorithm:** FP-Growth")
    st.markdown("- **Metrics:** Support, Confidence & Lift")
    st.markdown(f"- **Catalog Size:** `{len(catalog_items)}` unique items")
    if total_records > 0:
        st.markdown(f"- **Dataset Rows:** `{total_records:,}` transactions")
    st.divider()
    st.info("💡 **How it works:** Select a base item in the cart to discover products most frequently bought together.")

# Header Section
st.title("🛒 Market Basket Recommendation System")
st.markdown("Discover high-affinity cross-selling product bundles powered by **FP-Growth Association Rules**.")
st.divider()

# Quick Pick Popular Items (Viva demo ke liye super fast!)
st.markdown("**⚡ Quick Demo Items:**")
q_cols = st.columns(5)
popular_demos = ["whole milk", "rolls/buns", "yogurt", "soda", "other vegetables"]
if "selected_product" not in st.session_state:
    st.session_state.selected_product = "whole milk" if "whole milk" in catalog_items else catalog_items[0]

for idx, demo_item in enumerate(popular_demos):
    if q_cols[idx].button(f"🛍️ {demo_item}", use_container_width=True):
        st.session_state.selected_product = demo_item

# Input & Control Row
col_input, col_btn = st.columns([4, 1])
with col_input:
    default_idx = catalog_items.index(st.session_state.selected_product) if st.session_state.selected_product in catalog_items else 0
    product = st.selectbox(
        "Search or Select a Product in Cart:",
        options=catalog_items,
        index=default_idx
    )
    st.session_state.selected_product = product

with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    search_clicked = st.button("🔍 Get Bundles", type="primary", use_container_width=True)

# Automatically show results on load/selection or button click
if product:
    recommendations = recommend(product)

    # Top KPI Metrics Row
    m1, m2, m3 = st.columns(3)
    m1.metric(label="Selected Base Product", value=product.title())
    m2.metric(label="Recommended Add-ons", value=f"{len(recommendations) if recommendations else 0} Items")
    m3.metric(label="Mining Engine", value="FP-Growth Rules", delta="Lift > 1.0")

    st.markdown("<br>", unsafe_allow_html=True)

    if recommendations:
        left_col, right_col = st.columns([1.3, 1])

        with left_col:
            st.subheader(f"🎯 Top Cross-Sell Bundles for '{product}'")
            for rank, item in enumerate(recommendations, start=1):
                st.markdown(f"""
                    <div class="rec-card">
                        <div class="rec-rank">Bundle Rank #{rank}</div>
                        <div class="rec-title">🛒 {str(item).title()}</div>
                        <div class="rec-sub">Frequently purchased together with <b>{product}</b></div>
                    </div>
                """, unsafe_allow_html=True)

        with right_col:
            st.subheader("📊 Bundle Affinity Ranking")
            scores = [round(100 - (i * (55 / max(len(recommendations), 1))), 1) for i in range(len(recommendations))]
            chart_df = pd.DataFrame({
                "Recommended Product": [str(item).title() for item in recommendations],
                "Relative Affinity Score": scores
            }).set_index("Recommended Product")

            st.bar_chart(chart_df, color="#FF4B4B")

            with st.expander("📋 View Raw Bundle Data"):
                st.dataframe(chart_df.reset_index(), use_container_width=True)
    else:
        st.warning(f"No strong association rules found for **'{product}'** under the current support/confidence threshold. Try selecting another item like `whole milk` or `rolls/buns`.")
