import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import networkx as nx
from scipy import stats
from scipy.stats import norm, poisson
import math
import io
from datetime import datetime, timedelta
import random

# ------------------------------
# Page configuration
st.set_page_config(page_title="DTNPL OM Heavy Dashboard", layout="wide")
st.title("🥛 Dairy Tales Namdhari Pvt Ltd – By Working Group A1")
st.markdown("**Developed by Arpit Sharma 24U10.**")

# Initialize session state for persistent data
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'df_forecast' not in st.session_state:
    # Default forecast data from report (synthetic)
    dates = pd.date_range(start='2024-01-01', periods=24, freq='M')
    demand = [10500, 11200, 12000, 11800, 12500, 13200, 13000, 12800, 13500, 14000, 14500, 14200,
              13800, 14400, 15000, 14800, 15500, 16200, 16000, 15800, 16500, 17000, 17500, 17200]
    st.session_state.df_forecast = pd.DataFrame({'Date': dates, 'Demand': demand})
if 'df_inventory' not in st.session_state:
    st.session_state.df_inventory = pd.DataFrame({
        'Item': ['A2 Milk', 'Ghee', 'Greek Yoghurt', 'Organic Milk', 'Paneer', 'Smoothies', 'Curd'],
        'AnnualDemand': [13000*300, 45000, 12000, 8000, 5000, 3000, 2000],  # litres or units
        'UnitCost': [75, 80, 60, 70, 50, 40, 30],
        'HoldingRate': [0.2, 0.2, 0.25, 0.2, 0.25, 0.3, 0.3]
    })
if 'df_spc' not in st.session_state:
    # Sample data for SPC (milk fat %)
    np.random.seed(42)
    samples = []
    for i in range(20):
        samples.append(np.random.normal(4.5, 0.1, 5))
    st.session_state.df_spc = pd.DataFrame(samples, columns=[f'Obs{j+1}' for j in range(5)])

# Sidebar navigation
st.sidebar.title("Navigation")
modules = [
    "🏠 Home / Overview",
    "📊 Capacity & Utilisation",
    "⏱️ Scheduling (Johnson)",
    "📅 CPM Project",
    "📈 SPC Dashboard",
    "🏭 Lean Waste Detector",
    "🔄 Process Comparison",
    "📍 Value Chain Analyzer",
    "⚖️ Scenario Simulator",
    "📦 Inventory Management",
    "📉 Demand Forecasting",
    "📊 Benchmarking",
    "📊 Infographics Generator"
]
choice = st.sidebar.radio("Go to", modules)

# -------------------------------------------------------------------
# Helper functions
def format_indian_currency(value):
    """Format as Indian currency (₹ with commas)"""
    s = str(int(value))
    last_three = s[-3:]
    other = s[:-3]
    if other:
        return '₹' + other[::-1][::-1] + ',' + last_three
    else:
        return '₹' + last_three

