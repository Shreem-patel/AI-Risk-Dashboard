"""
Who Is Responsible, Who Is Vulnerable? An AI Risk Dashboard
Data: expert-median ratings from Saeri et al. (2026), "Prioritization of Risks from
Artificial Intelligence: A Delphi Study of 272 International Experts".
Three drill-down levels: all actors -> one actor's risks -> one risk across all actors.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="AI Risk: Responsibility vs Vulnerability", layout="wide")

RESP_COLOR = "#2563eb"   # blue = responsibility
VULN_COLOR = "#dc2626"   # red = vulnerability
GAP_POS = "#2563eb"
GAP_NEG = "#dc2626"

ACTOR_ORDER = [
    "AI Developer (General-purpose)",
    "AI Developer (Specialised)",
    "AI Governance Actor",
    "AI Deployer",
    "AI Infrastructure Provider",
    "AI User",
    "Affected Stakeholder",
]


@st.cache_data
def load_data():
    df = pd.read_csv("ai_risk_data.csv")
    df["note"] = df["note"].fillna("")
    return df


def fmt(x):
    """Show ratings exactly as given: 4 -> '4', 2.5 -> '2.5', missing -> 'n/a'."""
    if pd.isna(x):
        return "n/a"
    return f"{x:g}"


def fmt_gap(x):
    if pd.isna(x):
        return "n/a"
    return f"{x:+g}" if x != 0 else "0"


def card(col, label, value, sub, color="#334155"):
    """Small stat card that wraps long text (st.metric truncates actor names)."""
    col.markdown(
        f"<div style='border:1px solid #e2e8f0;border-radius:10px;padding:12px 14px;height:100%'>"
        f"<div style='font-size:0.8rem;color:#64748b'>{label}</div>"
        f"<div style='font-size:1.15rem;font-weight:600;line-height:1.3;margin:4px 0'>{value}</div>"
        f"<div style='font-size:0.9rem;color:{color};font-weight:600'>{sub}</div></div>",
        unsafe_allow_html=True,
    )


df = load_data()
RISKS = sorted(df["risk"].unique())

# ---------- navigation state ----------
if "level" not in st.session_state:
    st.session_state.level = 1
if "actor" not in st.session_state:
    st.session_state.actor = ACTOR_ORDER[0]
if "risk" not in st.session_state:
    st.session_state.risk = "Toxic content"


def go_to(level, actor=None, risk=None):
    st.session_state.level = level
    if actor:
        st.session_state.actor = actor
    if risk:
        st.session_state.risk = risk


# ---------- sidebar ----------
with st.sidebar:
    st.header("Navigate")
    st.caption("Drill down from the big picture to the detail.")
    if st.button("Level 1 · All actors", width="stretch",
                 type="primary" if st.session_state.level == 1 else "secondary"):
        go_to(1)
        st.rerun()
    if st.button("Level 2 · One actor's risks", width="stretch",
                 type="primary" if st.session_state.level == 2 else "secondary"):
        go_to(2)
        st.rerun()
    if st.button("Level 3 · One risk, all actors", width="stretch",
                 type="primary" if st.session_state.level == 3 else "secondary"):
        go_to(3)
        st.rerun()

    st.divider()
    st.markdown(
        f"**How to read it**\n\n"
        f"- <span style='color:{RESP_COLOR}'>■</span> **Responsibility**: how responsible experts say "
        f"this actor is for addressing the risk (1 = not at all, 5 = primarily).\n"
        f"- <span style='color:{VULN_COLOR}'>■</span> **Vulnerability**: how exposed the actor is to harm "
        f"(1 = not at all, 5 = extremely).\n"
        f"- **Gap** = responsibility − vulnerability. Negative means *more exposed than responsible*.",
        unsafe_allow_html=True,
    )
    st.divider()
    with st.expander("About the data & notes"):
        st.markdown(
            """
