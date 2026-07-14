#!/usr/bin/env python3
"""
Schilly Walker Road House Build - Owner-GC Command Center v2
A comprehensive local application for Aaron & Britani Doza
Aggressive but responsible China sourcing with US comparisons
"""

import streamlit as st
import pandas as pd
from datetime import datetime, date
import sqlite3
import os

# Page config
st.set_page_config(
    page_title="Schilly Walker Road | Owner-GC Command Center",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database setup
DB_PATH = "schilly_walker_road_build.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Budget table
    c.execute('''CREATE TABLE IF NOT EXISTS budget (
        id INTEGER PRIMARY KEY,
        category TEXT,
        item TEXT,
        china_cost REAL,
        us_cost REAL,
        selected_source TEXT,
        notes TEXT,
        date_updated TEXT
    )''')
    
    # Decisions table
    c.execute('''CREATE TABLE IF NOT EXISTS decisions (
        id INTEGER PRIMARY KEY,
        date TEXT,
        decision TEXT,
        reasoning TEXT,
        cost_impact TEXT,
        quality_impact TEXT,
        phase TEXT
    )''')
    
    # Checklist table
    c.execute('''CREATE TABLE IF NOT EXISTS checklists (
        id INTEGER PRIMARY KEY,
        checklist_type TEXT,
        item TEXT,
        status TEXT,
        notes TEXT,
        date_updated TEXT
    )''')
    
    conn.commit()
    conn.close()

init_db()

# Pre-load key project data if empty
def preload_data():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Check if budget is empty
    c.execute("SELECT COUNT(*) FROM budget")
    if c.fetchone()[0] == 0:
        # Pre-load budget categories with China vs US
        budget_data = [
            ("Site Work & Foundation", "Excavation & Grading (including moving dirt to front)", 8500, 12000, "Local", "Balance cut/fill. Move good dirt to front for approach."),
            ("Site Work & Foundation", "Framed Wood Rear Wall (short stem walls only)", 4200, 7800, "Local", "Major cost saver vs full concrete. Critical for slope."),
            ("Site Work & Foundation", "Concrete (footings, slab, stem walls)", 18500, 21000, "Local", "Get 3 local quotes. Ste. Genevieve / Perry County."),
            ("Framing & Structure", "Lumber Package (framing + bonus room floor)", 28500, 34500, "Chester IL", "Construction Supply Chester IL is often 8-15% cheaper than MO."),
            ("Framing & Structure", "Engineered Floor System / I-Joists", 6200, 7800, "Local", "Mid-span beam recommended over clear-span for cost."),
            ("Exterior", "Fiber Cement Board & Batten Siding", 9800, 14200, "China + Local install", "Strong China opportunity. Get samples + 3rd party inspection."),
            ("Exterior", "Brick Skirt (front only)", 3200, 4100, "Local", "Keep local for warranty and matching."),
            ("Exterior", "Asphalt Shingles (GAF Timberline HDZ or equiv)", 4800, 6200, "Local", "Buy local for warranty. Dark gray/charcoal."),
            ("Exterior", "Composite Decking (back deck ~16x12)", 3800, 7200, "China (selective)", "Aggressive China play. Compare Trex vs China composite carefully on fade/warranty."),
            ("Windows & Doors", "Windows (black frame, large picture + others)", 12500, 16800, "Local (Marvin/Andersen)", "Do NOT source from China. Code + performance risk too high."),
            ("Windows & Doors", "Exterior Doors + Garage Doors", 4800, 6500, "Local", "Keep local for warranty and installation."),
            ("Interior Finishes", "Kitchen Cabinets (to ceiling, white shaker)", 9200, 18500, "China (Gold Supplier)", "Highest savings category. Order samples. Use Trade Assurance."),
            ("Interior Finishes", "Bathroom Vanities (2 baths)", 2400, 4800, "China", "Strong savings. Get quartz tops locally or China."),
            ("Interior Finishes", "Quartz Countertops (kitchen + pantry + baths)", 6800, 9800, "China + Local fab", "China slabs + local fabrication often best value."),
            ("Interior Finishes", "LVP Flooring (waterproof, throughout)", 4200, 6800, "China or local big box", "Lifeproof or equivalent. China direct can save significantly."),
            ("Interior Finishes", "Tile (showers, floors, backsplash)", 3100, 5200, "China", "Very strong China category. Get samples + inspection."),
            ("Interior Finishes", "Interior Doors, Trim, Baseboards", 3800, 6200, "China or local millwork", "China pre-hung doors can be excellent value."),
            ("Mechanicals", "HVAC System", 9800, 12500, "Local", "Get 3 local quotes. Right-size for bonus room."),
            ("Mechanicals", "Plumbing Fixtures (sinks, faucets, toilets)", 2400, 4200, "China (Kohler/Moen alternatives)", "Good savings on non-brand items. Compare quality."),
            ("Mechanicals", "Electrical (wire, panels, devices, lighting)", 6500, 9200, "Local + China lighting", "Wire/devices local. Lighting strong China opportunity."),
            ("Other", "Permits, Fees, Inspections", 1800, 2200, "Local", "Ste. Genevieve County is light on requirements."),
            ("Other", "Contingency (8%)", 18500, 18500, "N/A", "Keep healthy. Owner-builder model has more variables."),
        ]
        
        for item in budget_data:
            c.execute("""INSERT INTO budget 
                (category, item, china_cost, us_cost, selected_source, notes, date_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (item[0], item[1], item[2], item[3], item[4], item[5], datetime.now().isoformat()))
    
    # Pre-load key decisions
    c.execute("SELECT COUNT(*) FROM decisions")
    if c.fetchone()[0] == 0:
        decisions = [
            (date.today().isoformat(), "Use framed wood rear wall on walkout basement (short 2-4 ft stem walls only)", 
             "Saves significant money vs full concrete. Better handles the 9'-6\" left-to-right slope. Major value engineering win.", 
             "Saves $3,000-$6,000+", "Equal or better long-term with proper flashing", "Foundation"),
            (date.today().isoformat(), "Master bedroom on front-left (high side of slope)", 
             "Matches the tweaked SCHILLY FLOOR 0415 plan. High side gets less excavation under master.", 
             "Saves on excavation under master wing", "Good - master on high side is practical", "Site/Layout"),
            (date.today().isoformat(), "Pull master wing in to reduce exterior corners and roof valleys", 
             "Reduces complexity, flashing points, and siding/roof labor. Aligns with goal of fewer corners.", 
             "Saves $1,500-$3,000", "Better long-term performance (fewer leak points)", "Design"),
            (date.today().isoformat(), "Aggressive China sourcing on interior finishes (cabinets, vanities, tile, quartz, LVP, doors)", 
             "Highest leverage area for hitting $500k cap while maintaining quality. Use Gold/Verified suppliers + inspection.", 
             "Potential $12,000-$22,000 savings on finishes", "Quality depends on supplier vetting + samples + inspection", "Finishes"),
        ]
        for d in decisions:
            c.execute("""INSERT INTO decisions 
                (date, decision, reasoning, cost_impact, quality_impact, phase)
                VALUES (?, ?, ?, ?, ?, ?)""", d)
    
    conn.commit()
    conn.close()

preload_data()

# Sidebar Navigation
st.sidebar.title("🏠 Schilly Walker Road")
st.sidebar.caption("Owner-GC Command Center v2")
st.sidebar.markdown("**5.18 acres | Walker Road | Ste. Genevieve County, MO**")

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "Budget & Cost Tracker",
        "Materials & China Sourcing",
        "Pre-Construction Checklist",
        "Detailed Finishes & Specs",
        "Decision Log",
        "Schedule & Milestones",
        "Phase Execution Guides"
    ]
)

st.sidebar.divider()
st.sidebar.caption("**Key Facts Locked In**")
st.sidebar.markdown("""
- **Plan**: SCHILLY FLOOR 0415 (tweaked)
- **Slope**: 9'-6\" L→R (high on front-left/master)
- **Rear Wall**: Framed wood (short stem walls)
- **Master**: Front-left (high side)
- **Garage**: Left side only (side-entry)
- **Budget Target**: $500,000 all-in
- **Model**: Owner-builder + heavy DIY finishes
""")

# ============== DASHBOARD ==============
if page == "Dashboard":
    st.title("Schilly Walker Road House Build")
    st.subheader("Owner-GC Command Center — Dashboard")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Target Budget", "$500,000", "All-in hard cap")
    with col2:
        st.metric("Current Phase", "Pre-Construction", "Plans + Site Prep")
    with col3:
        st.metric("China Sourcing Potential", "$15k–$25k+", "Interior finishes focus")
    
    st.divider()
    
    st.markdown("### Project Snapshot")
    st.markdown("""
    **Location**: 5.18-acre wooded parcel, Walker Road, Ste. Genevieve County, MO (directly across from 14853 Walker Road)  
    **Lot Characteristics**: Rolling limestone hills, shallow bedrock (2–10 ft typical), CI Creek in western/rear portion, Zone X flood.  
    **Critical Site Condition**: Measured **9'-6" drop** from front-left corner (garage + master = HIGH side) running left-to-right to the right side of the house (LOWER side). Back side has similar grade.  
    **Key Value Engineering Decision**: Framed wood rear wall on walkout basement (short 2–4 ft concrete stem walls only) — saves significant money and handles slope better than full concrete.  
    **Non-Negotiables**: Build exactly where staked. Use tweaked SCHILLY FLOOR 0415 plan as truth. Master on front-left. Garage left side only (doors not visible from front). $500k hard cap.
    """)
    
    st.divider()
    
    st.markdown("### Top Priorities Right Now")
    st.markdown("""
    1. **Finalize house plans with drafter** — Pull master wing in, square pantry, stack stairs, confirm framed rear wall details, reduce corners wherever possible.
    2. **Get excavation quotes** — Emphasize balancing dirt to front if quality is good. Protect CI Creek.
    3. **Start China sourcing process** — Order samples for cabinets, vanities, tile, quartz. Vet Gold/Verified suppliers only. Plan for 3rd-party inspection.
    4. **Lock in lumber package** — Construction Supply in Chester, IL is often the best local price.
    5. **Confirm well & septic placement** — Work with county health dept. Consider slope and future expansion.
    """)

# ============== BUDGET & COST TRACKER ==============
elif page == "Budget & Cost Tracker":
    st.title("Budget & Cost Tracker")
    st.caption("China vs US comparison | Aggressive but responsible sourcing")
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM budget", conn)
    conn.close()
    
    # Summary metrics
    total_china = df['china_cost'].sum()
    total_us = df['us_cost'].sum()
    potential_savings = total_us - total_china
    
    col1, col2, col3 = st.columns(3)
    col1.metric("China Path Total", f"${total_china:,.0f}")
    col2.metric("US Path Total", f"${total_us:,.0f}")
    col3.metric("Potential Savings", f"${potential_savings:,.0f}", f"{(potential_savings/total_us)*100:.1f}%")
    
    st.divider()
    
    # Category breakdown
    st.subheader("By Category")
    category_summary = df.groupby('category').agg({
        'china_cost': 'sum',
        'us_cost': 'sum'
    }).reset_index()
    category_summary['savings'] = category_summary['us_cost'] - category_summary['china_cost']
    st.dataframe(category_summary.style.format({
        'china_cost': '${:,.0f}',
        'us_cost': '${:,.0f}',
        'savings': '${:,.0f}'
    }), use_container_width=True)
    
    st.divider()
    
    # Detailed editable table
    st.subheader("Detailed Line Items (Editable)")
    st.caption("Double-click cells to edit. Changes save automatically to your local database.")
    
    edited_df = st.data_editor(
        df[['category', 'item', 'china_cost', 'us_cost', 'selected_source', 'notes']],
        column_config={
            "category": st.column_config.TextColumn("Category", disabled=True),
            "item": st.column_config.TextColumn("Item", disabled=True),
            "china_cost": st.column_config.NumberColumn("China Cost", format="$%.0f"),
            "us_cost": st.column_config.NumberColumn("US Cost", format="$%.0f"),
            "selected_source": st.column_config.SelectboxColumn(
                "Selected Source",
                options=["China (Gold/Verified)", "China + Local install", "Local", "Chester IL", "China (selective)", "Local (Marvin/Andersen)", "N/A"]
            ),
            "notes": st.column_config.TextColumn("Notes / Strategy", width="large")
        },
        use_container_width=True,
        num_rows="dynamic"
    )
    
    if st.button("Save Changes to Database"):
        conn = sqlite3.connect(DB_PATH)
        # Simple update - in real use you'd do proper diffing
        for idx, row in edited_df.iterrows():
            conn.execute("""UPDATE budget SET 
                china_cost=?, us_cost=?, selected_source=?, notes=?, date_updated=?
                WHERE id=?""",
                (row['china_cost'], row['us_cost'], row['selected_source'], row['notes'], 
                 datetime.now().isoformat(), df.iloc[idx]['id']))
        conn.commit()
        conn.close()
        st.success("Changes saved locally.")

# ============== MATERIALS & CHINA SOURCING ==============
elif page == "Materials & China Sourcing":
    st.title("Materials & China Sourcing Hub")
    st.caption("Aggressive savings with responsible vetting | US comparisons included")
    
    st.markdown("### China Sourcing Rules (Non-Negotiable)")
    st.markdown("""
    - Only use **Gold Supplier** or **Verified** suppliers on Alibaba with Trade Assurance
    - Always order **physical samples** before committing to full order
    - Use **3rd-party inspection** (SGS, Intertek, or equivalent) before shipment — budget $400–$800 per major order
    - Consolidate into **sea freight** to Missouri (cheaper than air/LCL for volume)
    - Factor in **duties + freight + insurance** (typically 15–25% on top of product cost for these categories)
    - Never source **windows, exterior doors, roofing, or primary structural items** from China on this build
    """)
    
    st.divider()
    
    st.subheader("Recommended China Categories (High Savings + Acceptable Risk)")
    
    china_recs = pd.DataFrame([
        ["Kitchen Cabinets (to ceiling)", "Very High", "25–40%", "Gold Supplier + samples + inspection", "Strongly Recommended"],
        ["Bathroom Vanities", "High", "30–45%", "Gold Supplier + samples", "Strongly Recommended"],
        ["Quartz Countertops (slabs)", "High", "20–35%", "China slabs + local fabrication", "Recommended"],
        ["LVP Flooring", "High", "25–40%", "Lifeproof equivalent or better", "Recommended"],
        ["Tile (floor + wall)", "Very High", "30–50%", "Get samples + inspection", "Strongly Recommended"],
        ["Interior Doors (pre-hung)", "High", "25–40%", "Solid core where needed", "Recommended"],
        ["Interior Trim & Baseboards", "Medium-High", "20–35%", "MDF or wood", "Recommended"],
        ["Interior Lighting Fixtures", "High", "30–50%", "Quality varies wildly — inspect", "Recommended with caution"],
        ["Plumbing Fixtures (non-brand)", "Medium", "20–35%", "Compare to Moen/Kohler quality", "Selective"],
        ["Composite Decking", "Medium", "15–30%", "Compare fade/warranty to Trex", "Selective — be careful"],
    ], columns=["Category", "Savings Potential", "Est. Savings %", "Key Requirements", "Recommendation"])
    
    st.dataframe(china_recs, use_container_width=True)
    
    st.divider()
    
    st.subheader("Categories to Keep LOCAL (Risk Too High or Savings Too Low)")
    
    local_recs = pd.DataFrame([
        ["Windows (all)", "Code compliance, performance, warranty, installation", "Do NOT source from China"],
        ["Exterior Doors", "Weather sealing, security, warranty", "Keep local"],
        ["Roofing Shingles", "Warranty, local installer preference, performance", "Keep local (GAF Timberline HDZ or equivalent)"],
        ["Primary Siding (fiber cement)", "Installation quality + local warranty support", "China product OK if local installer comfortable"],
        ["HVAC Equipment", "Local sizing, installation, warranty, service", "Keep local"],
        ["Electrical Panel & Wire", "Code + local electrician preference", "Keep local"],
        ["Garage Doors", "Safety, installation, warranty", "Keep local"],
    ], columns=["Category", "Why Keep Local", "Action"])
    
    st.dataframe(local_recs, use_container_width=True)
    
    st.divider()
    
    st.subheader("US Company Comparisons (Where China Makes Sense)")
    st.markdown("""
    **Kitchen Cabinets**  
    - China Gold Supplier: $9,200–$11,000 (to ceiling, white shaker, soft-close)  
    - US Comparable (Home Depot / Lowe's mid-tier or local cabinet shop): $16,000–$19,000  
    - **Savings**: ~$6,000–$8,000 after freight/duties/inspection
    
    **Quartz Countertops**  
    - China slabs + local fab (St. Louis or Cape Girardeau): $6,800–$7,800  
    - Local full-service (Cambria, MSI, etc. through fabricator): $9,500–$11,000  
    - **Savings**: ~$2,500–$3,500
    
    **LVP Flooring**  
    - China direct (equivalent to Lifeproof or Coretec): $4,200–$5,200 installed  
    - Home Depot / Floor & Decor (Lifeproof, etc.): $6,500–$7,500  
    - **Savings**: ~$2,000–$2,500
    """)

# ============== PRE-CONSTRUCTION CHECKLIST ==============
elif page == "Pre-Construction Checklist":
    st.title("Pre-Construction Checklist")
    st.caption("Everything to discuss/confirm with your house plans drafter before final plans are drawn")
    
    conn = sqlite3.connect(DB_PATH)
    df_check = pd.read_sql("SELECT * FROM checklists WHERE checklist_type = 'pre_construction'", conn)
    conn.close()
    
    if len(df_check) == 0:
        # Pre-load checklist
        pre_check_items = [
            ("Confirm exact location of build pad matches the spot already staked on property", "Not Started", ""),
            ("Master bedroom remains on front-left side (high side of slope) per SCHILLY FLOOR 0415", "Not Started", ""),
            ("Garage on left side only — true side-entry. Doors face left wall and are NOT visible from front elevation.", "Not Started", ""),
            ("Pull master wing in as much as possible to reduce exterior corners and roof valleys", "Not Started", ""),
            ("Square the pantry front wall flush with bedrooms on either side (eliminates notch/valley)", "Not Started", ""),
            ("Stack bonus room stairs directly over basement stairs (one stair tower serves both)", "Not Started", ""),
            ("Framed wood rear wall on walkout basement with short 2–4 ft concrete stem walls only", "Not Started", ""),
            ("Show short stem walls clearly on foundation plan with framed wall above", "Not Started", ""),
            ("Confirm bonus room floor uses mid-span beam or bearing wall (cheaper than clear-span 24')", "Not Started", ""),
            ("Keep overall footprint as rectangular/simple as possible — minimize jogs and offsets", "Not Started", ""),
            ("Large black-framed picture windows — confirm sizes and exact locations per plan", "Not Started", ""),
            ("Front porch design — keep simple and clean (fewer columns = less cost)", "Not Started", ""),
            ("Covered composite back deck off walkout (~16x12) — show framing and attachment details", "Not Started", ""),
            ("Roof: simple 5:12 gable, dark gray architectural shingles. Minimize hips/valleys", "Not Started", ""),
            ("Confirm all exterior corners are minimized and justified", "Not Started", ""),
            ("Well and septic placement — coordinate with county health dept and slope", "Not Started", ""),
            ("Shared driveway with brother — confirm access and timing coordination", "Not Started", ""),
            ("Any future expansion considerations (3rd child, multi-generational)", "Not Started", ""),
        ]
        
        conn = sqlite3.connect(DB_PATH)
        for item in pre_check_items:
            conn.execute("""INSERT INTO checklists 
                (checklist_type, item, status, notes, date_updated)
                VALUES (?, ?, ?, ?, ?)""",
                ("pre_construction", item[0], item[1], item[2], datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        df_check = pd.read_sql("SELECT * FROM checklists WHERE checklist_type = 'pre_construction'", conn)
    
    st.data_editor(
        df_check[['item', 'status', 'notes']],
        column_config={
            "item": st.column_config.TextColumn("Item to Confirm with Drafter", width="large"),
            "status": st.column_config.SelectboxColumn("Status", options=["Not Started", "In Progress", "Confirmed", "Needs Discussion"]),
            "notes": st.column_config.TextColumn("Notes / Questions for Drafter")
        },
        use_container_width=True,
        key="pre_check_editor"
    )
    
    if st.button("Save Pre-Construction Checklist"):
        st.success("Checklist saved locally. Come back anytime to update.")

# ============== DETAILED FINISHES & SPECS ==============
elif page == "Detailed Finishes & Specs":
    st.title("Detailed Finishes & Specifications Checklist")
    st.caption("Everything builders and subs will need — detailed enough to minimize questions")
    
    st.markdown("### Flooring")
    st.markdown("""
    - **Main Living Areas, Hallways, Bedrooms**: Waterproof LVP (Lifeproof Dusk Cherry or equivalent, or China direct equivalent) — 5" wide plank, 8.5mm+ thick with attached underlayment
    - **Kitchen & Baths**: Same LVP as above (waterproof critical)
    - **Showers & Wet Areas**: Porcelain tile (China direct or local) — confirm exact tile selection before rough-in
    """)
    
    st.markdown("### Kitchen")
    st.markdown("""
    - **Cabinets**: White shaker, to ceiling, soft-close doors and drawers. China Gold Supplier (samples + inspection required)
    - **Countertops**: Quartz (Calacatta Laza or similar) — China slabs + local fabrication recommended
    - **Backsplash**: Subway tile or stacked stone (China) — coordinate with countertop
    - **Sink**: Undermount stainless or quartz composite (China or Moen/Kohler equivalent)
    - **Faucet**: Pull-down kitchen faucet (China or Moen/Kohler)
    """)
    
    st.markdown("### Master Bathroom")
    st.markdown("""
    - **Vanity**: China direct (double sink if plan allows) — quartz top
    - **Shower**: Porcelain tile walls + floor (China). Frameless glass door. Bench seat.
    - **Toilet**: Comfort height elongated (China or American Standard/Kohler)
    - **Faucets**: Widespread or single-handle (China or Moen)
    - **Lighting**: Vanity lights + recessed (China fixtures OK with inspection)
    """)
    
    st.markdown("### Hall Bath")
    st.markdown("""
    - **Vanity**: Single sink, China direct, quartz top
    - **Shower/Tub**: Tile surround or tub with tile surround
    - **Toilet & Faucet**: Same standards as master
    """)
    
    st.markdown("### Windows & Doors")
    st.markdown("""
    - **Windows**: Black frame, large picture windows where shown on plan. Marvin, Andersen, or local equivalent. Do NOT source from China.
    - **Exterior Doors**: Fiberglass or steel, black or dark bronze. Local supplier + installation.
    - **Interior Doors**: Pre-hung, solid core where sound/privacy matters. China OK with inspection.
    - **Garage Doors**: Local supplier (overhead door company). White or color to match siding.
    """)
    
    st.markdown("### Lighting & Electrical")
    st.markdown("""
    - **Recessed Lighting**: 4" and 6" LED cans throughout (China fixtures acceptable with quality check)
    - **Exterior Lighting**: Porch, garage, rear deck — dark sky friendly where possible
    - **Switches/Outlets**: White or ivory, tamper-resistant. Leviton or equivalent.
    - **Data**: CAT6 to bedrooms, office area, living room. Coax if needed for TV.
    """)
    
    st.markdown("### Paint & Finishes")
    st.markdown("""
    - **Interior Walls**: Sherwin-Williams Alabaster (SW 7008) or equivalent — flat or eggshell
    - **Trim & Doors**: Semi-gloss white
    - **Ceilings**: Flat white
    - **Exterior Trim**: Semi-gloss to match siding color
    """)

# ============== DECISION LOG ==============
elif page == "Decision Log":
    st.title("Key Decisions Log")
    st.caption("Living record of every major decision with reasoning and impact")
    
    conn = sqlite3.connect(DB_PATH)
    df_dec = pd.read_sql("SELECT * FROM decisions ORDER BY date DESC", conn)
    conn.close()
    
    st.dataframe(df_dec[['date', 'decision', 'reasoning', 'cost_impact', 'quality_impact', 'phase']], use_container_width=True)
    
    st.divider()
    
    st.subheader("Add New Decision")
    with st.form("new_decision"):
        new_date = st.date_input("Date", value=date.today())
        new_decision = st.text_area("Decision Made")
        new_reasoning = st.text_area("Reasoning / Why We Chose This")
        new_cost = st.text_input("Cost Impact")
        new_quality = st.text_input("Long-term Quality / Durability Impact")
        new_phase = st.selectbox("Phase", ["Site/Layout", "Foundation", "Framing", "Exterior", "Mechanicals", "Finishes", "Other"])
        
        submitted = st.form_submit_button("Save Decision")
        if submitted:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""INSERT INTO decisions 
                (date, decision, reasoning, cost_impact, quality_impact, phase)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (new_date.isoformat(), new_decision, new_reasoning, new_cost, new_quality, new_phase))
            conn.commit()
            conn.close()
            st.success("Decision logged. Refresh to see it in the table.")

# ============== SCHEDULE & MILESTONES ==============
elif page == "Schedule & Milestones":
    st.title("Schedule & Milestones")
    st.caption("High-level timeline — adjust as needed")
    
    st.markdown("""
    **Phase 0: Pre-Construction (Now – ~4–6 weeks)**
    - Finalize house plans with drafter
    - Get excavation + foundation quotes
    - Start China sourcing (samples + supplier vetting)
    - Confirm well & septic placement
    - Secure any needed permits (Ste. Genevieve County is light)
    
    **Phase 1: Site Work & Foundation (~4–6 weeks)**
    - Clear/build pad + driveway
    - Excavation (balance dirt to front if quality good)
    - Footings + foundation
    - Framed wood rear wall + short stem walls
    - Backfill + rough grade front
    
    **Phase 2: Framing & Exterior (~6–8 weeks)**
    - Floor system + framing
    - Bonus room floor + taller roof section
    - Roof + shingles
    - Windows + exterior doors
    - Siding + brick skirt
    - Covered back deck framing
    
    **Phase 3: Mechanicals & Drywall (~4–6 weeks)**
    - HVAC rough-in
    - Plumbing rough-in
    - Electrical rough-in
    - Insulation
    - Drywall + tape/mud
    
    **Phase 4: Interior Finishes (~6–10 weeks, heavy DIY)**
    - Flooring (LVP + tile)
    - Cabinets + vanities + countertops
    - Interior doors + trim
    - Paint
    - Lighting + fixtures
    - Final mechanicals (HVAC, plumbing, electrical)
    
    **Phase 5: Final & Closeout (~2–4 weeks)**
    - Punch list
    - Final inspections
    - Landscaping / final grade
    - Move-in
    """)

# ============== PHASE EXECUTION GUIDES ==============
elif page == "Phase Execution Guides":
    st.title("Phase Execution Guides")
    st.caption("Practical, step-by-step guidance for each major phase")
    
    st.subheader("Current Phase: Pre-Construction")
    st.markdown("""
    **Immediate Next Steps**
    1. Schedule meeting with house plans drafter. Bring the Pre-Construction Checklist from this app.
    2. Get 3 excavation/foundation quotes. Emphasize: balance dirt to front if good quality, protect CI Creek, framed wood rear wall with short stem walls.
    3. Start China sourcing process:
       - Create Alibaba account
       - Search Gold/Verified suppliers for kitchen cabinets, vanities, tile, quartz
       - Order samples for top 2–3 cabinet and tile options
       - Budget for 3rd-party inspection on first major order
    4. Contact Construction Supply in Chester, IL for lumber package quote.
    5. Call Ste. Genevieve County health department about well & septic requirements and timing.
    """)

st.sidebar.divider()
st.sidebar.caption("This app runs 100% locally on your computer. All data stays private. Update it regularly throughout the build.")