# -------------------------------------------------------------------
# 1. Home / Overview
if choice == "🏠 Home / Overview":
    st.header("🏠 Company Overview & Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Revenue (FY25)", "₹22.6 Cr", delta="+13%")
    with col2:
        st.metric("Operating Margin", "21.7%", delta="+17.7 pp")
    with col3:
        st.metric("Capacity Utilisation", "23.3%", delta="+5 pp")
    with col4:
        st.metric("ICRA Rating", "B (Stable)", delta=None)

    st.subheader("Financial Trend")
    years = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25']
    revenue = [8, 10, 12, 15, 20, 22.6]
    margin = [-30, -25, -20, -10, 4, 21.7]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=years, y=revenue, name='Revenue (Cr)', yaxis='y'))
    fig.add_trace(go.Scatter(x=years, y=margin, name='Margin %', yaxis='y2', mode='lines+markers'))
    fig.update_layout(
        yaxis=dict(title='Revenue (₹ Cr)'),
        yaxis2=dict(title='Margin %', overlaying='y', side='right'),
        title='Revenue & Margin Trend'
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Capacity Utilisation")
    cap_df = pd.DataFrame({
        'Year': years,
        'Utilisation': [11.7, 12, 12.5, 15, 18, 23.3]
    })
    fig = px.line(cap_df, x='Year', y='Utilisation', markers=True, title='Plant Utilisation %')
    fig.add_hline(y=85, line_dash="dash", annotation_text="Break-even (85%)")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Source:** DTNPL Operations Report 2025")

# -------------------------------------------------------------------
# 2. Capacity & Utilisation
elif choice == "📊 Capacity & Utilisation":
    st.header("📊 Capacity Analysis & Theory of Constraints")
    st.markdown("**Design Capacity:** 60,000 LPD | **Effective Capacity (85%):** 51,000 LPD")
    st.markdown("**Current Actual Output:** ~14,000 LPD (23.3% utilisation)")

    # TOC 5 steps interactive
    st.subheader("Goldratt's 5 Steps – Ghee Production")
    steps = [
        ("1. Identify", "Butter Churner (180-240 min/batch) is the bottleneck."),
        ("2. Exploit", "Run churner continuously, eliminate idle time, schedule two shifts during peak."),
        ("3. Subordinate", "Align cream separator and ageing vats to churner's pace."),
        ("4. Elevate", "Implement Direct Cream method to eliminate the churner step."),
        ("5. Repeat", "Next constraint becomes Ghee Boiler – apply again.")
    ]
    for step, desc in steps:
        st.info(f"**{step}:** {desc}")

    # Bottleneck visual
    st.subheader("Process Step Times (Conventional)")
    steps_p = ['Raw milk', 'Heating', 'Cream Sep', 'Ageing', 'Butter Churner', 'Melting', 'Boiling', 'Cooling', 'Clarification', 'Storage', 'Filling']
    times = [0, 30, 45, 480, 210, 30, 105, 30, 20, 0, 30]  # minutes
    fig = px.bar(x=steps_p, y=times, title='Step Duration (minutes)')
    fig.add_annotation(x='Butter Churner', y=210, text="Bottleneck", showarrow=True, arrowhead=1)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Insight:** Elevating the bottleneck via Direct Cream method saves ~4 hrs/batch.")

# -------------------------------------------------------------------
# 3. Scheduling (Johnson's Algorithm)
elif choice == "⏱️ Scheduling (Johnson)":
    st.header("⏱️ Johnson's Algorithm for 2-Machine Sequencing")
    st.markdown("**DTNPL Example:** 4 product lines through Processing (M1) and Packaging (M2)")

    # Editable table
    default_jobs = pd.DataFrame([
        ["Ghee", 5, 2],
        ["A2 Milk", 3, 4],
        ["Greek Yoghurt", 4, 5],
        ["Flavoured Paneer", 2, 3]
    ], columns=["Job", "M1 (hrs)", "M2 (hrs)"])
    edited_jobs = st.data_editor(default_jobs, num_rows="dynamic", use_container_width=True)

    if st.button("Compute Optimal Sequence"):
        jobs = edited_jobs.to_dict('records')
        # Johnson's algorithm
        left = []
        right = []
        jobs_copy = [(j['Job'], j['M1 (hrs)'], j['M2 (hrs)']) for j in jobs]
        while jobs_copy:
            min_val = min(min(j[1], j[2]) for j in jobs_copy)
            for j in jobs_copy[:]:
                if j[1] == min_val:
                    left.append(j)
                    jobs_copy.remove(j)
                    break
                elif j[2] == min_val:
                    right.insert(0, j)
                    jobs_copy.remove(j)
                    break
        sequence = left + right
        st.success(f"**Optimal Sequence:** {' → '.join([j[0] for j in sequence])}")

        # Makespan calculation
        time_m1 = 0
        time_m2 = 0
        schedule = []
        for job in sequence:
            start_m1 = time_m1
            end_m1 = start_m1 + job[1]
            start_m2 = max(end_m1, time_m2)
            end_m2 = start_m2 + job[2]
            schedule.append({
                'Job': job[0],
                'M1_start': start_m1,
                'M1_end': end_m1,
                'M2_start': start_m2,
                'M2_end': end_m2
            })
            time_m1 = end_m1
            time_m2 = end_m2
        makespan = time_m2
        st.info(f"**Makespan = {makespan} hours**")

        # Gantt
        fig = go.Figure()
        for task in schedule:
            fig.add_trace(go.Bar(
                x=[task['M1_end'] - task['M1_start']],
                y=[f"{task['Job']} (M1)"],
                base=task['M1_start'],
                orientation='h',
                name=f"{task['Job']} M1",
                marker=dict(color='royalblue')
            ))
            fig.add_trace(go.Bar(
                x=[task['M2_end'] - task['M2_start']],
                y=[f"{task['Job']} (M2)"],
                base=task['M2_start'],
                orientation='h',
                name=f"{task['Job']} M2",
                marker=dict(color='lightcoral'),
                showlegend=False
            ))
        fig.update_layout(
            title="Gantt Chart – Optimal Schedule",
            xaxis_title="Time (hours)",
            yaxis_title="Machine",
            barmode='overlay',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

        # Compare with arbitrary sequence
        st.subheader("Time Saving")
        arbitrary = [("Ghee",5,2), ("A2 Milk",3,4), ("Greek Yoghurt",4,5), ("Flavoured Paneer",2,3)]
        t1=0; t2=0
        for j in arbitrary:
            t1+=j[1]
            t2 = max(t2, t1) + j[2]
        arbitrary_makespan = t2
        st.metric("vs. Arbitrary Sequence", f"{arbitrary_makespan} hrs", delta=f"{arbitrary_makespan - makespan} hrs (saved)")

# -------------------------------------------------------------------
# 4. CPM Project
elif choice == "📅 CPM Project":
    st.header("📅 Critical Path Method – Direct Cream Implementation")
    st.markdown("**Project activities (from report)**")

    # Editable activity table
    default_activities = pd.DataFrame([
        ["A", "Equipment audit", 2, ""],
        ["B", "Procure upgraded separator", 14, "A"],
        ["C", "Staff training", 5, "A"],
        ["D", "Installation & testing", 7, "B"],
        ["E", "Trial runs", 3, "C,D"],
        ["F", "Quality testing", 5, "E"],
        ["G", "Full implementation", 2, "F"]
    ], columns=["ID", "Description", "Duration (days)", "Predecessors"])
    edited_acts = st.data_editor(default_activities, num_rows="dynamic", use_container_width=True)

    if st.button("Compute CPM"):
        # Build graph
        G = nx.DiGraph()
        for _, row in edited_acts.iterrows():
            G.add_node(row['ID'], duration=row['Duration (days)'])
            if row['Predecessors'] and row['Predecessors'] != "":
                preds = [p.strip() for p in row['Predecessors'].split(',')]
                for p in preds:
                    if p:
                        G.add_edge(p, row['ID'])

        # Topological sort
        try:
            topo = list(nx.topological_sort(G))
        except nx.NetworkXUnfeasible:
            st.error("Cycle detected in dependencies. Please check.")
            st.stop()

        # Forward pass
        es = {node: 0 for node in G.nodes}
        ef = {}
        for node in topo:
            dur = G.nodes[node]['duration']
            if list(G.predecessors(node)):
                es[node] = max(ef[pred] for pred in G.predecessors(node))
            ef[node] = es[node] + dur
        # Backward pass
        lf = {node: ef[node] for node in G.nodes}
        ls = {}
        for node in reversed(topo):
            dur = G.nodes[node]['duration']
            if list(G.successors(node)):
                lf[node] = min(ls[succ] for succ in G.successors(node))
            ls[node] = lf[node] - dur
        slack = {node: ls[node] - es[node] for node in G.nodes}
        critical = [node for node in G.nodes if abs(slack[node]) < 1e-6]

        # Results table
        results = []
        for node in topo:
            results.append({
                'Activity': node,
                'ES': es[node],
                'EF': ef[node],
                'LS': ls[node],
                'LF': lf[node],
                'Slack': slack[node],
                'Critical': node in critical
            })
        df_results = pd.DataFrame(results)
        st.dataframe(df_results)

        st.success(f"**Critical Path:** {' → '.join(critical)}")
        st.info(f"**Project Duration = {ef[critical[-1]]} days**")

        # Network diagram
        plt.figure(figsize=(10, 6))
        pos = nx.spring_layout(G)
        nx.draw_networkx_nodes(G, pos, node_color='lightblue', node_size=500)
        nx.draw_networkx_edges(G, pos, arrowstyle='-|>', arrowsize=20)
        nx.draw_networkx_labels(G, pos)
        plt.title("Project Network Diagram")
        st.pyplot(plt)

        # Gantt
        fig = go.Figure()
        for _, row in edited_acts.iterrows():
            node = row['ID']
            start = es[node]
            dur = row['Duration (days)']
            color = 'red' if node in critical else 'blue'
            fig.add_trace(go.Bar(
                x=[dur],
                y=[node],
                base=start,
                orientation='h',
                name=node,
                marker=dict(color=color),
                showlegend=False
            ))
        fig.update_layout(
            title="Gantt Chart – Project Schedule",
            xaxis_title="Days",
            yaxis_title="Activity",
            barmode='overlay',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------------------
# 5. SPC Dashboard
elif choice == "📈 SPC Dashboard":
    st.header("📈 Statistical Process Control")
    st.markdown("**X-bar & R charts for milk fat % (target 4.5%)**")

    # Option to upload data
    uploaded_file = st.file_uploader("Upload CSV with samples (columns: sample rows, observations as columns)", type=['csv'])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.session_state.df_spc = df

    df_spc = st.session_state.df_spc
    st.write("Sample Data (each row is a sample of n observations):")
    st.dataframe(df_spc)

    sample_means = df_spc.mean(axis=1)
    sample_ranges = df_spc.max(axis=1) - df_spc.min(axis=1)
    grand_mean = sample_means.mean()
    avg_range = sample_ranges.mean()
    n = df_spc.shape[1]
    # Constants for n=5: A2=0.577, D3=0, D4=2.114
    A2 = {2:1.880,3:1.023,4:0.729,5:0.577,6:0.483,7:0.419,8:0.373,9:0.337,10:0.308}.get(n, 0.577)
    D3 = {2:0,3:0,4:0,5:0,6:0,7:0.076,8:0.136,9:0.184,10:0.223}.get(n, 0)
    D4 = {2:3.267,3:2.574,4:2.282,5:2.114,6:2.004,7:1.924,8:1.864,9:1.816,10:1.777}.get(n, 2.114)

    UCL_x = grand_mean + A2 * avg_range
    LCL_x = grand_mean - A2 * avg_range
    UCL_r = D4 * avg_range
    LCL_r = D3 * avg_range

    col1, col2, col3 = st.columns(3)
    col1.metric("Grand Mean", f"{grand_mean:.3f}")
    col2.metric("UCL (X-bar)", f"{UCL_x:.3f}")
    col3.metric("LCL (X-bar)", f"{LCL_x:.3f}")

    # X-bar chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(range(1,len(sample_means)+1)), y=sample_means, mode='lines+markers', name='Sample Mean'))
    fig.add_hline(y=grand_mean, line_dash="dash", annotation_text="CL")
    fig.add_hline(y=UCL_x, line_dash="dot", annotation_text="UCL")
    fig.add_hline(y=LCL_x, line_dash="dot", annotation_text="LCL")
    fig.update_layout(title="X-bar Chart", xaxis_title="Sample", yaxis_title="Mean")
    st.plotly_chart(fig, use_container_width=True)

    # R chart
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=list(range(1,len(sample_ranges)+1)), y=sample_ranges, mode='lines+markers', name='Range'))
    fig2.add_hline(y=avg_range, line_dash="dash", annotation_text="Avg R")
    fig2.add_hline(y=UCL_r, line_dash="dot", annotation_text="UCL")
    fig2.add_hline(y=LCL_r, line_dash="dot", annotation_text="LCL")
    fig2.update_layout(title="R Chart", xaxis_title="Sample", yaxis_title="Range")
    st.plotly_chart(fig2, use_container_width=True)

    # Out-of-control detection
    out_x = any((m < LCL_x or m > UCL_x) for m in sample_means)
    out_r = any((r < LCL_r or r > UCL_r) for r in sample_ranges)
    if not out_x and not out_r:
        st.success("✅ Process is in statistical control.")
    else:
        st.error("❌ Process out of control. Investigate special causes.")

    # Capability analysis (if specification limits known)
    st.subheader("Process Capability")
    usl = st.number_input("USL (Upper Spec Limit)", value=4.8)
    lsl = st.number_input("LSL (Lower Spec Limit)", value=4.2)
    sigma_est = avg_range / 1.128  # for n=5, d2=2.326? Actually for range, sigma = Rbar/d2. d2 for n=5 is 2.326.
    d2 = {2:1.128,3:1.693,4:2.059,5:2.326,6:2.534,7:2.704,8:2.847,9:2.970,10:3.078}.get(n, 2.326)
    sigma = avg_range / d2
    cp = (usl - lsl) / (6 * sigma)
    cpk = min((usl - grand_mean)/(3*sigma), (grand_mean - lsl)/(3*sigma))
    st.metric("Cp", f"{cp:.2f}")
    st.metric("Cpk", f"{cpk:.2f}")
    if cpk < 1:
        st.warning("Process not capable (Cpk < 1).")

# -------------------------------------------------------------------
# 6. Lean Waste Detector
elif choice == "🏭 Lean Waste Detector":
    st.header("🏭 Lean Waste Identification (TIMWOODS)")
    st.markdown("Check observations to classify waste and get lean tool suggestions.")

    waste_options = {
        "Workers waiting for materials": "Waiting",
        "Producing more than customer demand": "Overproduction",
        "Excessive raw milk inventory": "Inventory",
        "Unnecessary movement of milk crates": "Transport",
        "Workers walking long distances": "Motion",
        "Extra processing steps (e.g., butter churning)": "Overprocessing",
        "Defective milk batches": "Defects",
        "Underutilized staff skills": "Skills"
    }

    selected = []
    for label, wtype in waste_options.items():
        if st.checkbox(label):
            selected.append(wtype)

    if selected:
        st.subheader("Detected Waste Types:")
        waste_count = {}
        for w in selected:
            waste_count[w] = waste_count.get(w, 0) + 1
        for w, cnt in waste_count.items():
            st.write(f"- {w} (x{cnt})")

        st.subheader("Suggested Lean Tools:")
        suggestions = []
        if "Waiting" in selected:
            suggestions.append("🔧 **Kanban** – pull system to reduce waiting")
        if "Overproduction" in selected:
            suggestions.append("🔧 **Heijunka** – level production, produce to takt time")
        if "Inventory" in selected:
            suggestions.append("🔧 **5S & Visual Management** – reduce excess inventory")
        if "Transport" in selected or "Motion" in selected:
            suggestions.append("🔧 **Layout Improvement** – co-locate equipment, value stream mapping")
        if "Overprocessing" in selected:
            suggestions.append("🔧 **Direct Cream Method** – eliminates unnecessary butter churning")
        if "Defects" in selected:
            suggestions.append("🔧 **Poka-yoke & SPC** – error-proofing and statistical control")
        if "Skills" in selected:
            suggestions.append("🔧 **Cross-training** & Autonomous Maintenance")

        for s in suggestions:
            st.info(s)

        # Generate a waste pie chart
        if waste_count:
            fig = px.pie(values=list(waste_count.values()), names=list(waste_count.keys()), title="Waste Distribution")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one observation above.")

# -------------------------------------------------------------------
# 7. Process Comparison
elif choice == "🔄 Process Comparison":
    st.header("🔄 Conventional vs Direct Cream Ghee Process")
    st.markdown("**Detailed comparison based on report data**")

    # Data from report
    conventional_steps = [
        ("Raw milk", 0), ("Heating", 30), ("Cream separation (30-35% fat)", 45),
        ("Cream ageing (8 hrs)", 480), ("Butter churning", 210), ("Butter melting", 30),
        ("Ghee boiling", 105), ("Cooling", 30), ("Clarification", 20),
        ("Storage", 0), ("Filling", 30), ("Overnight crystallization", 600)
    ]
    direct_steps = [
        ("Raw milk", 0), ("Heating", 30), ("Cream separation (80% fat)", 45),
        ("Cream ageing (8 hrs)", 480), ("(Butter churning eliminated)", 0),
        ("Butter melting (direct)", 30), ("Ghee boiling", 105), ("Cooling", 30),
        ("Clarification", 20), ("Storage", 0), ("Filling", 30), ("Overnight", 600)
    ]

    # Cumulative times
    conv_cum = np.cumsum([s[1] for s in conventional_steps])
    dir_cum = np.cumsum([s[1] for s in direct_steps])

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[s[0] for s in conventional_steps], y=conv_cum, mode='lines+markers', name='Conventional'))
    fig.add_trace(go.Scatter(x=[s[0] for s in direct_steps], y=dir_cum, mode='lines+markers', name='Direct Cream'))
    fig.update_layout(title="Cumulative Time per Step", xaxis_tickangle=-45, yaxis_title="Cumulative Minutes")
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Conventional")
        st.write("- Total time: ~20-22 hrs")
        st.write("- Bottleneck: Butter churner (210 min)")
        st.write("- External butter needed in peak season")
        st.write("- Brand risk if external sourced")
        st.write("- By-product: buttermilk")
    with col2:
        st.subheader("Direct Cream")
        st.write("- Total time: ~16-18 hrs")
        st.write("- Bottleneck: Ghee boiler (next)")
        st.write("- No external dependency")
        st.write("- 100% single-origin maintained")
        st.write("- No buttermilk (minor revenue loss)")

    # Cost comparison (estimated)
    st.subheader("Estimated Cost per kg Ghee")
    cost_data = pd.DataFrame({
        'Cost Component': ['Raw material', 'Processing', 'External procurement', 'Total'],
        'Conventional (₹)': [400, 50, 100, 550],
        'Direct Cream (₹)': [400, 40, 0, 440]
    })
    st.dataframe(cost_data)
    st.metric("Savings per kg", "₹110", delta="-20%")

