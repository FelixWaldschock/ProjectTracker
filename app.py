import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import time

# Import local utils
from utils import data_handler, analytics, pdf_generator

st.set_page_config(page_title="ProjectTracker", layout="wide", page_icon="📊")

# --- CSS LOAD ---
def local_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass

local_css("assets/style.css")

# --- SESSION STATE FOR EDITING ---
if 'edit_project_id' not in st.session_state:
    st.session_state.edit_project_id = None

# --- DATA LOAD ---
projects_data = data_handler.get_projects()
entries_data = data_handler.get_entries()
active_timer = data_handler.get_active_timer()

df_projects = analytics.get_projects_df(projects_data)
df_entries = analytics.get_entries_df(entries_data)

# --- HELPERS ---
def get_active_project_options():
    if not projects_data: return {}
    return {p['name']: p['id'] for p in projects_data if not p.get('is_archived', False)}

def get_default_project_index(options_map):
    if not projects_data: return 0
    default_id = next((p['id'] for p in projects_data if p.get('is_default', False)), None)
    if default_id:
        name = next((k for k, v in options_map.items() if v == default_id), None)
        if name:
            try: return list(options_map.keys()).index(name)
            except ValueError: return 0
    return 0

def parse_duration_input(user_input):
    if not user_input: return 0.0, "", None
    user_input = str(user_input).strip().lower()
    try:
        if ":" in user_input:
            parts = user_input.split(":")
            return int(parts[0]) + (int(parts[1]) / 60), f"{parts[0]}h {parts[1]}m", None
        elif user_input.endswith('m'):
            mins = float(user_input.replace('m', ''))
            return mins / 60, f"{int(mins)}m", None
        else:
            val = float(user_input)
            h = int(val)
            m = int((val - h) * 60)
            return val, f"{h}h {m}m", None
    except ValueError:
        return 0.0, "", "Invalid format"

project_map = get_active_project_options()

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.title("ProjectTracker")
    st.caption("v1.0")
    st.divider()
    page = st.radio("Navigate", ["Dashboard", "Time Tracking", "Expenses & Travel", "Projects", "Data Manager"], label_visibility="collapsed")
    st.divider()
    if active_timer:
        st.success("⏱️ Timer Running")
    else:
        st.caption("No active timer")

# ==========================================
# PAGE: DASHBOARD
# ==========================================
if page == "Dashboard":
    # --- FIX: Add spacing to prevent overlap with top toolbar ---
    st.write("") 
    st.write("")
    col_h1, col_h2 = st.columns([3, 2])
    with col_h1: st.title("📊 Analytics")
    with col_h2:
        d_range = st.date_input("Filter Date Range", value=(date.today() - timedelta(days=30), date.today()), format="DD.MM.YYYY")
    
    # --- NEW: Project Filter ---
    all_project_names = [p['name'] for p in projects_data if not p.get('is_archived', False)]
    selected_projects = st.multiselect("Filter by Project", options=all_project_names, default=None, placeholder="Select projects... (Leave empty for all)")

    # 1. Filter by Date
    filtered_df = df_entries.copy()
    if len(d_range) == 2:
        filtered_df = analytics.filter_by_date(df_entries, d_range[0], d_range[1])
    else:
        st.warning("Please select a valid date range")

    # Prepare the projects reference DF (Default to all)
    display_projects_df = df_projects.copy()

    # 2. Filter by Project (if user selected any)
    if selected_projects:
        # Get IDs for the selected names
        selected_ids = [p['id'] for p in projects_data if p['name'] in selected_projects]
        
        # Filter the ENTRIES
        if not filtered_df.empty:
            filtered_df = filtered_df[filtered_df['project_id'].isin(selected_ids)]
        
        # --- FIX: Also Filter the PROJECTS list ---
        # This prevents unselected projects from appearing with "0" values
        display_projects_df = display_projects_df[display_projects_df['id'].isin(selected_ids)]

    if not filtered_df.empty:
        # Pass the FILTERED projects list here
        summary_df = analytics.calculate_grouped_kpis(filtered_df, display_projects_df)
        
        if not summary_df.empty:
            m1, m2 = st.columns(2)
            # Safe sum
            total_hours = summary_df['Total Hours'].sum() if 'Total Hours' in summary_df else 0
            total_cost = summary_df['Total Cost'].sum() if 'Total Cost' in summary_df else 0
            
            m1.metric("Total Hours", f"{total_hours:.2f} h")
            m2.metric("Total Costs", f" CHF{total_cost:,.2f}")
            st.divider()
            
            st.subheader("Project Comparison")
            fig = analytics.plot_project_breakdown(summary_df)
            if fig: st.plotly_chart(fig, use_container_width=True)
                
            st.subheader("Details & Export")
            st.dataframe(summary_df, hide_index=True, use_container_width=True)
            
            st.write("#### 📄 PDF Export")
            c_exp1, c_exp2 = st.columns([3, 1])
            with c_exp1: p_to_export = st.selectbox("Select Project to Export", summary_df['name'].unique())
            with c_exp2:
                st.write("")
                st.write("")
                if st.button("Generate PDF", use_container_width=True):
                    # Helper to safely get data
                    p_row = display_projects_df[display_projects_df['name'] == p_to_export]
                    stats_row = summary_df[summary_df['name'] == p_to_export]
                    
                    if not p_row.empty and not stats_row.empty:
                        p_data = p_row.iloc[0]
                        p_stats = stats_row.iloc[0]
                        p_entries = filtered_df[filtered_df['project_id'] == p_data['id']].sort_values(by="date", ascending=False)
                        
                        stats_dict = {
                            "hours": p_stats.get('Total Hours', 0), 
                            "expenses": p_stats.get('Expenses', 0), 
                            "travel": p_stats.get('Travel Cost', 0), 
                            "total_cost": p_stats.get('Total Cost', 0)
                        }
                        pdf_bytes = pdf_generator.generate_project_pdf(p_to_export, p_data['client'], stats_dict, p_entries)
                        st.download_button("⬇️ Download PDF", pdf_bytes, f"{p_to_export}_Report.pdf", 'application/pdf')
        else:
            st.info("No summary data generated for the selected criteria.")
    else:
        st.info("No data found for the selected period/project.")
