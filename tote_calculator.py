
import streamlit as st
import pandas as pd
import io
from datetime import datetime

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Tote Volume Calculator",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .metric-card {
        background: linear-gradient(135deg, #0066CC 0%, #003366 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .success-card {
        border-left: 5px solid #51cf66;
        padding: 15px;
        background-color: #e7f5e7;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-card {
        border-left: 5px solid #ff6b6b;
        padding: 15px;
        background-color: #ffe0e0;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def calculate_volume_cm3(length, width, height, unit='cm'):
    """Calculate volume in cm³"""
    if unit == 'in':
        length = length / 2.54
        width = width / 2.54
        height = height / 2.54
    return length * width * height

def calculate_items_capacity(tote_volume_cm3, item_volume_cm3):
    """Calculate how many items fit in tote (volume-based)"""
    if item_volume_cm3 <= 0:
        return 0
    return int(tote_volume_cm3 / item_volume_cm3)

def format_volume(volume_cm3):
    """Format volume nicely"""
    return f"{volume_cm3:,.2f} cm³"

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'calculation_history' not in st.session_state:
    st.session_state.calculation_history = []

if 'preset_totes' not in st.session_state:
    st.session_state.preset_totes = {
        'Tote S (Genentech)': {'L': 8.25, 'W': 14.75, 'H': 7, 'unit': 'in'},
        'Tote M (Genentech)': {'L': 16.5, 'W': 14.75, 'H': 7, 'unit': 'in'},
        'Tote L (Genentech)': {'L': 16.5, 'W': 18, 'H': 11, 'unit': 'in'},
    }

if 'custom_totes' not in st.session_state:
    st.session_state.custom_totes = {}

# ============================================================================
# HEADER
# ============================================================================

st.markdown("""
    <div style="background: linear-gradient(135deg, #0066CC 0%, #003366 100%); 
                padding: 30px; border-radius: 10px; color: white; margin-bottom: 30px;">
        <h1 style="margin: 0; color: white;">📦 Tote Volume Calculator</h1>
        <p style="margin: 10px 0 0 0; font-size: 14px;">gSupply Program | Genentech SSF Campus Masterplan</p>
        <p style="margin: 5px 0 0 0; font-size: 12px; opacity: 0.9;">Scalable volume-based capacity calculation</p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# SIDEBAR - TOTE MANAGEMENT
# ============================================================================

st.sidebar.markdown("---")
st.sidebar.markdown("### 📦 Tote Management")

tote_tab1, tote_tab2 = st.sidebar.tabs(["Preset Totes", "Custom Totes"])

with tote_tab1:
    st.markdown("**Available Preset Totes:**")
    for tote_name, dims in st.session_state.preset_totes.items():
        vol = calculate_volume_cm3(dims['L'], dims['W'], dims['H'], dims['unit'])
        st.info(f"**{tote_name}**\n{dims['L']} × {dims['W']} × {dims['H']} {dims['unit']}\n{format_volume(vol)}")

with tote_tab2:
    st.markdown("**Create Custom Tote:**")
    
    col1, col2 = st.columns(2)
    with col1:
        custom_name = st.text_input("Tote Name", value="Custom Tote 1", key="custom_tote_name")
    with col2:
        custom_unit = st.radio("Unit", ["cm", "in"], key="custom_tote_unit", horizontal=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        custom_length = st.number_input("Length", value=20.0, min_value=0.1, step=0.5, key="custom_length")
    with col2:
        custom_width = st.number_input("Width", value=15.0, min_value=0.1, step=0.5, key="custom_width")
    with col3:
        custom_height = st.number_input("Height", value=10.0, min_value=0.1, step=0.5, key="custom_height")
    
    if st.button("➕ Add Custom Tote", use_container_width=True):
        st.session_state.custom_totes[custom_name] = {
            'L': custom_length,
            'W': custom_width,
            'H': custom_height,
            'unit': custom_unit
        }
        st.success(f"✅ {custom_name} added!")
        st.rerun()
    
    if st.session_state.custom_totes:
        st.markdown("**Your Custom Totes:**")
        for tote_name, dims in st.session_state.custom_totes.items():
            col1, col2 = st.columns([3, 1])
            with col1:
                vol = calculate_volume_cm3(dims['L'], dims['W'], dims['H'], dims['unit'])
                st.info(f"**{tote_name}**\n{dims['L']} × {dims['W']} × {dims['H']} {dims['unit']}\n{format_volume(vol)}")
            with col2:
                if st.button("🗑️", key=f"delete_{tote_name}", help="Delete this tote"):
                    del st.session_state.custom_totes[tote_name]
                    st.rerun()

st.sidebar.markdown("---")

# ============================================================================
# MAIN CONTENT - CALCULATION
# ============================================================================

col1, col2 = st.columns(2)

with col1:
    st.markdown("### ⚙️ Settings")
    input_mode = st.radio("Input Mode", ["Carton Mode", "Single Item"], horizontal=True)
    unit = st.radio("Unit of Measurement", ["cm", "in"], horizontal=True)

with col2:
    st.markdown("### 📋 Article Information")
    article_name = st.text_input("Article Name/Number", value="Art-12345", placeholder="e.g. Art-12345")

st.markdown("---")

# Input Section
if input_mode == "Carton Mode":
    st.markdown("### 📦 Carton Dimensions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        carton_length = st.number_input("Length", value=20.0, min_value=0.1, step=0.5, key="carton_length")
    with col2:
        carton_width = st.number_input("Width", value=15.0, min_value=0.1, step=0.5, key="carton_width")
    with col3:
        carton_height = st.number_input("Height", value=10.0, min_value=0.1, step=0.5, key="carton_height")
    with col4:
        items_per_carton = st.number_input("Items per Carton", value=20, min_value=1, step=1)
    
    # Calculate item volume
    carton_volume = calculate_volume_cm3(carton_length, carton_width, carton_height, unit)
    item_volume = carton_volume / items_per_carton
    
    mode_description = f"**Carton:** {carton_length} × {carton_width} × {carton_height} {unit} = {format_volume(carton_volume)}"
    item_description = f"**Volume per item:** {format_volume(item_volume)}"

else:  # Single Item Mode
    st.markdown("### 📦 Single Item Dimensions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        item_length = st.number_input("Length", value=5.0, min_value=0.1, step=0.5, key="item_length")
    with col2:
        item_width = st.number_input("Width", value=4.0, min_value=0.1, step=0.5, key="item_width")
    with col3:
        item_height = st.number_input("Height", value=3.0, min_value=0.1, step=0.5, key="item_height")
    
    # Calculate item volume
    item_volume = calculate_volume_cm3(item_length, item_width, item_height, unit)
    carton_volume = item_volume
    
    mode_description = f"**Item:** {item_length} × {item_width} × {item_height} {unit}"
    item_description = f"**Volume per item:** {format_volume(item_volume)}"

# ============================================================================
# CALCULATION & RESULTS
# ============================================================================

st.markdown("---")
st.markdown("### 📊 Calculation Results")

# Combine all totes
all_totes = {**st.session_state.preset_totes, **st.session_state.custom_totes}

if not all_totes:
    st.warning("⚠️ No totes available. Please add a custom tote first or use preset totes.")
else:
    # Prepare results data
    results_data = []
    
    for tote_name, tote_dims in all_totes.items():
        tote_volume = calculate_volume_cm3(tote_dims['L'], tote_dims['W'], tote_dims['H'], tote_dims['unit'])
        max_items = calculate_items_capacity(tote_volume, item_volume)
        
        results_data.append({
            'Tote': tote_name,
            'Dimensions': f"{tote_dims['L']} × {tote_dims['W']} × {tote_dims['H']} {tote_dims['unit']}",
            'Volume (cm³)': tote_volume,
            'Max Items': max_items,
            'Item Volume (cm³)': item_volume
        })
    
    # Display Info Box
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'<div style="background: #e0f2ff; padding: 15px; border-radius: 5px; border-left: 4px solid #0066CC;"><strong>Input:</strong> {mode_description}</div>', 
                   unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div style="background: #e0f2ff; padding: 15px; border-radius: 5px; border-left: 4px solid #0066CC;"><strong>{item_description}</strong></div>', 
                   unsafe_allow_html=True)
    
    # Warnings
    warnings = []
    for tote_name, tote_dims in all_totes.items():
        tote_volume = calculate_volume_cm3(tote_dims['L'], tote_dims['W'], tote_dims['H'], tote_dims['unit'])
        if item_volume > tote_volume:
            warnings.append(f"⚠️ **{article_name}** (Volume: {format_volume(item_volume)}) does **not fit** in **{tote_name}**!")
    
    if warnings:
        st.markdown("### ⚠️ Warnings")
        for warning in warnings:
            st.markdown(f'<div class="warning-card">{warning}</div>', unsafe_allow_html=True)
    
    # Results Table
    st.markdown("### 📈 Capacity Summary")
    df_results = pd.DataFrame(results_data)
    
    # Format display dataframe
    df_display = df_results.copy()
    df_display['Volume (cm³)'] = df_display['Volume (cm³)'].apply(lambda x: f"{x:,.2f}")
    df_display['Item Volume (cm³)'] = df_display['Item Volume (cm³)'].apply(lambda x: f"{x:,.4f}")
    
    st.dataframe(
        df_display[['Tote', 'Dimensions', 'Volume (cm³)', 'Max Items']],
        use_container_width=True,
        hide_index=True
    )
    
    # Detailed Cards
    st.markdown("### 🎯 Detailed Capacity Overview")
    
    cols = st.columns(min(3, len(results_data)))
    for idx, row in enumerate(results_data):
        with cols[idx % len(cols)]:
            max_items = row['Max Items']
            if max_items > 0:
                st.markdown(f"""
                    <div class="success-card">
                    <h4>✅ {row['Tote']}</h4>
                    <h2 style="color: #0066CC; margin: 10px 0;">{max_items}</h2>
                    <p><strong>Items per tote</strong></p>
                    <p style="font-size: 0.85em; color: #666;">Volume: {row['Volume (cm³)']:,.2f} cm³</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class="warning-card">
                    <h4>❌ {row['Tote']}</h4>
                    <p>Item does not fit</p>
                    <p style="font-size: 0.85em; color: #666;">Tote: {row['Volume (cm³)']:,.2f} cm³<br>Item: {row['Item Volume (cm³)']:,.4f} cm³</p>
                    </div>
                    """, unsafe_allow_html=True)
    
    # ============================================================================
    # EXPORT FUNCTIONALITY
    # ============================================================================
    
    st.markdown("---")
    st.markdown("### 💾 Export & History")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Add to History", use_container_width=True):
            calculation_entry = {
                'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'Article': article_name,
                'Mode': input_mode,
                'Input Volume (cm³)': carton_volume,
                'Item Volume (cm³)': item_volume,
                'Results': {tote_name: row['Max Items'] for tote_name, row in 
                           zip([r['Tote'] for r in results_data], results_data)}
            }
            st.session_state.calculation_history.append(calculation_entry)
            st.success("✅ Added to history!")
    
    with col2:
        if st.session_state.calculation_history:
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.calculation_history = []
                st.rerun()
    
    with col3:
        if st.session_state.calculation_history:
            # Export to CSV
            export_data = []
            for entry in st.session_state.calculation_history:
                row = {
                    'Timestamp': entry['Timestamp'],
                    'Article': entry['Article'],
                    'Mode': entry['Mode'],
                    'Input Volume (cm³)': entry['Input Volume (cm³)'],
                    'Item Volume (cm³)': entry['Item Volume (cm³)']
                }
                for tote_name, capacity in entry['Results'].items():
                    row[f"{tote_name} - Items"] = capacity
                export_data.append(row)
            
            df_export = pd.DataFrame(export_data)
            csv = df_export.to_csv(index=False)
            
            st.download_button(
                label="⬇️ Download CSV",
                data=csv,
                file_name=f"tote_calculator_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    # History Table
    if st.session_state.calculation_history:
        st.markdown("### 📜 Calculation History")
        
        history_display = []
        for entry in st.session_state.calculation_history:
            row = {
                'Timestamp': entry['Timestamp'],
                'Article': entry['Article'],
                'Mode': entry['Mode'],
                'Item Volume': f"{entry['Item Volume (cm³)']:,.4f} cm³"
            }
            history_display.append(row)
        
        df_history = pd.DataFrame(history_display)
        st.dataframe(df_history, use_container_width=True, hide_index=True)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #666; font-size: 12px;">
    <strong>Tote Volume Calculator</strong> | Genentech SSF Campus | v2.0 (Scalable)<br>
    For questions or feature requests, contact the gSupply team.
    </div>
    """, unsafe_allow_html=True)