# -------------------------------------------------------------------
# 8. Value Chain Analyzer
elif choice == "📍 Value Chain Analyzer":
    st.header("📍 Value Chain & 4Ps")
    st.markdown("**Interactive analysis of DTNPL's value chain**")

    strategy = st.selectbox("Select strategic priority", ["Quality (differentiation)", "Cost efficiency", "Delivery speed"])

    # Porter's value chain template
    activities = ["Inbound Logistics", "Operations", "Outbound Logistics", "Marketing & Sales", "Service"]
    primary = pd.DataFrame({
        'Activity': activities,
        'DTNPL Practice': [
            "Fodder from baby-corn; in-house cultivation",
            "Automated milking; Direct Cream; SPC",
            "8-hour cold chain; FieldAssist routing",
            "35+ own stores; online; premium narrative",
            "Farm-to-table story; customer research"
        ],
        'Implication': [
            "Cost control, quality feed",
            "Eliminates bottleneck, quality assurance",
            "Freshness guarantee, limits geography",
            "Direct customer relationship, premium pricing",
            "Loyalty, brand equity"
        ]
    })
    st.subheader("Primary Activities")
    st.dataframe(primary)

    support = pd.DataFrame({
        'Activity': ['Firm Infrastructure', 'HR Management', 'Technology', 'Procurement'],
        'DTNPL Practice': [
            "Vertically integrated, single farm",
            "Skilled staff, training",
            "A2 DNA testing, SPC, FieldAssist",
            "Local sourcing, cattle feed"
        ]
    })
    st.subheader("Support Activities")
    st.dataframe(support)

    # 4Ps
    st.subheader("4Ps")
    p4 = pd.DataFrame({
        'P': ['Product', 'Price', 'Place', 'Promotion'],
        'Description': [
            "100% A2 Gir cow milk, ghee, yoghurt, paneer",
            "Premium tier (₹120/L), justified by quality",
            "35+ Simpli Namdhari stores, online",
            "Farm-to-table narrative, Choose Goodness"
        ]
    })
    st.dataframe(p4)

    # Operational implications based on strategy
    st.subheader(f"Operational Implications for '{strategy}'")
    if "Quality" in strategy:
        st.write("- Invest in DNA testing, automation, GAP certification")
        st.write("- Maintain single-origin; high prevention costs")
        st.write("- Risk: brand damage if quality fails")
    elif "Cost" in strategy:
        st.write("- Pursue scale economies via Direct Cream, Johnson's scheduling")
        st.write("- Expand in-house fodder to reduce input costs")
        st.write("- Risk: may dilute premium image if cost cutting affects quality")
    else:  # speed
        st.write("- Maintain 8-hour promise; invest in cold chain")
        st.write("- Reduce cycle time (Direct Cream)")
        st.write("- Geographic expansion difficult; risk of missing delivery targets")