# ==========================================
# PAGE: TIME TRACKING
# ==========================================
elif page == "Time Tracking":
    st.title("⏱️ Time Tracking")
    if not project_map:
        st.warning("No active projects.")
    else:
        tab_live, tab_manual = st.tabs(["🔴 Live Timer", "📝 Manual Entry"])
        def_idx = get_default_project_index(project_map)
        
        with tab_live:
            if active_timer:
                start_dt = datetime.fromisoformat(active_timer['start_time'])
                elapsed = datetime.now() - start_dt
                hours, remainder = divmod(elapsed.seconds, 3600)
                minutes, _ = divmod(remainder, 60)
                st.info(f"Started: {start_dt.strftime('%H:%M')}")
                st.markdown(f"### ⏱️ {hours:02d}:{minutes:02d}")
                
                if st.button("⏹️ STOP", type="primary"):
                    # --- CALCULATION FIX ---
                    # 1. Calculate hours
                    final_hours = round(elapsed.total_seconds() / 3600, 2)
                    
                    # 2. Get Hourly Rate
                    p_data = next((p for p in projects_data if p['id'] == active_timer['project_id']), None)
                    rate = p_data.get('hourly_rate', 0.0) if p_data else 0.0
                    
                    # 3. Calculate Cost
                    final_cost = round(final_hours * rate, 2)
                    
                    data_handler.add_entry("Time", {
                        "project_id": active_timer['project_id'], 
                        "date": start_dt.strftime("%Y-%m-%d"),
                        "start_time": start_dt.strftime("%H:%M"), 
                        "end_time": datetime.now().strftime("%H:%M"),
                        "value": final_hours, 
                        "cost": final_cost, 
                        "description": active_timer.get('description', '')
                    })
                    data_handler.stop_timer()
                    st.rerun()
            else:
                with st.form("live_t"):
                    s_proj = st.selectbox("Project", list(project_map.keys()), index=def_idx)
                    s_desc = st.text_input("Description")
                    if st.form_submit_button("▶️ Start Timer"):
                        data_handler.start_timer(project_map[s_proj], s_desc)
                        st.rerun()
        
        with tab_manual:
            entry_mode = st.radio("Input Mode", ["Duration (e.g. 1:30)", "Start/End Time"], horizontal=True)
            with st.form("man_t"):
                m_proj = st.selectbox("Project", list(project_map.keys()), index=def_idx)
                m_date = st.date_input("Date")
                final_val = 0.0
                if entry_mode.startswith("Duration"):
                    d_in = st.text_input("Duration", placeholder="1:30 or 1.5")
                    if d_in:
                        v, s, e = parse_duration_input(d_in)
                        if e: st.error(e)
                        else: final_val = v
                else:
                    c1, c2 = st.columns(2)
                    t1 = c1.time_input("Start", value=datetime.strptime("09:00", "%H:%M").time())
                    t2 = c2.time_input("End", value=datetime.strptime("17:00", "%H:%M").time())
                    if t2 > t1: final_val = (datetime.combine(date.today(), t2) - datetime.combine(date.today(), t1)).total_seconds() / 3600
                m_desc = st.text_area("Description")
                
                if st.form_submit_button("Log Entry"):
                    if final_val > 0:
                        # --- CALCULATION FIX ---
                        project_id = project_map[m_proj]
                        p_data = next((p for p in projects_data if p['id'] == project_id), None)
                        rate = p_data.get('hourly_rate', 0.0) if p_data else 0.0
                        cost_calc = round(final_val * rate, 2)
                        
                        data_handler.add_entry("Time", {
                            "project_id": project_id, 
                            "date": m_date.strftime("%Y-%m-%d"), 
                            "value": round(final_val, 2), 
                            "cost": cost_calc, 
                            "description": m_desc
                        })
                        st.success("Logged!")
                        time.sleep(1)
                        st.rerun()

