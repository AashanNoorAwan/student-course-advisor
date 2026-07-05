"""
Student Course Advisor — WEB VERSION (Streamlit)
=================================================
M-Tech Python Internship | Phase 1 Week 1 — Bonus Live Demo
Student : Muhammad Aashan Noor (Mtech-PY26020)
Algorithm: Multi-Objective Optimization (Weighted Sum + Pareto Dominance)

NOTE: The official graded submission is course_advisor.py (PyQt5 desktop
app, as required by the task sheet). This file is the SAME algorithm
wrapped in a web interface so it can be published as a live link.

Run locally :  streamlit run web_app.py
Run on Replit: streamlit run web_app.py --server.port 5000 --server.address 0.0.0.0
"""

from itertools import combinations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# COURSE DATA — my real 4th-semester subjects at University of Haripur,
# plus electives so the optimizer has real choices to make.
# (code, name, credit_hours, expected_gpa 0-4, weekly_workload_hrs, interest 0-10)
# ---------------------------------------------------------------------------
COURSE_CATALOG = [
    ("CS201", "Object Oriented Programming (C++)", 4, 3.4, 10, 9),
    ("CS210", "Database Systems",                  4, 3.5,  8, 8),
    ("SE220", "Software Engineering",              3, 3.4,  6, 8),
    ("CS230", "Intro to Computer Networking",      3, 3.0,  8, 6),
    ("MT240", "Linear Algebra",                    3, 2.9, 10, 5),
    ("AI250", "Artificial Intelligence & NN",      3, 3.2,  9, 10),
    ("CS260", "Web Development (Elective)",        3, 3.7,  5, 7),
    ("CS270", "Mobile App Dev (Elective)",         3, 3.6,  6, 7),
    ("HU200", "Technical Writing",                 2, 3.8,  3, 4),
    ("HU210", "Entrepreneurship",                  2, 3.9,  3, 9),
    ("CS280", "Data Structures Lab",               1, 3.5,  4, 9),
]

# Objective identity colors — used everywhere so the eye learns them once:
C_GPA, C_LOAD, C_INT = "#34d399", "#fbbf24", "#22d3ee"   # green / amber / cyan
C_PARETO, C_BG = "#f472b6", "#0b1120"                     # pink stars / deep navy


# ---------------------------------------------------------------------------
# ===================== ALGORITHM (identical to desktop) ====================
# ---------------------------------------------------------------------------

def generate_valid_combinations(courses, min_credits, max_credits):
    """STEP 1 — search space: every subset of courses within the credit range."""
    valid = []
    for size in range(2, len(courses) + 1):
        for combo in combinations(courses, size):
            total = sum(c[2] for c in combo)
            if min_credits <= total <= max_credits:
                valid.append(combo)
    return valid


def evaluate_objectives(combo):
    """STEP 2 — raw objective values: (avg_gpa UP, workload DOWN, interest UP)."""
    avg_gpa  = sum(c[3] for c in combo) / len(combo)
    workload = sum(c[4] for c in combo)
    interest = sum(c[5] for c in combo) / len(combo)
    return avg_gpa, workload, interest


def dominates(a, b):
    """Pareto rule: A dominates B if A is >= in all objectives, > in one."""
    as_good = (a[0] >= b[0]) and (a[1] <= b[1]) and (a[2] >= b[2])
    better  = (a[0] >  b[0]) or  (a[1] <  b[1]) or  (a[2] >  b[2])
    return as_good and better


def find_pareto_front(objs):
    """STEP 5 — flag combinations no other combination dominates."""
    return [not any(dominates(o2, o1) for j, o2 in enumerate(objs) if j != i)
            for i, o1 in enumerate(objs)]