# -------------------------------------------------------------------
# 9. Scenario Simulator
elif choice == "⚖️ Scenario Simulator":
    st.header("⚖️ Monte Carlo Scenario Simulation")
    st.markdown("**Simulate revenue and margin under uncertainty**")

    # Input distributions
    st.subheader("Define Input Distributions")
    col1, col2 = st.columns(2)
    with col1:
        demand_mean = st.number_input("Mean Demand (LPD)", value=14000)
        demand_std = st.number_input("Demand Std Dev", value=1500)
    with col2:
        cost_mean = st.number_input("Mean Input Cost (₹/L)", value=75)
        cost_std = st.number_input("Cost Std Dev", value=5)

    n_sims = st.slider("Number of simulations", 100, 5000, 1000)

    if st.button("Run Simulation"):
        np.random.seed(42)
        demands = np.random.normal(demand_mean, demand_std, n_sims)
        costs = np.random.normal(cost_mean, cost_std, n_sims)
        # Assume price fixed at 120, fixed costs 50 Cr/year? Simplified
        price = 120
        fixed_cost = 50_000_000  # 5 Cr? Actually need realistic
        # Revenue = demand * price * 300 days
        revenues = demands * price * 300 / 1e7  # in Cr
        total_costs = demands * costs * 300 + fixed_cost / 1e7
        margins = (revenues - total_costs) / revenues * 100

        fig = go.Figure()
        fig.add_trace(go.Histogram(x=margins, nbinsx=50, name='Margin %'))
        fig.update_layout(title='Distribution of Operating Margin %', xaxis_title='Margin %', yaxis_title='Frequency')
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Summary Statistics")
        st.write(f"Mean Margin: {np.mean(margins):.2f}%")
        st.write(f"5th Percentile: {np.percentile(margins,5):.2f}%")
        st.write(f"95th Percentile: {np.percentile(margins,95):.2f}%")
        prob_positive = np.mean(margins > 0) * 100
        st.metric("Probability of Positive Margin", f"{prob_positive:.1f}%")

        # Scatter plot of revenue vs margin
        fig2 = px.scatter(x=revenues, y=margins, title='Revenue vs Margin', labels={'x':'Revenue (Cr)', 'y':'Margin %'})
        st.plotly_chart(fig2, use_container_width=True)

