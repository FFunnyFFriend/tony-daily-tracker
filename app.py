#!/usr/bin/env python3
"""
Tony's Daily Check-In 🐱
A simple, local-only Streamlit app for tracking an 18yo cat's CKD symptoms.
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------------------
DATA_FILE = Path(__file__).parent / "tony_health_data.json"

st.set_page_config(
    page_title="Tony's Daily Check-In 🐱",
    page_icon="🐱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------------------
# Data helpers
# --------------------------------------------------------------------------------------
def generate_sample_data(num_days: int = 30) -> list[dict]:
    """Create realistic sample data for an 18-year-old cat with stage 3 CKD."""
    entries = []
    today = date.today()

    for i in range(num_days - 1, -1, -1):
        d = today - timedelta(days=i)

        # Defaults
        vomiting = False
        vomiting_count = 0
        vomiting_notes = ""
        diarrhea = False
        diarrhea_count = 0
        diarrhea_consistency = ""
        diarrhea_notes = ""
        energy_level = 4
        litter_pee = 3
        litter_poop = 1
        litter_notes = ""
        other_notes = ""

        # Pattern for CKD cat: occasional vomiting (common), fluctuating energy,
        # PU/PD (higher pee counts), occasional soft stool.
        if i % 4 == 0 and i > 1:
            vomiting = True
            vomiting_count = 2 if i % 8 == 0 else 1
            vomiting_notes = "hairball" if i % 11 == 0 else ("ate too fast" if i % 7 == 0 else "")

        if i % 9 == 2:
            diarrhea = True
            diarrhea_count = 1
            diarrhea_consistency = "soft"
            diarrhea_notes = "loose"

        if i == 5:
            diarrhea = True
            diarrhea_count = 2
            diarrhea_consistency = "watery"
            diarrhea_notes = "urgent, small amounts"

        if i % 6 == 0:
            litter_pee = 4  # polydipsia/polyuria hint
            other_notes = "Drinking more water"

        if i % 13 == 1:
            other_notes = "Vet recheck - values stable"

        # Energy dips with symptoms, occasional great days
        energy_level = 4
        if vomiting or diarrhea:
            energy_level = 3
        if vomiting and diarrhea:
            energy_level = 2
        if i % 5 == 0 and not (vomiting or diarrhea):
            energy_level = 5
        if i == 2:
            energy_level = 2  # a rough day

        # A couple of very good recent days for contrast
        if i == 1:
            vomiting = False
            diarrhea = False
            energy_level = 5
            litter_pee = 3
            other_notes = "Zoomies after dinner! Appetite good."

        entry = {
            "date": d.isoformat(),
            "vomiting": vomiting,
            "vomiting_count": vomiting_count,
            "vomiting_notes": vomiting_notes,
            "diarrhea": diarrhea,
            "diarrhea_consistency": diarrhea_consistency,
            "diarrhea_count": diarrhea_count,
            "diarrhea_notes": diarrhea_notes,
            "energy_level": energy_level,
            "litter_pee": litter_pee,
            "litter_poop": litter_poop,
            "litter_notes": litter_notes,
            "other_notes": other_notes,
        }
        entries.append(entry)

    # Return newest first (nice for UI)
    entries.sort(key=lambda x: x["date"], reverse=True)
    return entries


def load_data() -> list[dict]:
    if not DATA_FILE.exists():
        samples = generate_sample_data()
        save_data(samples)
        return samples

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            return []
        # Basic cleanup / sort
        data = [e for e in data if isinstance(e, dict) and e.get("date")]
        data.sort(key=lambda x: x["date"], reverse=True)
        return data
    except Exception:
        return []


def save_data(data_list: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data_list, f, indent=2, ensure_ascii=False)


def upsert_entry(data_list: list[dict], new_entry: dict) -> list[dict]:
    """Insert or replace entry for the same date. Returns newly sorted list (newest first)."""
    target = new_entry["date"]
    new_list = [e for e in data_list if e.get("date") != target]
    new_list.append(new_entry)
    new_list.sort(key=lambda x: x["date"], reverse=True)
    return new_list


def get_entry_for_date(data_list: list[dict], target: date) -> dict | None:
    dstr = target.isoformat()
    for e in data_list:
        if e.get("date") == dstr:
            return e
    return None


def entries_to_df(data_list: list[dict]) -> pd.DataFrame:
    if not data_list:
        cols = [
            "date", "vomiting", "vomiting_count", "vomiting_notes",
            "diarrhea", "diarrhea_count", "diarrhea_consistency", "diarrhea_notes",
            "energy_level", "litter_pee", "litter_poop", "litter_notes", "other_notes"
        ]
        return pd.DataFrame(columns=cols)
    df = pd.DataFrame(data_list)
    df["date"] = pd.to_datetime(df["date"])
    for col in ["energy_level", "vomiting_count", "diarrhea_count", "litter_pee", "litter_poop"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    for col in ["vomiting", "diarrhea"]:
        if col in df.columns:
            df[col] = df[col].astype(bool)
    return df.sort_values("date")


# --------------------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------------------
def render_sidebar(entries: list[dict]) -> None:
    with st.sidebar:
        st.markdown("### 🐱 Tony Tracker")
        st.caption("Stage 3 CKD • 18 years young")
        st.markdown("---")

        st.markdown(f"**Total entries:** {len(entries)}")
        if entries:
            latest = entries[0]["date"]
            st.caption(f"Latest entry: {latest}")

        st.markdown("---")

        # Global full export (always available)
        if entries:
            full_df = pd.DataFrame(entries)
            st.download_button(
                label="📥 Export ALL data (CSV)",
                data=full_df.to_csv(index=False).encode("utf-8"),
                file_name=f"tony_health_log_{date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.caption("No data to export yet.")

        st.markdown("---")

        with st.expander("⚠️ Danger zone"):
            if st.button("Reseed sample data (overwrites everything)", use_container_width=True):
                samples = generate_sample_data(30)
                save_data(samples)
                st.success("Sample data restored!")
                st.rerun()
            st.caption("Use this to experiment or reset the log.")

        st.markdown("---")
        st.caption("Data file:")
        st.code(str(DATA_FILE), language=None)
        st.caption("Everything is stored locally. Copy this folder + the .json to back up or move computers.")


# --------------------------------------------------------------------------------------
# Main App
# --------------------------------------------------------------------------------------
def main():
    entries = load_data()
    render_sidebar(entries)

    # Header
    st.title("Tony's Daily Check-In 🐱")
    st.caption("Fast logging • Clear trends • Vet-ready exports • 100% local")

    # Gentle nudge / status
    today_entry = get_entry_for_date(entries, date.today())
    if today_entry:
        st.success("Today's entry is logged. You can update it anytime below.")
    else:
        st.info("No entry logged for today yet. The form below defaults to today.")

    # Jump-to-date support from History tab
    default_log_date = date.today()
    if st.session_state.get("jump_to_date"):
        try:
            default_log_date = date.fromisoformat(st.session_state["jump_to_date"])
        except Exception:
            pass

    # ------------------------------------------------------------------------------
    # TABS
    # ------------------------------------------------------------------------------
    tab_log, tab_dash, tab_history = st.tabs(
        ["📝 Log Entry", "📊 Dashboard & Trends", "📜 History & Edit"]
    )

    # ==========================================================================
    # LOG ENTRY TAB
    # ==========================================================================
    with tab_log:
        st.header("Quick daily log")

        # Date picker (drives pre-filling)
        log_date = st.date_input(
            "Date",
            value=default_log_date,
            help="Pick any date. If an entry already exists it will load automatically so you can edit it.",
        )

        # Clear the jump target once user is here (they can still change the picker)
        if st.session_state.get("jump_to_date"):
            st.session_state.pop("jump_to_date", None)

        existing = get_entry_for_date(entries, log_date)

        # Template / quick-fill state
        if "log_template" not in st.session_state:
            st.session_state.log_template = {}

        tpl = st.session_state.log_template

        def get_val(key, fallback):
            if key in tpl:
                return tpl[key]
            if existing and key in existing:
                return existing[key]
            return fallback

        # Quick templates (super fast daily use)
        st.markdown("**Quick templates** — click one, tweak if needed, then Save")
        qt = st.columns(5)
        template_buttons = [
            ("✅ Good day (E5)", {"energy_level": 5, "vomiting": False, "diarrhea": False, "litter_pee": 2, "litter_poop": 1}),
            ("😐 Normal (E4)", {"energy_level": 4, "vomiting": False, "diarrhea": False}),
            ("😔 Low energy (E2)", {"energy_level": 2, "vomiting": False, "diarrhea": False}),
            ("🤮 Vomit day", {"vomiting": True, "vomiting_count": 1, "energy_level": 3}),
            ("🧹 Clear symptoms", {"vomiting": False, "diarrhea": False, "vomiting_count": 0, "diarrhea_count": 0}),
        ]
        for idx, (label, template) in enumerate(template_buttons):
            if qt[idx].button(label, key=f"tpl_{idx}", use_container_width=True):
                st.session_state.log_template = template
                st.rerun()

        st.divider()

        # --- Vomiting ---
        st.markdown("**Vomiting**")
        v_col1, v_col2 = st.columns([0.28, 0.72])
        with v_col1:
            vomiting = st.checkbox(
                "Vomiting today?",
                value=get_val("vomiting", False),
                key="log_vomiting",
            )
        with v_col2:
            if vomiting:
                v_count = st.number_input(
                    "Times",
                    min_value=1,
                    max_value=20,
                    value=int(get_val("vomiting_count", 1)),
                    step=1,
                    key="log_vcount",
                )
                v_notes = st.text_input(
                    "Notes (hairball, bile, food, etc.)",
                    value=get_val("vomiting_notes", ""),
                    key="log_vnotes",
                )
            else:
                v_count = 0
                v_notes = ""

        # --- Diarrhea / Stool ---
        st.markdown("**Diarrhea / Stool**")
        d_col1, d_col2 = st.columns([0.28, 0.72])
        with d_col1:
            diarrhea = st.checkbox(
                "Diarrhea or abnormal stool?",
                value=get_val("diarrhea", False),
                key="log_diarrhea",
            )
        with d_col2:
            if diarrhea:
                d_count = st.number_input(
                    "Times",
                    min_value=1,
                    max_value=12,
                    value=int(get_val("diarrhea_count", 1)),
                    step=1,
                    key="log_dcount",
                )
                d_consistency = st.text_input(
                    "Consistency (soft, watery, loose, normal...)",
                    value=get_val("diarrhea_consistency", "soft"),
                    key="log_dconsist",
                )
                d_notes = st.text_input(
                    "Stool notes",
                    value=get_val("diarrhea_notes", ""),
                    key="log_dnotes",
                )
            else:
                d_count = 0
                d_consistency = ""
                d_notes = ""

        # --- Energy ---
        st.markdown("**Energy level**")
        energy_labels = {
            1: "1 — Very lethargic (barely moving)",
            2: "2 — Low energy, mostly resting",
            3: "3 — Quiet but responsive",
            4: "4 — Normal, some playfulness",
            5: "5 — Active with zoomies!",
        }
        energy = st.select_slider(
            "Energy (1 = very lethargic, 5 = normal/active)",
            options=[1, 2, 3, 4, 5],
            value=int(get_val("energy_level", 4)),
            format_func=lambda x: energy_labels[x],
            key="log_energy",
        )

        # --- Litter box ---
        st.markdown("**Litter box use**")
        l1, l2, l3 = st.columns(3)
        with l1:
            litter_pee = st.number_input(
                "Pees (clumps / observed)",
                min_value=0,
                max_value=15,
                value=int(get_val("litter_pee", 3)),
                step=1,
                key="log_pee",
                help="Helpful for tracking PU/PD in CKD",
            )
        with l2:
            litter_poop = st.number_input(
                "Poops",
                min_value=0,
                max_value=8,
                value=int(get_val("litter_poop", 1)),
                step=1,
                key="log_poop",
            )
        with l3:
            litter_notes = st.text_input(
                "Litter notes (amount, straining, very little pee, etc.)",
                value=get_val("litter_notes", ""),
                key="log_lnotes",
            )

        # --- Other notes ---
        other_notes = st.text_area(
            "Other notes / symptoms (appetite, thirst, hiding, grooming, meds, weight, etc.)",
            value=get_val("other_notes", ""),
            height=85,
            key="log_other",
        )

        st.divider()

        # Save button
        save_label = f"💾 Save / Update entry for {log_date.isoformat()}"
        if st.button(save_label, type="primary", use_container_width=True):
            new_entry = {
                "date": log_date.isoformat(),
                "vomiting": bool(vomiting),
                "vomiting_count": int(v_count),
                "vomiting_notes": (v_notes or "").strip(),
                "diarrhea": bool(diarrhea),
                "diarrhea_consistency": (d_consistency or "").strip(),
                "diarrhea_count": int(d_count),
                "diarrhea_notes": (d_notes or "").strip(),
                "energy_level": int(energy),
                "litter_pee": int(litter_pee),
                "litter_poop": int(litter_poop),
                "litter_notes": (litter_notes or "").strip(),
                "other_notes": (other_notes or "").strip(),
            }
            updated = upsert_entry(entries, new_entry)
            save_data(updated)
            # Clear any active template
            st.session_state.log_template = {}
            st.success(f"Saved entry for {log_date.isoformat()} 🐾")
            st.rerun()

        # Helpful hint
        if existing:
            st.caption("Editing an existing entry — any changes will overwrite the previous data for this date.")
        else:
            st.caption("This will create a new entry for the selected date.")

    # ==========================================================================
    # DASHBOARD TAB
    # ==========================================================================
    with tab_dash:
        st.header("Trends & Insights")

        # Period selector
        period_options = ["Last 7 days", "Last 14 days", "Last 30 days", "All time", "Custom range"]
        period = st.radio(
            "Time window for charts & stats",
            options=period_options,
            horizontal=True,
            index=2,
            key="dash_period",
        )

        today_d = date.today()
        if period == "Last 7 days":
            start_d = today_d - timedelta(days=6)
            end_d = today_d
        elif period == "Last 14 days":
            start_d = today_d - timedelta(days=13)
            end_d = today_d
        elif period == "Last 30 days":
            start_d = today_d - timedelta(days=29)
            end_d = today_d
        elif period == "All time":
            start_d = date(2020, 1, 1)
            end_d = today_d
        else:  # Custom
            c1, c2 = st.columns(2)
            start_d = c1.date_input("Start date", value=today_d - timedelta(days=29), key="dash_start")
            end_d = c2.date_input("End date", value=today_d, key="dash_end")

        # Filter
        filtered = [
            e for e in entries
            if start_d <= date.fromisoformat(e["date"]) <= end_d
        ]

        if not filtered:
            st.warning("No entries in the selected date range.")
        else:
            fdf = entries_to_df(filtered)

            # Stats
            st.subheader("Period summary")
            m1, m2, m3, m4 = st.columns(4)
            days_logged = len(fdf)
            m1.metric("Days logged", days_logged)
            avg_energy = round(fdf["energy_level"].mean(), 1)
            m2.metric("Average energy", f"{avg_energy} / 5")
            vomit_days = int(fdf["vomiting"].sum())
            m3.metric("Days with vomiting", f"{vomit_days} / {days_logged}")
            diarr_days = int(fdf["diarrhea"].sum())
            m4.metric("Days with diarrhea/stool issues", f"{diarr_days} / {days_logged}")

            st.caption(
                f"In this window Tony vomited on **{vomit_days}** days and had stool issues on **{diarr_days}** days. "
                f"Average energy level: **{avg_energy}**."
            )

            # Energy line chart
            st.subheader("Energy level trend")
            energy_sorted = fdf.sort_values("date")
            energy_fig = px.line(
                energy_sorted,
                x="date",
                y="energy_level",
                markers=True,
                labels={"energy_level": "Energy (1–5)", "date": "Date"},
            )
            energy_fig.update_layout(height=300, yaxis=dict(range=[0.7, 5.3], dtick=1))
            energy_fig.update_traces(line_color="#0d9488", marker=dict(color="#0d9488", size=7))
            st.plotly_chart(energy_fig, use_container_width=True)

            # Symptom counts bar chart
            st.subheader("Vomiting & diarrhea / stool incidents")
            symptom_df = energy_sorted[["date", "vomiting_count", "diarrhea_count"]].copy()
            symptom_long = symptom_df.melt(
                id_vars="date",
                value_vars=["vomiting_count", "diarrhea_count"],
                var_name="Type",
                value_name="Count",
            )
            symptom_long["Type"] = symptom_long["Type"].map({
                "vomiting_count": "Vomiting",
                "diarrhea_count": "Diarrhea / stool",
            })
            bar_fig = px.bar(
                symptom_long,
                x="date",
                y="Count",
                color="Type",
                barmode="group",
                color_discrete_map={"Vomiting": "#f59e0b", "Diarrhea / stool": "#ef4444"},
            )
            bar_fig.update_layout(height=300, legend_title_text="")
            st.plotly_chart(bar_fig, use_container_width=True)

            # At-a-glance visual strip (most recent in range)
            st.subheader("At-a-glance (newest in range)")
            glance = energy_sorted.sort_values("date", ascending=False).head(14)
            if len(glance) > 0:
                for start in range(0, len(glance), 7):
                    chunk = glance.iloc[start : start + 7]
                    cols = st.columns(7)
                    for i, (_, row) in enumerate(chunk.iterrows()):
                        with cols[i]:
                            dstr = str(row["date"].date())[5:]  # MM-DD
                            e = int(row["energy_level"])
                            vc = int(row["vomiting_count"])
                            dc = int(row["diarrhea_count"])
                            pee = int(row["litter_pee"])
                            poop = int(row["litter_poop"])

                            if vc > 0 and dc > 0:
                                sym = f"🔴 V{vc} D{dc}"
                            elif vc > 0:
                                sym = f"🟠 V{vc}"
                            elif dc > 0:
                                sym = f"🟡 D{dc}"
                            else:
                                sym = "🟢 OK" if e >= 4 else "⚪ quiet"

                            litter = f"{pee}p/{poop}💩"
                            st.markdown(
                                f"<div style='font-size:0.78rem; line-height:1.15; padding:6px 4px; "
                                f"border:1px solid #64748b33; border-radius:6px; text-align:center; "
                                f"background:#f8fafc22'>"
                                f"<strong>{dstr}</strong><br>E{e} • {litter}<br>{sym}</div>",
                                unsafe_allow_html=True,
                            )

            # Mini table of the period
            st.subheader("Entries in selected period")
            disp = fdf.copy()
            disp["Date"] = disp["date"].dt.strftime("%Y-%m-%d")
            disp["V"] = disp.apply(lambda r: f"{int(r.vomiting_count)}" if r.vomiting else "—", axis=1)
            disp["D"] = disp.apply(
                lambda r: f"{int(r.diarrhea_count)} ({r.diarrhea_consistency})" if r.diarrhea else "—", axis=1
            )
            disp["Litter"] = disp.apply(lambda r: f"{int(r.litter_pee)}p / {int(r.litter_poop)}poo", axis=1)
            show = disp[["Date", "energy_level", "V", "D", "Litter", "other_notes"]].rename(
                columns={"energy_level": "Energy", "other_notes": "Notes"}
            )
            st.dataframe(show, use_container_width=True, hide_index=True, height=280)

    # ==========================================================================
    # HISTORY TAB
    # ==========================================================================
    with tab_history:
        st.header("Full history — filter, search, edit or delete")

        # Filters
        f1, f2, f3 = st.columns([1.6, 1.6, 3])
        with f1:
            h_from = st.date_input("From", value=date.today() - timedelta(days=60), key="hist_from")
        with f2:
            h_to = st.date_input("To", value=date.today(), key="hist_to")
        with f3:
            h_search = st.text_input(
                "Search notes (vomiting, stool, litter, other)",
                placeholder="hairball, straining, thirst...",
                key="hist_search",
            )

        c1, c2, c3 = st.columns(3)
        only_vomit = c1.checkbox("Show only vomiting days", key="only_v")
        only_diarr = c2.checkbox("Show only diarrhea/stool days", key="only_d")
        hide_good = c3.checkbox("Hide good days (E≥4 + no symptoms)", key="hide_good")

        # Build filtered view
        hdf = entries_to_df(entries)
        hdf = hdf[(hdf["date"] >= pd.to_datetime(h_from)) & (hdf["date"] <= pd.to_datetime(h_to))]

        if h_search.strip():
            s = h_search.lower().strip()
            mask = (
                hdf.get("vomiting_notes", "").str.lower().str.contains(s, na=False)
                | hdf.get("diarrhea_notes", "").str.lower().str.contains(s, na=False)
                | hdf.get("litter_notes", "").str.lower().str.contains(s, na=False)
                | hdf.get("other_notes", "").str.lower().str.contains(s, na=False)
            )
            hdf = hdf[mask]

        if only_vomit:
            hdf = hdf[hdf["vomiting"]]
        if only_diarr:
            hdf = hdf[hdf["diarrhea"]]
        if hide_good:
            good = (hdf["energy_level"] >= 4) & (~hdf["vomiting"]) & (~hdf["diarrhea"])
            hdf = hdf[~good]

        # Status column + friendly display
        if len(hdf) > 0:
            hdf = hdf.copy()
            hdf["Status"] = hdf.apply(
                lambda r: (
                    "🔴 Multiple"
                    if (r.vomiting and r.diarrhea)
                    else (
                        "🟠 Vomit"
                        if r.vomiting
                        else ("🟡 Stool issue" if r.diarrhea else ("🟢 Good" if r.energy_level >= 4 else "⚪ Low energy"))
                    )
                ),
                axis=1,
            )
            hdf["Date"] = hdf["date"].dt.strftime("%Y-%m-%d")
            hdf["Vomit"] = hdf.apply(
                lambda r: f"Yes ({int(r.vomiting_count)})" if r.vomiting else "No", axis=1
            )
            hdf["Diarrhea"] = hdf.apply(
                lambda r: f"Yes ({r.diarrhea_consistency})" if r.diarrhea else "No", axis=1
            )
            hdf["Litter"] = hdf.apply(
                lambda r: f"{int(r.litter_pee)} pee / {int(r.litter_poop)} poop", axis=1
            )
            hdf["Notes"] = hdf.apply(
                lambda r: " • ".join(
                    filter(
                        None,
                        [r.vomiting_notes, r.diarrhea_notes, r.litter_notes, r.other_notes],
                    )
                )[:140],
                axis=1,
            )

            view = hdf[["Date", "Status", "energy_level", "Vomit", "Diarrhea", "Litter", "Notes"]].rename(
                columns={"energy_level": "Energy"}
            )

            st.dataframe(view, use_container_width=True, hide_index=True, height=420)

            # Export filtered
            st.download_button(
                "📥 Download CSV of this filtered view",
                data=hdf.to_csv(index=False).encode("utf-8"),
                file_name=f"tony_filtered_{h_from}_{h_to}.csv",
                mime="text/csv",
            )
        else:
            st.info("No entries match the current filters.")

        st.divider()

        # Edit / delete controls
        st.subheader("Edit or delete an entry")
        all_dates_sorted = sorted([e["date"] for e in entries], reverse=True)
        sel_date = st.selectbox(
            "Select date",
            options=[""] + all_dates_sorted,
            format_func=lambda x: "— choose a date —" if not x else x,
            key="hist_sel_date",
        )

        if sel_date:
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button(f"📝 Edit {sel_date} (go to Log tab)", use_container_width=True):
                    st.session_state["jump_to_date"] = sel_date
                    st.info("Switch to the **📝 Log Entry** tab — the date and data are already loaded.")
            with col_b:
                if st.button(f"🗑️ Delete entry for {sel_date}", type="secondary", use_container_width=True):
                    remaining = [e for e in entries if e.get("date") != sel_date]
                    save_data(remaining)
                    st.warning(f"Deleted entry for {sel_date}.")
                    st.rerun()

        st.caption("Tip: You can also just go to the Log tab and pick any date with the date picker — existing data loads automatically.")

    # Footer note
    st.markdown("---")
    st.caption(
        "Tony's Daily Check-In • Data is saved only in tony_health_data.json (local file) • "
        "Not a substitute for veterinary care"
    )


if __name__ == "__main__":
    main()