# ==========================================
# PAGE: EXPENSES & TRAVEL
# ==========================================
elif page == "Expenses & Travel":
    st.title("💸 Expenses & Travel")
    if not project_map: st.warning("No projects.")
    else:
        def_idx = get_default_project_index(project_map)
        tab1, tab2 = st.tabs(["Expense", "Travel"])
        with tab1:
            with st.form("exp_f"):
                ep = st.selectbox("Project", list(project_map.keys()), index=def_idx)
                c1, c2 = st.columns(2)
                amt = c1.number_input("Amount ( CHF)", min_value=0.01)
                cat = c2.selectbox("Category", ["Meals", "Hardware", "Software", "Office", "Other"])
                desc = st.text_input("Description")
                edt = st.date_input("Date")
                if st.form_submit_button("Save Expense"):
                    data_handler.add_entry("Expense", {"project_id": project_map[ep], "date": edt.strftime("%Y-%m-%d"), "value": 1, "cost": amt, "category": cat, "description": desc})
                    st.success("Saved!")
        with tab2:
            with st.form("trav_f"):
                tp = st.selectbox("Project", list(project_map.keys()), index=def_idx)
                td = st.date_input("Date")
                c1, c2 = st.columns(2)
                tkm = c1.number_input("Distance (km)", min_value=1.0)
                p_data_curr = next((p for p in projects_data if p['id'] == project_map[tp]), None)
                rate = p_data_curr.get('travel_rate', 0.5) if p_data_curr else 0.5
                c2.metric("Rate", f" CHF{rate}/km")
                torg = st.text_input("Origin")
                tdst = st.text_input("Destination")
                if st.form_submit_button("Log Travel"):
                    data_handler.add_entry("Travel", {"project_id": project_map[tp], "date": td.strftime("%Y-%m-%d"), "value": tkm, "cost": tkm * rate, "origin": torg, "destination": tdst, "description": f"Trip: {torg} -> {tdst}"})
                    st.success("Logged!")