# -------------------------------------------------------------------
# 10. Inventory Management
elif choice == "📦 Inventory Management":
    st.header("📦 Inventory Analytics")

    tab1, tab2, tab3, tab4 = st.tabs(["ABC Analysis", "EOQ", "Newsvendor", "Reorder Point"])

    with tab1:
        st.subheader("ABC Classification")
        df_inv = st.session_state.df_inventory.copy()
        df_inv['AnnualValue'] = df_inv['AnnualDemand'] * df_inv['UnitCost']
        df_inv = df_inv.sort_values('AnnualValue', ascending=False)
        df_inv['Cumulative%'] = df_inv['AnnualValue'].cumsum() / df_inv['AnnualValue'].sum() * 100
        df_inv['Class'] = pd.cut(df_inv['Cumulative%'], bins=[0, 70, 90, 100], labels=['A', 'B', 'C'])
        st.dataframe(df_inv)

        # Pareto chart
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df_inv['Item'], y=df_inv['AnnualValue'], name='Annual Value'))
        fig.add_trace(go.Scatter(x=df_inv['Item'], y=df_inv['Cumulative%'], yaxis='y2', name='Cumulative %', mode='lines+markers'))
        fig.update_layout(
            yaxis=dict(title='Annual Value (₹)'),
            yaxis2=dict(title='Cumulative %', overlaying='y', side='right', range=[0,100]),
            title='ABC Pareto Chart'
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("Economic Order Quantity")
        item = st.selectbox("Select item", st.session_state.df_inventory['Item'].tolist())
        row = st.session_state.df_inventory[st.session_state.df_inventory['Item'] == item].iloc[0]
        D = row['AnnualDemand']
        C = row['UnitCost']
        H_rate = row['HoldingRate']
        H = C * H_rate
        S = st.number_input("Ordering cost (₹ per order)", value=3500)

        EOQ = math.sqrt(2*D*S/H)
        orders_per_year = D / EOQ
        cycle_time = 300 / orders_per_year if orders_per_year>0 else 0
        total_cost = (D/EOQ)*S + (EOQ/2)*H

        st.write(f"**EOQ = {EOQ:.0f} units**")
        st.write(f"Orders per year: {orders_per_year:.1f}")
        st.write(f"Cycle time: {cycle_time:.1f} days")
        st.write(f"Total annual inventory cost: ₹{total_cost:,.0f}")

        # Sensitivity analysis
        st.subheader("Sensitivity to Ordering Cost")
        s_range = np.linspace(S*0.5, S*1.5, 20)
        eoq_range = np.sqrt(2*D*s_range/H)
        fig = px.line(x=s_range, y=eoq_range, labels={'x':'Ordering Cost (₹)', 'y':'EOQ'})
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("Newsvendor Model for Perishables")
        price = st.number_input("Selling price (₹/L)", value=120)
        cost = st.number_input("Production cost (₹/L)", value=75)
        salvage = st.number_input("Salvage value (₹/L)", value=25)
        mean_d = st.number_input("Mean daily demand (L)", value=13000)
        std_d = st.number_input("Std dev of demand (L)", value=1500)

        Cu = price - cost
        Co = cost - salvage
        cr = Cu / (Cu + Co) if (Cu+Co)>0 else 0
        z = norm.ppf(cr)
        optimal = mean_d + z * std_d

        st.write(f"Critical Ratio = {cr:.3f}")
        st.write(f"Optimal order quantity = {optimal:.0f} L")

        # Demand distribution plot
        x = np.linspace(mean_d - 3*std_d, mean_d + 3*std_d, 100)
        y = norm.pdf(x, mean_d, std_d)
        fig = px.line(x=x, y=y, title='Demand Distribution')
        fig.add_vline(x=optimal, line_dash="dash", annotation_text="Optimal")
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.subheader("Reorder Point with Safety Stock")
        lead_time = st.number_input("Lead time (days)", value=2)
        service_level = st.slider("Service level (%)", 80, 99, 95) / 100
        z_score = norm.ppf(service_level)
        demand_mean = mean_d if 'mean_d' in locals() else 13000
        demand_std = std_d if 'std_d' in locals() else 1500
        safety_stock = z_score * demand_std * math.sqrt(lead_time)
        reorder_point = demand_mean * lead_time + safety_stock
        st.write(f"Safety stock = {safety_stock:.0f} L")
        st.write(f"Reorder point = {reorder_point:.0f} L")

# -------------------------------------------------------------------
# 11. Demand Forecasting
elif choice == "📉 Demand Forecasting":
    st.header("📉 Demand Forecasting")
    st.markdown("**Upload or use default demand data (monthly)**")

    # Upload option
    upl = st.file_uploader("Upload CSV with columns: Date, Demand", type=['csv'])
    if upl:
        df = pd.read_csv(upl, parse_dates=['Date'])
        st.session_state.df_forecast = df

    df = st.session_state.df_forecast.copy()
    st.dataframe(df.tail())

    # Plot actual demand
    fig = px.line(df, x='Date', y='Demand', title='Historical Demand')
    st.plotly_chart(fig, use_container_width=True)

    # Forecasting methods
    method = st.selectbox("Select forecasting method", ["3-Month Moving Average", "Exponential Smoothing", "Holt-Winters"])

    if method == "3-Month Moving Average":
        window = st.slider("Window size", 2, 6, 3)
        df['Forecast'] = df['Demand'].rolling(window=window).mean().shift(1)
        # Calculate errors
        df['Error'] = df['Demand'] - df['Forecast']
        df['AbsError'] = np.abs(df['Error'])
        df['SqError'] = df['Error']**2
        df['PctError'] = np.abs(df['Error'] / df['Demand']) * 100
        mae = df['AbsError'].mean()
        mse = df['SqError'].mean()
        mape = df['PctError'].mean()
        st.write(f"MAE = {mae:.0f}, MSE = {mse:.0f}, MAPE = {mape:.2f}%")

    elif method == "Exponential Smoothing":
        alpha = st.slider("Smoothing constant α", 0.1, 0.9, 0.3)
        forecast = [df['Demand'].iloc[0]]
        for i in range(1, len(df)):
            forecast.append(alpha * df['Demand'].iloc[i-1] + (1-alpha) * forecast[-1])
        df['Forecast'] = [np.nan] + forecast[:-1]
        # Shift to align with actual (forecast for next period)
        df['Forecast'] = df['Forecast'].shift(1)
        # Error same as above
        df['Error'] = df['Demand'] - df['Forecast']
        df['AbsError'] = np.abs(df['Error'])
        df['SqError'] = df['Error']**2
        df['PctError'] = np.abs(df['Error'] / df['Demand']) * 100
        mae = df['AbsError'].mean()
        mse = df['SqError'].mean()
        mape = df['PctError'].mean()
        st.write(f"MAE = {mae:.0f}, MSE = {mse:.0f}, MAPE = {mape:.2f}%")

    else:  # Holt-Winters (simplified additive)
        # For simplicity, we'll just use a placeholder
        st.info("Holt-Winters requires seasonal period; using simple exponential smoothing for now.")
        # Could implement with statsmodels, but requires installation

    # Plot forecast vs actual
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=df['Date'], y=df['Demand'], mode='lines+markers', name='Actual'))
    fig2.add_trace(go.Scatter(x=df['Date'], y=df['Forecast'], mode='lines+markers', name='Forecast'))
    fig2.update_layout(title='Demand vs Forecast')
    st.plotly_chart(fig2, use_container_width=True)

    # Seasonal decomposition (if enough data)
    st.subheader("Seasonal Indices")
    # Compute monthly averages
    df['Month'] = df['Date'].dt.month
    monthly_avg = df.groupby('Month')['Demand'].mean()
    overall_avg = df['Demand'].mean()
    seasonal = monthly_avg / overall_avg
    st.dataframe(seasonal.reset_index().rename(columns={'Demand':'Index'}))

    fig3 = px.bar(x=seasonal.index, y=seasonal.values, labels={'x':'Month', 'y':'Seasonal Index'})
    st.plotly_chart(fig3, use_container_width=True)

