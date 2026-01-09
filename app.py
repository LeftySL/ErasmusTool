import streamlit as st
import pandas as pd
from logic_engine import ErasmusLogic
from pdf_exporter import create_partner_pdf

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Erasmus+ Green Architect",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. LOAD EXTERNAL CSS ---
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Load the style.css file
try:
    local_css("style.css")
except FileNotFoundError:
    st.error("⚠️ style.css not found! Make sure it is in the same folder.")

logic = ErasmusLogic()

# --- 3. MEMORY STATE ---
if 'activities' not in st.session_state:
    st.session_state['activities'] = []
if 'partners' not in st.session_state:
    st.session_state['partners'] = pd.DataFrame([
        {"Role": "Coordinator", "Country": "Greece", "Organization": "My NGO"},
        {"Role": "Partner 1", "Country": "Pending", "Organization": "TBD"}
    ])

# --- 4. SIDEBAR CONTROLS ---
with st.sidebar:
    st.title("⚙️ Project Settings")
    st.markdown("---")
    
    title = st.text_input("Project Title", "Green Future 2026")
    
    st.subheader("1. Framework")
    action_type = st.radio("Action Type", ["KA210 - Small Scale", "KA220 - Cooperation"])
    
    st.subheader("2. Financials")
    if action_type == "KA210 - Small Scale":
        tier = st.selectbox("Lump Sum Tier", ["Level A (€30,000)", "Level B (€60,000)"])
    else:
        tier = st.selectbox("Lump Sum Tier", ["Type 1 (€120,000)", "Type 2 (€250,000)", "Type 3 (€400,000)"])
    
    target_budget = logic.get_budget_target(action_type, tier)
    
    st.subheader("3. Impact")
    priority = st.selectbox("Green Priority", logic.get_priorities())
    
    st.markdown("---")
    st.caption("Erasmus+ NGO Architect v1.0")

# --- 5. MAIN DASHBOARD ---
# Title Section
st.title(f"🌿 {title}")
st.markdown(f"""
<div style='background-color: #E8F5E9; padding: 15px; border-radius: 10px; border-left: 5px solid #2E8B57; margin-bottom: 20px;'>
    <b>Strategy Snapshot:</b> Application for <u>{action_type}</u> focused on <u>{priority}</u>.
</div>
""", unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3 = st.tabs(["📝 Concept & Logic", "💰 Budget Engine", "📤 Export Studio"])

# --- TAB 1: CONCEPT ---
with tab1:
    st.markdown("### 1. The Intervention Logic")
    col1, col2 = st.columns(2)
    with col1:
        st.info("📉 The Needs (Gap)")
        problem = st.text_area("What is the environmental problem?", height=150, label_visibility="collapsed", placeholder="Describe the gap...")
    with col2:
        st.success("📈 The Objectives (Solution)")
        obj = st.text_area("What is the solution?", height=150, label_visibility="collapsed", placeholder="Describe the solution...")

    st.divider()
    st.markdown("### 2. The Consortium")
    st.markdown("Who will deliver this?")
    edited_partners = st.data_editor(st.session_state['partners'], num_rows="dynamic", use_container_width=True)
    st.session_state['partners'] = edited_partners

# --- TAB 2: BUDGET ENGINE ---
with tab2:
    # Top Metrics
    col_m1, col_m2, col_m3 = st.columns(3)
    current_total = sum([x['cost'] for x in st.session_state['activities']])
    remaining_budget = target_budget - current_total
    
    col_m1.metric("Target Grant", f"€{target_budget:,}")
    col_m2.metric("Allocated", f"€{current_total:,}", delta=f"{remaining_budget:,} remaining")
    col_m3.metric("Activity Count", len(st.session_state['activities']))

    # Progress Bar Logic
    pct = min(current_total / target_budget, 1.0)
    st.progress(pct)

    # Validation Message
    is_valid, msg, _ = logic.validate_budget(target_budget, st.session_state['activities'])
    if is_valid:
        st.success(msg)
    elif remaining_budget > 0:
        st.warning(msg)
    else:
        st.error(msg)

    st.markdown("---")
    
    # Input & Table Layout
    col_input, col_table = st.columns([1, 2])
    
    with col_input:
        st.markdown("#### ➕ Add Activity")
        with st.form("add_act_form"):
            name = st.text_input("Activity Name")
            date = st.date_input("Date")
            cost = st.number_input("Cost Allocation (€)", step=500, min_value=0)
            submitted = st.form_submit_button("Add Activity")
            
            if submitted and name and cost > 0:
                st.session_state['activities'].append({
                    "Activity": name, 
                    "Date": str(date), 
                    "cost": cost
                })
                st.rerun()

    with col_table:
        st.markdown("#### 📋 Work Plan")
        if st.session_state['activities']:
            df_acts = pd.DataFrame(st.session_state['activities'])
            st.dataframe(df_acts, use_container_width=True, height=300)
            
            if st.button("🗑️ Remove Last Activity"):
                st.session_state['activities'].pop()
                st.rerun()
        else:
            st.info("No activities added yet. Use the form on the left.")

# --- TAB 3: EXPORT ---
with tab3:
    st.markdown("### 🚀 Partner Search")
    st.write("Generate a clean PDF Concept Note to send to potential partners (Budget is hidden).")
    
    col_ex1, col_ex2 = st.columns([1, 4])
    with col_ex1:
        if st.button("📄 Generate PDF"):
            try:
                pdf_bytes = create_partner_pdf(
                    title, 
                    action_type, 
                    priority, 
                    problem, 
                    obj, 
                    st.session_state['partners'], 
                    st.session_state['activities']
                )
                st.download_button(
                    label="⬇️ Download Now",
                    data=pdf_bytes,
                    file_name=f"Concept_{title}.pdf",
                    mime="application/pdf"
                )
                st.success("PDF Ready!")
            except Exception as e:
                st.error(f"Error: {e}")