import streamlit as st
import pandas as pd
import plotly.express as px

# --- 1. MANDATORY PAGE SETUP (Must be first) ---
st.set_page_config(page_title="Wio Bank | FY 2024 Performance", layout="wide")

# --- 2. CUSTOM CSS BRANDING ---
st.markdown("""
    <style>
    /* Dark Gradient Background */
    .stApp {
        background: linear-gradient(180deg, #050A18 0%, #0B1221 100%);
        color: #FFFFFF;
    }
    
    /* Header/Text Colors */
    h1, h2, h3, p { color: #FFFFFF !important; }
    
    /* Metric Card Styling */
    div[data-testid="metric-container"] {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(0, 229, 255, 0.3);
        padding: 20px;
        border-radius: 15px;
        backdrop-filter: blur(10px);
    }
    
    /* Neon Cyan Metric Values */
    [data-testid="stMetricValue"] {
        color: #00E5FF !important;
        font-weight: bold;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #050A18;
        border-right: 1px solid rgba(0, 229, 255, 0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. DATA LOADING LOGIC ---
@st.cache_data
def load_data():
    try:
        # Load the 240-row dataset
        data = pd.read_csv('wio_data.csv')
        return data
    except Exception as e:
        return None

df = load_data()

# --- 4. DASHBOARD HEADER ---
# Using a high-quality Abu Dhabi skyline banner to match the branding doc
st.image("https://images.unsplash.com/photo-1512453979798-5eaad0ff3b0d?auto=format&fit=crop&w=1400&q=80", use_container_width=True)
st.title("🏦 Wio Bank PJSC") [cite: 1]
st.markdown("### Strategic Product Performance Dashboard")
st.caption("Annual Financial Statements for the year ended 31 December 2024") [cite: 2, 3]

st.divider()

# --- 5. APP LOGIC & VISUALS ---
if df is not None:
    # Sidebar Filters
    st.sidebar.header("Dashboard Controls")
    selected_segment = st.sidebar.multiselect("Select Segment", options=df["Segment"].unique(), default=df["Segment"].unique())
    
    # Filter Data
    f_df = df[df["Segment"].isin(selected_segment)]

    # KPI Metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Volume", f"AED {f_df['Total Volume (AED)'].sum()/1e9:.1f}B")
    m2.metric("Avg NIM", f"{f_df['NIM (%)'].mean():.2f}%")
    
    # Risk calculation (Assets only)
    asset_risk = f_df[f_df["Product Type"] == "Asset"]["NPL Ratio (%)"].mean()
    m3.metric("NPL Ratio (Risk)", f"{asset_risk:.2f}%")
    m4.metric("Active Users", f"{f_df['Active Customers'].sum():,}")

    st.write("---")

    # Column Layout for Charts
    c1, c2 = st.columns(2)

    with c1:
        st.write("#### Risk vs. Profitability (Bubble Analysis)")
        fig_bubble = px.scatter(
            f_df, x="NPL Ratio (%)", y="NIM (%)", 
            size="Total Volume (AED)", color="Segment",
            hover_name="Product Name", template="plotly_dark",
            color_discrete_map={"Corporate": "#007BFF", "SME": "#00E5FF", "Retail": "#FF007A"}
        )
        fig_bubble.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_bubble, use_container_width=True)

    with c2:
        st.write("#### Monthly Growth Trajectory")
        fig_line = px.line(
            f_df.groupby(["Month", "Product Type"])["Total Volume (AED)"].sum().reset_index(),
            x="Month", y="Total Volume (AED)", color="Product Type",
            markers=True, template="plotly_dark",
            color_discrete_sequence=["#00E5FF", "#7000FF"]
        )
        fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_line, use_container_width=True)

    # Granular Data View
    with st.expander("View Full Financial Dataset"):
        st.dataframe(f_df, use_container_width=True)

else:
    st.error("Critical Error: 'wio_data.csv' not found. Please check your GitHub file list.")