def rank_combinations(combos, w_gpa, w_load, w_int):
    """STEPS 3+4 — normalize each objective to 0..1, weighted-sum, sort."""
    if not combos:
        return []
    raw = [evaluate_objectives(c) for c in combos]
    gpas, loads, ints = zip(*raw)

    def norm(v, lo, hi):
        return 0.5 if hi == lo else (v - lo) / (hi - lo)

    total_w = (w_gpa + w_load + w_int) or 3
    if w_gpa + w_load + w_int == 0:
        w_gpa = w_load = w_int = 1

    scored = []
    for combo, (g, w, i) in zip(combos, raw):
        score = (w_gpa * norm(g, min(gpas), max(gpas))
                 + w_load * (1 - norm(w, min(loads), max(loads)))   # minimize!
                 + w_int * norm(i, min(ints), max(ints))) / total_w
        scored.append((combo, (g, w, i), score))

    pareto = find_pareto_front(raw)
    return sorted(zip(scored, pareto), key=lambda x: x[0][2], reverse=True)


# ---------------------------------------------------------------------------
# ============================== WEB UI =====================================
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Student Course Advisor", page_icon="🎓",
                   layout="wide")

st.markdown(f"""
<style>
  .stApp {{ background: linear-gradient(180deg, {C_BG} 0%, #111c3a 100%); }}
  h1, h2, h3, p, span, label {{ color: #e2e8f0; }}
  section[data-testid="stSidebar"] {{
      background: #0e1730; border-right: 1px solid #1e293b; }}

  .hero {{
      background: linear-gradient(90deg, #6366f1, #a855f7 45%, #ec4899 80%, #f59e0b);
      border-radius: 18px; padding: 26px 30px; margin-bottom: 6px; }}
  .hero h1 {{ color: white; margin: 0; font-size: 2rem; }}
  .hero p  {{ color: #f1f5f9; margin: 6px 0 0 0; opacity: .92; }}

  .card {{
      border-radius: 14px; padding: 16px 18px; text-align: center;
      border: 1px solid #1e293b; background: #101b31; }}
  .card .big {{ font-size: 1.7rem; font-weight: 800; }}
  .card .lbl {{ font-size: .8rem; color: #94a3b8; letter-spacing: .06em;
               text-transform: uppercase; }}

  .combo {{
      border-radius: 14px; padding: 14px 18px; margin-bottom: 10px;
      background: #101b31; border: 1px solid #1e293b;
      border-left: 6px solid #6366f1; }}
  .combo.winner {{ border-left-color: {C_GPA};
      background: linear-gradient(90deg, rgba(52,211,153,.12), #101b31 55%); }}
  .combo.pareto {{ border-left-color: {C_PARETO}; }}
  .combo b {{ color: #f8fafc; }}
  .pill {{ display: inline-block; border-radius: 999px; padding: 2px 11px;
          font-size: .78rem; font-weight: 700; margin-left: 6px; }}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🎓 Student Course Advisor</h1>
  <p>Multi-Objective Optimization · Weighted Sum + Pareto Front ·
     by <b>Muhammad Aashan Noor</b> (Mtech-PY26020) — M-Tech Python Internship, Week 1</p>
</div>
""", unsafe_allow_html=True)

# ---------------- sidebar: the user's objectives ----------------
with st.sidebar:
    st.header("🎯 Your Objectives")
    st.caption("Slide to say what matters most — these become the algorithm's weights.")
    w_gpa  = st.slider("📈 Maximize GPA", 0, 10, 5)
    w_load = st.slider("⏱ Minimize Workload", 0, 10, 5)
    w_int  = st.slider("💡 Maximize Interest", 0, 10, 5)
    st.divider()
    lo, hi = st.slider("🎚 Credit-hour range", 3, 25, (14, 18))
    pareto_only = st.toggle("Show only ★ Pareto-optimal")
    st.divider()
    st.caption("**How it works:** every valid course combination is generated, "
               "scored on all 3 objectives, normalized, and merged with your "
               "weights. ★ marks Pareto-optimal picks — no other combination "
               "beats them in every objective at once.")

# ---------------- run the algorithm ----------------
combos = generate_valid_combinations(COURSE_CATALOG, lo, hi)
ranked = rank_combinations(combos, w_gpa, w_load, w_int)
if pareto_only:
    ranked = [r for r in ranked if r[1]]
pareto_n = sum(1 for r in ranked if r[1])