# ==========================================
# PAGE: PROJECTS (MANAGEMENT)
# ==========================================
elif page == "Projects":
    st.title("📂 Project Management")
    
    # --- Create New ---
    with st.expander("➕ Create New Project"):
        with st.form("new_p"):
            c1, c2 = st.columns(2)
            n = c1.text_input("Project Name")
            cl = c2.text_input("Client")
            b = c1.number_input("Budget ( CHF)", value=1000)
            hr = c2.number_input("Hourly Rate ( CHF)", value=100.0)
            tr = st.number_input("Travel Rate ( CHF/km)", value=0.60)
            if st.form_submit_button("Create Project"):
                if n:
                    data_handler.add_project(n, cl, b, hr, tr)
                    st.success("Created!")
                    st.rerun()
                else: st.error("Name required")
    
    st.divider()
    
    # --- List & Manage ---
    st.subheader("Existing Projects")
    
    if projects_data:
        active = [p for p in projects_data if not p.get('is_archived')]
        archived = [p for p in projects_data if p.get('is_archived')]
        
        for p in active:
            # CHECK IF EDIT MODE IS ACTIVE FOR THIS PROJECT
            if st.session_state.edit_project_id == p['id']:
                with st.container():
                    st.info(f"✏️ Editing: {p['name']}")
                    with st.form(f"edit_form_{p['id']}"):
                        c1, c2 = st.columns(2)
                        e_name = c1.text_input("Name", value=p['name'])
                        e_client = c2.text_input("Client", value=p['client'])
                        
                        c3, c4, c5 = st.columns(3)
                        e_budget = c3.number_input("Budget", value=float(p['budget']))
                        e_hr = c4.number_input("Hourly Rate", value=float(p.get('hourly_rate', 0)))
                        e_tr = c5.number_input("Travel Rate", value=float(p.get('travel_rate', 0)))
                        
                        col_save, col_cancel = st.columns([1, 4])
                        if col_save.form_submit_button("💾 Save Changes", type="primary"):
                            data_handler.update_project(p['id'], e_name, e_client, e_budget, e_hr, e_tr)
                            st.session_state.edit_project_id = None
                            st.rerun()
                    
                    if st.button("Cancel Edit", key=f"cancel_{p['id']}"):
                        st.session_state.edit_project_id = None
                        st.rerun()

            else:
                # NORMAL DISPLAY MODE
                with st.container():
                    c1, c2, c3, c4, c5, c6 = st.columns([3, 1, 0.8, 0.8, 0.8, 0.8])
                    
                    name_str = f"**{p['name']}**"
                    if p.get('is_default'): name_str += " ⭐"
                    c1.markdown(name_str)
                    c1.caption(f"Client: {p['client']}")
                    
                    c2.caption(f"Travel:  CHF{p.get('travel_rate', 0.5)}/km")
                    
                    # Buttons
                    if not p.get('is_default'):
                        if c3.button("Default", key=f"def_{p['id']}"):
                            data_handler.update_project_status(p['id'], 'set_default')
                            st.rerun()
                    else:
                        c3.write("⭐")

                    # EDIT BUTTON
                    if c4.button("Edit", key=f"edit_{p['id']}"):
                        st.session_state.edit_project_id = p['id']
                        st.rerun()

                    if c5.button("Archive", key=f"arch_{p['id']}"):
                        data_handler.update_project_status(p['id'], 'archive')
                        st.rerun()
                        
                    if c6.button("Delete", key=f"del_{p['id']}", type="primary"):
                        data_handler.delete_project(p['id'])
                        st.rerun()
                    st.markdown("---")
        
        if archived:
            with st.expander(f"🗄️ Archived Projects ({len(archived)})"):
                for p in archived:
                    c1, c2, c3 = st.columns([4, 1, 1])
                    c1.write(f"~~{p['name']}~~")
                    if c2.button("Unarchive", key=f"unarch_{p['id']}"):
                        data_handler.update_project_status(p['id'], 'archive')
                        st.rerun()
                    if c3.button("Delete", key=f"del_arch_{p['id']}"):
                        data_handler.delete_project(p['id'])
                        st.rerun()
    else:
        st.info("No projects yet.")

# ==========================================
# PAGE: DATA MANAGER
# ==========================================
elif page == "Data Manager":
    st.title("📝 Data Manager")
    
    st.markdown("""
    **Manage your raw data here.**
    > ⚠️ **Note:** If you manually change hours here, the cost is NOT automatically updated. 
    Use the **Recalculate** button below to sync costs with current hourly rates.
    """)
    
    if not df_entries.empty:
        # EDITOR
        edited = st.data_editor(df_entries, num_rows="dynamic", use_container_width=True, key="editor", column_config={
            "project_id": st.column_config.NumberColumn("Project ID", min_value=1, step=1),
            "type": st.column_config.SelectboxColumn("Type", options=["Time", "Expense", "Travel"])
        })
        
        c_save, c_recalc = st.columns([1, 1])
        
        # SAVE BUTTON
        if c_save.button("💾 Save Changes", type="primary"):
            data_handler.update_entries_from_df(edited)
            st.success("Updated!")
            time.sleep(1)
            st.rerun()

        # RECALCULATE BUTTON (FIXES OLD DATA)
        if c_recalc.button("🔄 Recalculate All Costs"):
            count = 0
            # Get latest entries (in case they edited but didn't save yet, we use the session state df if possible, but safer to use raw data)
            # We will use the 'edited' dataframe to perform calculations on current view
            
            temp_df = edited.copy()
            for index, row in temp_df.iterrows():
                if row['type'] == 'Time':
                    # Find project rate
                    proj = next((p for p in projects_data if p['id'] == row['project_id']), None)
                    if proj:
                        new_cost = round(row['value'] * proj.get('hourly_rate', 0), 2)
                        if new_cost != row['cost']:
                            temp_df.at[index, 'cost'] = new_cost
                            count += 1
            
            if count > 0:
                data_handler.update_entries_from_df(temp_df)
                st.success(f"Recalculated costs for {count} entries based on current project rates.")
                time.sleep(1.5)
                st.rerun()
            else:
                st.info("All costs match current rates.")

    else:
        st.info("No data entries to edit.")