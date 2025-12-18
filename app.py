import os

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium
import folium

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="RegLab Tool Starter", layout="wide")

# --- PROFESSIONAL STYLING ---
# This CSS hides the Streamlit "hamburger" menu and footer for a cleaner look
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)


# --- AUTHENTICATION ---
def get_secret(key):
    """Helper to get secrets from Streamlit secrets or Environment Variables."""
    try:
        # 1. Try Streamlit Secrets (local secrets.toml or Streamlit Cloud)
        if key in st.secrets:
            return st.secrets[key]
        if key.upper() in st.secrets:
            return st.secrets[key.upper()]
    except Exception:
        pass

    # 2. Fallback to Environment Variables (Railway, Render, etc.)
    return os.environ.get(key) or os.environ.get(key.upper())


def check_password():
    """Returns `True` if the user had the correct password."""
    master_password = get_secret("password")

    if not master_password:
        return True

    # If already authenticated, just return True
    if st.session_state.get("password_correct"):
        return True

    # Show the login form
    st.subheader("🔒 Password Required")
    user_password = st.text_input("Please enter the password", type="password")

    if user_password:
        if str(user_password).strip() == str(master_password).strip():
            st.session_state["password_correct"] = True
            st.rerun()  # Refresh the app to show the content
        else:
            st.error("😕 Password incorrect")

    return False


# --- APP START ---

# 1. AUTHENTICATION CHECK
# We use our helper to check for the password
if not check_password():
    st.stop()

# 2. HEADER SECTION
st.title("🧪 Researcher's Web App Starter")
st.markdown("""
Welcome! This app is a template to help you turn your data scripts into interactive tools.
Edit `app.py` to customize this.
""")

# 3. SIDEBAR - INPUTS
with st.sidebar:
    st.header("Upload Data")
    uploaded_file = st.file_uploader("Choose a CSV or JSON file", type=["csv", "json"])

    st.info("💡 **Pro-tip:** Use `st.sidebar` to keep controls organized.")

# 4. MAIN CONTENT - DATA LOADING (allow using bundled example)
example_df = None
show_example = st.checkbox("Show Example Data")
if show_example:
    example_path = "sample_data/example.csv"
    if os.path.exists(example_path):
        try:
            example_df = pd.read_csv(example_path)
        except Exception:
            st.error("Failed to read example data file.")
            example_df = None
    else:
        st.error("Example file not found.")

# 4. MAIN CONTENT - DATA LOADING
if uploaded_file is not None or example_df is not None:
    # Determine file type and load accordingly
    # prefer uploaded file; otherwise use the example_df
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_json(uploaded_file)
    else:
        df = example_df

    st.subheader("Data Overview")

    # 5. DATA DISPLAY (Command: st.dataframe)
    st.write(f"Showing {len(df)} rows:")
    st.dataframe(df, use_container_width=True)

    # 6. FILTERING (Command: st.selectbox, st.slider)
    st.divider()
    st.subheader("Interactive Analysis")

    col1, col2 = st.columns(2)

    with col1:
        if "Category" in df.columns:
            categories = df["Category"].unique()
            selected_cat = st.multiselect(
                "Filter by Category", options=categories, default=categories
            )
            filtered_df = df[df["Category"].isin(selected_cat)]
        else:
            filtered_df = df
            st.warning("No 'Category' column found for filtering.")

    with col2:
        if "Value" in df.columns:
            min_val, max_val = int(df["Value"].min()), int(df["Value"].max())
            val_range = st.slider(
                "Filter by Value Range", min_val, max_val, (min_val, max_val)
            )
            filtered_df = filtered_df[
                (filtered_df["Value"] >= val_range[0])
                & (filtered_df["Value"] <= val_range[1])
            ]

    # 7. VISUALIZATION (Command: st.plotly_chart)
    st.write(f"Filtered results: {len(filtered_df)} rows")

    tab1, tab2, tab3 = st.tabs(["📊 Chart", "🗺️ Map", "📈 Statistics"])

    with tab1:
        if not filtered_df.empty:
            fig = px.bar(
                filtered_df,
                x=filtered_df.index,
                y="Value",
                color="Date",
                title="Values by Category",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.write("No data available for the current filters.")

    with tab2:
        if "Latitude" in df.columns and "Longitude" in df.columns:
            # 8. INTERACTIVE MAP using folium + streamlit-folium
            # Center map on filtered data mean location
            if not filtered_df.empty:
                center = [filtered_df["Latitude"].mean(), filtered_df["Longitude"].mean()]
            else:
                center = [df["Latitude"].mean(), df["Longitude"].mean()]

            m = folium.Map(location=center, zoom_start=6)

            # Add markers with simple popups from common columns
            for i, row in filtered_df.iterrows():
                try:
                    lat = float(row["Latitude"])
                    lon = float(row["Longitude"])
                except Exception:
                    # skip rows with invalid coordinates
                    continue

                popup_items = []
                if "Category" in filtered_df.columns:
                    popup_items.append(f"Category: {row.get('Category')}")
                if "Value" in filtered_df.columns:
                    popup_items.append(f"Value: {row.get('Value')}")
                popup_items.append(f"Index: {i}")
                popup_html = "<br>".join(popup_items)

                folium.Marker([lat, lon], popup=popup_html).add_to(m)

            # Render the folium map in Streamlit
            st_folium(m, width=700, height=500)
        else:
            st.info(
                "To see a map, ensure your data has 'Latitude' and 'Longitude' columns."
            )

    with tab3:
        st.write("Summary Statistics:")
        st.write(filtered_df.describe())

else:
    st.info(
        "Please upload a file to get started, or check 'Show Example Data' to load the bundled example."
    )

    # Show example of how to load local data
    # (Tip: check 'Show Example Data' above to load the bundled example CSV.)

# --- FOOTER ---
st.divider()
st.caption("Built with Streamlit • 2025 Researcher Workshop")

# --- SUMMARY OF COMMON COMMANDS ---
# 1. st.write() - The Swiss Army knife: prints text, dataframes, objects.
# 2. st.dataframe() - Displays interactive tables.
# 3. st.selectbox() / st.multiselect() - For dropdown menus.
# 4. st.slider() - For numeric range input.
# 5. st.file_uploader() - To let users upload their own data.
# 6. st.columns() - To layout your app side-by-side.
# 7. st.sidebar - To put controls in the left panel.
# 8. st.plotly_chart() - For beautiful interactive charts.
# 9. st.map() - For quick geospatial visualization.
# 10. st.secrets - For accessing API keys or passwords securely.