**Source:** Saeri, Graham, Noetel, Slattery, … Thompson (2026). *Prioritization of Risks from
Artificial Intelligence: A Delphi Study of 272 International Experts* (actor-level findings,
Fig. 2 / Supplementary File 6). Full data: [osf.io/pj2qr](https://osf.io/pj2qr).

**What the numbers are:** expert **medians** from a three-round Delphi survey (Sept–Nov 2025)
about the next five years (2025–2030). They are judgments, not measurements. Half-points
(e.g. 2.5) are shown exactly as given, not rounded.

**Data handling (transparency):**
- I checked all 168 rows of the provided file against the article's own chart
  (Supplementary File 6, p. S11). 164 matched exactly. Four did not, and I used the article's values:
    - *Affected Stakeholder × Competitive dynamics*: missing in the file → 2 / 4 (gap −2)
    - *Affected Stakeholder × Capability & robustness*: file had responsibility 2 → 1 / 5 (gap −4)
    - *AI User × AI welfare*: file had responsibility 2 → 3 / 3 (gap 0)
    - *AI Governance Actor × AI welfare*: file had 2 / 4 → 5 / 2 (gap +3)
- These four are marked with a note wherever they appear. No other data was added.
- One row in the provided file was split across two lines
  ("Devaluation of human / creativity"); it was rejoined with no values changed.
- *AI welfare* is included here, but the article leaves it out of its figures because
  experts interpreted that question inconsistently. Read those values with extra caution.
- Level 1 averages are means of the 24 medians for each actor (a summary of my own,
  not a statistic reported in the article).
"""
        )

# ---------- title ----------
st.title("Who Is Responsible, Who Is Vulnerable?")
st.caption(
    "By Shreem Patel . Expert ratings of 7 AI actors across 24 AI risks · Delphi study of 272 experts (Saeri et al., 2026)"
)
crumbs = {1: "All actors", 2: f"All actors › {st.session_state.actor}",
          3: f"All actors › … › {st.session_state.risk}"}
st.markdown(f"**Level {st.session_state.level} of 3** · {crumbs[st.session_state.level]}")


# =====================================================================
# LEVEL 1 — all actors
# =====================================================================
def level_1():
    st.header("Level 1 · Responsibility and vulnerability across the AI ecosystem")
    st.info(
        "Each actor's average responsibility and vulnerability across all 24 risks. "
        "Notice the flip: developers and governance actors are rated most **responsible**, "
        "while AI users and affected stakeholders are the most **vulnerable** but carry the least responsibility."
    )

    summary = (
        df.groupby("actor")[["responsibility", "vulnerability", "gap"]]
        .mean()
        .reindex(ACTOR_ORDER)
        .round(2)
        .reset_index()
    )

    c1, c2, c3 = st.columns(3)
    top = summary.loc[summary.gap.idxmax()]
    bot = summary.loc[summary.gap.idxmin()]
    worst_rows = df[df.gap == df.gap.min()]
    worst = worst_rows.iloc[0]
    card(c1, "Most responsible relative to exposure", top.actor, f"avg gap {top.gap:+.2f}", GAP_POS)
    card(c2, "Most exposed relative to responsibility", bot.actor, f"avg gap {bot.gap:+.2f}", GAP_NEG)
    card(c3, "Largest single mismatch", f"{worst.actor} × " + " and ".join(worst_rows.risk),
         f"responsibility {fmt(worst.responsibility)} vs vulnerability {fmt(worst.vulnerability)} "
         f"(gap {fmt_gap(worst.gap)})", GAP_NEG)

    # grouped bars
    fig = go.Figure()
    fig.add_bar(y=summary.actor, x=summary.responsibility, name="Responsibility",
                orientation="h", marker_color=RESP_COLOR,
                text=summary.responsibility.map(lambda v: f"{v:.2f}"), textposition="outside")
    fig.add_bar(y=summary.actor, x=summary.vulnerability, name="Vulnerability",
                orientation="h", marker_color=VULN_COLOR,
                text=summary.vulnerability.map(lambda v: f"{v:.2f}"), textposition="outside")
    fig.update_layout(
        barmode="group", height=460, title="Average rating per actor (1–5 scale)",
        xaxis=dict(range=[0, 5.6], title="Average of expert-median ratings"),
        yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=1.08),
        margin=dict(l=10, r=10, t=70, b=40),
    )
    st.write("")
    st.plotly_chart(fig, width="stretch")

    st.subheader("The full picture: gap for every actor × risk")
    st.info(
        "Each cell is one actor–risk pair (responsibility − vulnerability). "
        "Blue = more responsible than exposed; red = more exposed than responsible. "
        "Notice the two red columns on the right: users and the public are out of balance on almost every risk."
    )
    risk_order = (df.groupby("risk").gap.mean().sort_values().index.tolist())
    pivot = df.pivot(index="risk", columns="actor", values="gap").reindex(index=risk_order, columns=ACTOR_ORDER)
    text = pivot.map(fmt_gap)
    heat = go.Figure(go.Heatmap(
        z=pivot.values, x=[a.replace(" (", "<br>(") for a in ACTOR_ORDER], y=pivot.index,
        text=text.values, texttemplate="%{text}", zmin=-4, zmax=4, zmid=0,
        colorscale=[[0, GAP_NEG], [0.5, "#f8fafc"], [1, GAP_POS]],
        colorbar=dict(title="Gap"),
        hovertemplate="%{y}<br>%{x}<br>Gap: %{text}<extra></extra>",
    ))
    heat.update_layout(height=760, margin=dict(l=10, r=10, t=30, b=10),
                       xaxis=dict(side="top"))
    st.plotly_chart(heat, width="stretch")
    st.caption("Rows sorted by average gap (most negative at top).")

    st.subheader("Drill down")
    col_a, col_b = st.columns([3, 1])
    st.session_state["w_drill_actor"] = st.session_state.actor
    choice = col_a.selectbox("Pick an actor to see its 24 risks", ACTOR_ORDER, key="w_drill_actor",
                             on_change=lambda: st.session_state.update(actor=st.session_state.w_drill_actor))
    col_b.write("")
    col_b.write("")
    if col_b.button("Open actor →", type="primary", width="stretch"):
        go_to(2, actor=choice)
        st.rerun()


# =====================================================================
# LEVEL 2 — one actor's risks
# =====================================================================
def dumbbell(data, label_col, title, height):
    """Line from vulnerability to responsibility for each row."""
    fig = go.Figure()
    for _, r in data.iterrows():
        if pd.isna(r.responsibility):
            continue
        fig.add_trace(go.Scatter(
            x=[r.vulnerability, r.responsibility], y=[r[label_col], r[label_col]],
            mode="lines", line=dict(color="#94a3b8", width=3),
            showlegend=False, hoverinfo="skip"))
    rated = data.dropna(subset=["responsibility"])
    fig.add_trace(go.Scatter(
        x=rated.responsibility, y=rated[label_col], mode="markers+text", name="Responsibility",
        marker=dict(color=RESP_COLOR, size=14), text=rated.responsibility.map(fmt),
        textposition=["middle right" if r >= v else "middle left"
                      for r, v in zip(rated.responsibility, rated.vulnerability)],
        customdata=rated.gap.map(fmt_gap),
        hovertemplate="%{y}<br>Responsibility: %{x}<br>Gap: %{customdata}<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=rated.vulnerability, y=rated[label_col], mode="markers+text", name="Vulnerability",
        marker=dict(color=VULN_COLOR, size=14, symbol="diamond"), text=rated.vulnerability.map(fmt),
        textposition=["middle left" if r >= v else "middle right"
                      for r, v in zip(rated.responsibility, rated.vulnerability)],
        customdata=rated.gap.map(fmt_gap),
        hovertemplate="%{y}<br>Vulnerability: %{x}<br>Gap: %{customdata}<extra></extra>"))
    fig.update_layout(
        title=title, height=height,
        xaxis=dict(range=[0.4, 5.6], dtick=1, title="Expert-median rating (1–5)"),
        yaxis=dict(autorange="reversed", categoryorder="array",
                   categoryarray=data[label_col].tolist()),
        legend=dict(orientation="h", y=1.04), margin=dict(l=10, r=10, t=70, b=40),
    )
    return fig


def level_2():
    st.session_state["w_actor"] = st.session_state.actor
    actor = st.selectbox("Actor", ACTOR_ORDER, key="w_actor",
                         on_change=lambda: st.session_state.update(actor=st.session_state.w_actor))
    d = df[df.actor == actor].copy().sort_values("gap", na_position="last")

    st.header(f"Level 2 · {actor}: responsibility vs vulnerability, risk by risk")
    avg_gap = d.gap.mean()
    if avg_gap < 0:
        msg = (f"For each of the 24 risks, the blue dot shows how responsible experts judge **{actor}** to be, "
               f"and the red diamond how vulnerable. Notice that vulnerability sits to the right of responsibility "
               f"on almost every row: this actor bears harm it is not expected to control.")
    else:
        msg = (f"For each of the 24 risks, the blue dot shows how responsible experts judge **{actor}** to be, "
               f"and the red diamond how vulnerable. Notice that responsibility mostly sits at or to the right of "
               f"vulnerability: experts expect this actor to act on risks it is less exposed to.")
    st.info(msg + " Rows are sorted by gap, most negative first.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg responsibility", f"{d.responsibility.mean():.2f}")
    c2.metric("Avg vulnerability", f"{d.vulnerability.mean():.2f}")
    c3.metric("Avg gap", f"{avg_gap:+.2f}")
    c4.metric("Risks where more exposed than responsible", f"{(d.gap < 0).sum()} of {d.gap.notna().sum()}")

    st.plotly_chart(dumbbell(d, "risk", f"{actor}: 24 risks", 820), width="stretch")

    if (d.note != "").any():
        for _, r in d[d.note != ""].iterrows():
            st.warning(f"**{r.risk}**: {r.note}.")
    if actor and "AI welfare" in d.risk.values:
        st.caption("AI welfare is included, but the article excludes it from its figures because experts "
                   "interpreted the question inconsistently.")

    with st.expander("Show the data table"):
        tbl = d[["risk", "responsibility", "vulnerability", "gap", "note"]].copy()
        for c in ["responsibility", "vulnerability"]:
            tbl[c] = tbl[c].map(fmt)
        tbl["gap"] = tbl["gap"].map(fmt_gap)
        st.dataframe(tbl, hide_index=True, width="stretch")

    st.subheader("Drill down")
    col_a, col_b, col_c = st.columns([3, 1, 1])
    risk = col_a.selectbox("Pick a risk to compare all actors", d.risk.tolist(), key=f"w_drill_risk_{actor}")
    col_b.write("")
    col_b.write("")
    if col_b.button("Open risk →", type="primary", width="stretch"):
        go_to(3, risk=risk)
        st.rerun()
    col_c.write("")
    col_c.write("")
    if col_c.button("← Back to all actors", width="stretch"):
        go_to(1)
        st.rerun()


# =====================================================================
# LEVEL 3 — one risk across all actors
# =====================================================================
def level_3():
    st.session_state["w_risk"] = st.session_state.risk
    risk = st.selectbox("Risk", RISKS, key="w_risk",
                        on_change=lambda: st.session_state.update(risk=st.session_state.w_risk))
    d = df[df.risk == risk].set_index("actor").reindex(ACTOR_ORDER).reset_index()

    st.header(f"Level 3 · {risk}: who is responsible, who is exposed?")
    rated = d.dropna(subset=["gap"])
    most_resp = rated.loc[rated.responsibility.idxmax()]
    most_vuln = rated.loc[rated.vulnerability.idxmax()]
    st.info(
        f"All seven actors for one risk, ordered from upstream (developers) to downstream (the public). "
        f"Notice where the blue dots and red diamonds cross over: for **{risk}**, responsibility peaks at "
        f"{most_resp.actor} ({fmt(most_resp.responsibility)}), while vulnerability peaks at "
        f"{most_vuln.actor} ({fmt(most_vuln.vulnerability)})."
    )

    c1, c2, c3 = st.columns(3)
    card(c1, "Most responsible relative to exposure", rated.loc[rated.gap.idxmax()].actor,
         f"gap {fmt_gap(rated.gap.max())}", GAP_POS)
    card(c2, "Most exposed relative to responsibility", rated.loc[rated.gap.idxmin()].actor,
         f"gap {fmt_gap(rated.gap.min())}", GAP_NEG)
    card(c3, "Spread between the two extremes", f"{rated.gap.max() - rated.gap.min():g} points",
         "how far apart the actors sit on this risk")

    st.plotly_chart(dumbbell(d, "actor", f"{risk}: all 7 actors", 480), width="stretch")

    gap_fig = go.Figure(go.Bar(
        x=rated.gap, y=rated.actor, orientation="h",
        marker_color=[GAP_POS if g >= 0 else GAP_NEG for g in rated.gap],
        text=rated.gap.map(fmt_gap), textposition="outside"))
    gap_fig.update_layout(
        title="Gap (responsibility − vulnerability)", height=360,
        xaxis=dict(range=[-4.8, 4.8], dtick=1, zeroline=True, zerolinewidth=2),
        yaxis=dict(autorange="reversed"), margin=dict(l=10, r=10, t=50, b=40))
    st.plotly_chart(gap_fig, width="stretch")

    for _, r in d[d.note != ""].iterrows():
        st.warning(f"**{r.actor}**: {r.note}.")
    if risk == "AI welfare":
        st.warning("The article leaves AI welfare out of its figures: experts interpreted this question "
                   "inconsistently, so treat these ratings with extra caution.")

    col_a, col_b = st.columns(2)
    if col_a.button("← Back to actor view", width="stretch"):
        go_to(2)
        st.rerun()
    if col_b.button("⟲ Back to all actors", width="stretch"):
        go_to(1)
        st.rerun()


{1: level_1, 2: level_2, 3: level_3}[st.session_state.level]()

st.divider()
st.caption(
    "Ratings are expert medians (1–5) from a Delphi study forecasting 2025–2030. They are judgments, not "
    "measurements; consensus was strongest at the extremes and weakest for 'moderate' ratings. "
    "Source: Saeri et al. (2026), data at osf.io/pj2qr."
)