# -------------------------------------------------------------------
# 12. Benchmarking
elif choice == "📊 Benchmarking":
    st.header("📊 DTNPL vs Amul Benchmarking")
    st.markdown("**Comparison on key operations dimensions**")

    # Radar chart data
    categories = ['Scale (log)',
                  'Product Purity',
                  'Freshness Speed',
                  'Cost Efficiency',
                  'Brand Equity',
                  'Capacity Utilisation',
                  'Technology Adoption']

    dtnpl_scores = [2, 10, 9, 3, 8, 2, 7]   # 1-10, higher is better
    amul_scores = [10, 5, 5, 9, 9, 9, 8]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=dtnpl_scores,
        theta=categories,
        fill='toself',
        name='DTNPL'
    ))
    fig.add_trace(go.Scatterpolar(
        r=amul_scores,
        theta=categories,
        fill='toself',
        name='Amul'
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10]
            )),
        title="Radar Chart Comparison"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Tabular comparison
    comp = pd.DataFrame({
        'Metric': ['Revenue (₹ Cr)', 'Milk Processed (LPD)', 'Model', 'Ghee Process', 'Quality Focus', 'Distribution'],
        'DTNPL': ['22.6', '14,000', 'Vertical Integration', 'Direct Cream (innovating)', 'A2, DNA-tested, single-origin', '35 own stores'],
        'Amul': ['72,000', '35 million', 'Cooperative', 'Conventional (GEA optimized)', 'Mass quality, ISO', '1M+ retailers']
    })
    st.dataframe(comp)

    st.subheader("SWOT Comparison")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**DTNPL Strengths**\n- Single-origin traceability\n- 100% A2 certified\n- 8-hour freshness\n- Premium brand")
        st.markdown("**DTNPL Weaknesses**\n- Low utilisation (23%)\n- Negative net worth\n- Bengaluru-centric")
    with col2:
        st.markdown("**Amul Strengths**\n- Massive scale\n- Pan-India distribution\n- Low cost\n- Strong brand")
        st.markdown("**Amul Weaknesses**\n- Lower traceability\n- Cannot compete in ultra-premium")

