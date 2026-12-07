# Who Is Responsible, Who Is Vulnerable? — AI Risk Dashboard

Interactive Streamlit dashboard for Assignment #4 (Data Visualization).

**Data:** expert-median responsibility and vulnerability ratings (1–5) for 7 AI actors × 24 AI risks, from
Saeri et al. (2026), *Prioritization of Risks from Artificial Intelligence: A Delphi Study of 272 International Experts*.
Full source data: https://osf.io/pj2qr

**Levels**
1. All actors: average responsibility vs vulnerability, plus a gap heatmap for every actor × risk
2. One actor: that actor's 24 risks, sorted by gap
3. One risk: all 7 actors compared

**Data notes:** one row that was split across two lines in the provided file was rejoined (values unchanged);
Affected Stakeholder × Competitive dynamics is unrated in the source and shown as n/a; AI welfare is included
but flagged, as the article excludes it from its figures.

Run locally: `pip install -r requirements.txt` then `streamlit run app.py`