# ---------------- stat cards ----------------
c1, c2, c3, c4 = st.columns(4)
for col, big, lbl, color in [
    (c1, f"{len(combos):,}", "combinations searched", "#a78bfa"),
    (c2, f"{pareto_n}", "★ Pareto-optimal", C_PARETO),
    (c3, f"{w_gpa}·{w_load}·{w_int}", "your weights (G·W·I)", C_INT),
    (c4, f"{lo}–{hi}", "credit hours", C_LOAD),
]:
    col.markdown(f'<div class="card"><div class="big" style="color:{color}">'
                 f'{big}</div><div class="lbl">{lbl}</div></div>',
                 unsafe_allow_html=True)

st.write("")

if not combos:
    st.error("No combination fits that credit range — widen the slider.")
    st.stop()

# ---------------- layout: results (left) + chart (right) ----------------
left, right = st.columns([5, 4], gap="large")

with left:
    st.subheader("🏆 Top recommendations")
    for rank, ((combo, (g, w, i), score), is_p) in enumerate(ranked[:8], 1):
        names = " + ".join(c[0] for c in combo)
        credits = sum(c[2] for c in combo)
        cls = "combo winner" if rank == 1 else ("combo pareto" if is_p else "combo")
        star = (f'<span class="pill" style="background:rgba(244,114,182,.18);'
                f'color:{C_PARETO}">★ Pareto</span>') if is_p else ""
        crown = "👑 " if rank == 1 else ""
        st.markdown(f"""
        <div class="{cls}">
          <b>#{rank} {crown}{names}</b> {star}
          <span class="pill" style="background:rgba(167,139,250,.18);color:#a78bfa">
            score {score:.3f}</span><br>
          <span style="color:{C_GPA}">GPA {g:.2f}</span> &nbsp;·&nbsp;
          <span style="color:{C_LOAD}">{w} hrs/week</span> &nbsp;·&nbsp;
          <span style="color:{C_INT}">interest {i:.1f}/10</span> &nbsp;·&nbsp;
          <span style="color:#94a3b8">{credits} credits</span>
        </div>""", unsafe_allow_html=True)

with right:
    st.subheader("🗺 The trade-off map (Pareto front)")
    st.caption("Every dot = one combination. Up-left is better "
               "(high GPA, low workload). Pink stars = Pareto-optimal.")
    objs = [evaluate_objectives(c) for c in combos]
    flags = find_pareto_front(objs)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[o[1] for o, f in zip(objs, flags) if not f],
        y=[o[0] for o, f in zip(objs, flags) if not f],
        mode="markers", name="dominated",
        marker=dict(color="#475569", size=7, opacity=.55)))
    fig.add_trace(go.Scatter(
        x=[o[1] for o, f in zip(objs, flags) if f],
        y=[o[0] for o, f in zip(objs, flags) if f],
        mode="markers", name="★ Pareto-optimal",
        marker=dict(color=C_PARETO, size=13, symbol="star",
                    line=dict(color="white", width=1))))
    fig.update_layout(
        xaxis_title="Weekly workload (hours) → lower is better",
        yaxis_title="Average GPA → higher is better",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(16,27,49,.6)",
        font=dict(color="#cbd5e1"), height=430,
        legend=dict(orientation="h", y=1.1),
        margin=dict(l=10, r=10, t=10, b=10))
    fig.update_xaxes(gridcolor="#1e293b")
    fig.update_yaxes(gridcolor="#1e293b")
    st.plotly_chart(fig, use_container_width=True)

# ---------------- course catalog ----------------
st.subheader("📚 Course catalog — University of Haripur")
df = pd.DataFrame(COURSE_CATALOG, columns=[
    "Code", "Course", "Credits", "Expected GPA", "Hrs/Week", "Interest"])
st.dataframe(
    df, use_container_width=True, hide_index=True,
    column_config={
        "Expected GPA": st.column_config.ProgressColumn(
            "Expected GPA", min_value=0, max_value=4, format="%.1f"),
        "Interest": st.column_config.ProgressColumn(
            "Interest", min_value=0, max_value=10, format="%d"),
    })

st.caption("Official submission: PyQt5 desktop version (course_advisor.py). "
           "This web app is a bonus live demo of the same algorithm.")