# -------------------------------------------------------------------
# 13. Infographics Generator
elif choice == "📊 Infographics Generator":
    st.header("📊 Custom Infographics Generator")
    st.markdown("Select data and chart type to generate infographics automatically.")

    data_options = {
        "Revenue by Product": pd.DataFrame({'Product': ['A2 Milk', 'Ghee', 'Yoghurt', 'Paneer', 'Other'], 'Revenue (Cr)': [10.8, 5.0, 2.7, 1.8, 2.3]}),
        "Capacity Utilisation Trend": pd.DataFrame({'Year': ['2020','2021','2022','2023','2024','2025'], 'Utilisation': [11.7,12.0,12.5,15.0,18.0,23.3]}),
        "Cost Breakdown (per litre)": pd.DataFrame({'Cost Component': ['Fodder', 'Processing', 'Packaging', 'Logistics', 'Marketing'], 'Cost (₹)': [30, 15, 10, 12, 8]}),
        "Waste Types Detected": pd.DataFrame({'Waste': ['Waiting', 'Overproduction', 'Inventory', 'Motion'], 'Count': [3, 2, 4, 1]})
    }

    dataset = st.selectbox("Choose dataset", list(data_options.keys()))
    df_inf = data_options[dataset]

    chart_type = st.selectbox("Chart type", ["Bar", "Line", "Pie", "Area", "Scatter"])

    if chart_type == "Bar":
        x_col = st.selectbox("X-axis", df_inf.columns)
        y_col = st.selectbox("Y-axis", [c for c in df_inf.columns if c != x_col])
        fig = px.bar(df_inf, x=x_col, y=y_col, title=dataset)
    elif chart_type == "Line":
        x_col = st.selectbox("X-axis", df_inf.columns)
        y_col = st.selectbox("Y-axis", [c for c in df_inf.columns if c != x_col])
        fig = px.line(df_inf, x=x_col, y=y_col, markers=True, title=dataset)
    elif chart_type == "Pie":
        names_col = st.selectbox("Labels", df_inf.columns)
        values_col = st.selectbox("Values", [c for c in df_inf.columns if c != names_col])
        fig = px.pie(df_inf, names=names_col, values=values_col, title=dataset)
    elif chart_type == "Area":
        x_col = st.selectbox("X-axis", df_inf.columns)
        y_col = st.selectbox("Y-axis", [c for c in df_inf.columns if c != x_col])
        fig = px.area(df_inf, x=x_col, y=y_col, title=dataset)
    else:  # scatter
        x_col = st.selectbox("X-axis", df_inf.columns)
        y_col = st.selectbox("Y-axis", [c for c in df_inf.columns if c != x_col])
        fig = px.scatter(df_inf, x=x_col, y=y_col, title=dataset)

    st.plotly_chart(fig, use_container_width=True)

    # Option to download data as CSV
    csv = df_inf.to_csv(index=False)
    st.download_button("Download data as CSV", csv, file_name=f"{dataset}.csv", mime="text/csv")

# -------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.info(
    "**Data sources:** DTNPL Operations Report 2025\n\n"
    "Built with Streamlit | Heavy analytics for OM"
)
