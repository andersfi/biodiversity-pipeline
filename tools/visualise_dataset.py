"""
Streamlit visualisation dashboard for biodiversity pipeline datasets.

Usage:
    streamlit run tools/visualise_dataset.py -- --dataset datasets/fmsf

Four tabs:
  Map              — sampling locations coloured by species richness / catch / year
  Species Overview — bar charts and summary table
  Sampling Effort  — events, net-nights, and lakes surveyed per year
  Data Quality     — renders data_quality_report.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium


# --------------------------------------------------------------------------- #
# CLI args (Streamlit passes everything after "--" to sys.argv)
# --------------------------------------------------------------------------- #
def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--dataset",
        default="datasets/fmsf",
        help="Path to the dataset folder (must contain processed/ sub-directory)",
    )
    args, _ = parser.parse_known_args()
    return args


# --------------------------------------------------------------------------- #
# Data loading (cached so Streamlit doesn't reload on every widget interaction)
# --------------------------------------------------------------------------- #
@st.cache_data
def load_data(dataset_path: str) -> dict[str, pd.DataFrame]:
    base = Path(dataset_path)
    processed = base / "processed"

    def _read(name: str) -> pd.DataFrame:
        p = processed / name
        if p.exists():
            return pd.read_csv(p, dtype=str, na_values=["", "nan"])
        return pd.DataFrame()

    event = _read("event.csv")
    occ   = _read("occurrence.csv")
    humb  = _read("humboldt.csv")
    emof  = _read("emof.csv")

    # Coerce numeric columns that are stored as strings
    for col in ["decimalLatitude", "decimalLongitude"]:
        if col in event.columns:
            event[col] = pd.to_numeric(event[col], errors="coerce")
    for col in ["individualCount", "organismQuantity"]:
        if col in occ.columns:
            occ[col] = pd.to_numeric(occ[col], errors="coerce")
    if "samplingEffortValue" in humb.columns:
        humb["samplingEffortValue"] = pd.to_numeric(
            humb["samplingEffortValue"], errors="coerce"
        )

    return {"event": event, "occurrence": occ, "humboldt": humb, "emof": emof}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _gear_level(event: pd.DataFrame) -> pd.DataFrame:
    """Return only gear-level (L1) event rows — those with a non-empty parentEventID."""
    if "parentEventID" not in event.columns:
        return event
    return event[event["parentEventID"].notna() & (event["parentEventID"] != "")]


def _extract_year(event: pd.DataFrame) -> pd.Series:
    """Parse 4-digit year from eventDate (handles YYYY, YYYY-MM, YYYY-MM-DD)."""
    if "eventDate" not in event.columns:
        return pd.Series(dtype="Int64", index=event.index)
    return (
        event["eventDate"]
        .str[:4]
        .pipe(pd.to_numeric, errors="coerce")
        .astype("Int64")
    )


# --------------------------------------------------------------------------- #
# Tab: Map
# --------------------------------------------------------------------------- #
def tab_map(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Sampling locations")

    event = _gear_level(data["event"])
    occ   = data["occurrence"]

    if event.empty or "decimalLatitude" not in event.columns:
        st.warning("No coordinate data found in event.csv.")
        return

    mapped = event.dropna(subset=["decimalLatitude", "decimalLongitude"]).copy()
    if mapped.empty:
        st.warning("No events have coordinates.")
        return

    # ── Colour selector ──────────────────────────────────────────────────── #
    colour_by = st.selectbox(
        "Colour markers by",
        ["Species richness", "Total individuals", "Year"],
    )

    # Compute per-event metrics from occurrences
    if not occ.empty and "eventID" in occ.columns and "eventID" in mapped.columns:
        richness = (
            occ[occ["vernacularName"].notna()]
            .groupby("eventID")["vernacularName"]
            .nunique()
            .rename("species_richness")
        )
        total_ind = (
            occ.groupby("eventID")["individualCount"]
            .sum()
            .rename("total_individuals")
        )
        mapped = mapped.join(richness,    on="eventID", how="left")
        mapped = mapped.join(total_ind,   on="eventID", how="left")
        mapped["species_richness"]  = mapped["species_richness"].fillna(0)
        mapped["total_individuals"] = mapped["total_individuals"].fillna(0)
    else:
        mapped["species_richness"]  = 0
        mapped["total_individuals"] = 0

    mapped["year"] = _extract_year(mapped)

    # Map value column to marker colour via quantile bins
    val_col = {
        "Species richness":   "species_richness",
        "Total individuals":  "total_individuals",
        "Year":               "year",
    }[colour_by]

    mapped["_val"] = pd.to_numeric(mapped[val_col], errors="coerce").fillna(0)
    vmin, vmax = mapped["_val"].min(), mapped["_val"].max()

    def _colour(v: float) -> str:
        if vmax == vmin:
            return "#3186cc"
        t = (v - vmin) / (vmax - vmin)
        r = int(50  + t * 200)
        g = int(100 - t * 60)
        b = int(200 - t * 150)
        return f"#{r:02x}{g:02x}{b:02x}"

    # Build folium map centred on data
    centre_lat = mapped["decimalLatitude"].mean()
    centre_lon = mapped["decimalLongitude"].mean()
    fmap = folium.Map(location=[centre_lat, centre_lon], zoom_start=8, tiles="CartoDB positron")

    for _, row in mapped.iterrows():
        lat = row["decimalLatitude"]
        lon = row["decimalLongitude"]
        name     = row.get("waterBody") or row.get("locality") or row.get("eventID", "")
        ev_id    = row.get("eventID", "")
        ev_date  = row.get("eventDate", "")
        richness = int(row.get("species_richness", 0))
        total    = int(row.get("total_individuals", 0))
        yr       = str(row.get("year", ""))

        popup_html = (
            f"<b>{name}</b><br>"
            f"eventID: {ev_id}<br>"
            f"Date: {ev_date}<br>"
            f"Species richness: {richness}<br>"
            f"Total individuals: {total}<br>"
            f"Year: {yr}"
        )
        colour = _colour(float(row["_val"]))
        folium.CircleMarker(
            location=[lat, lon],
            radius=6,
            color=colour,
            fill=True,
            fill_color=colour,
            fill_opacity=0.8,
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=name,
        ).add_to(fmap)

    st_folium(fmap, width=None, height=550)

    with st.expander("Event table"):
        cols = [c for c in [
            "eventID", "eventDate", "waterBody", "stateProvince",
            "decimalLatitude", "decimalLongitude", "samplingProtocol",
            "samplingEffort", "species_richness", "total_individuals",
        ] if c in mapped.columns]
        st.dataframe(mapped[cols].sort_values("eventDate"), use_container_width=True)


# --------------------------------------------------------------------------- #
# Tab: Species Overview
# --------------------------------------------------------------------------- #
def tab_species(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Species overview")

    occ = data["occurrence"]
    if occ.empty:
        st.warning("occurrence.csv is empty or missing.")
        return

    # ── Summary table ────────────────────────────────────────────────────── #
    grp = (
        occ[occ["vernacularName"].notna()]
        .groupby(["vernacularName", "scientificName"], dropna=False)
        .agg(
            occurrences    = ("occurrenceID",   "count"),
            total_ind      = ("individualCount", "sum"),
            events         = ("eventID",         "nunique"),
        )
        .reset_index()
        .sort_values("total_ind", ascending=False)
    )
    grp["total_ind"] = grp["total_ind"].fillna(0).astype(int)

    st.dataframe(
        grp.rename(columns={
            "vernacularName":  "Vernacular name",
            "scientificName":  "Scientific name",
            "occurrences":     "Occurrences",
            "total_ind":       "Total individuals",
            "events":          "Events (gear deployments)",
        }),
        use_container_width=True,
        hide_index=True,
    )

    # ── Bar chart: total individuals per species ─────────────────────────── #
    st.markdown("#### Total individuals per species")
    fig_ind = px.bar(
        grp.sort_values("total_ind"),
        x="total_ind",
        y="vernacularName",
        orientation="h",
        labels={"total_ind": "Total individuals", "vernacularName": ""},
        color="total_ind",
        color_continuous_scale="Blues",
    )
    fig_ind.update_layout(showlegend=False, coloraxis_showscale=False, height=350)
    st.plotly_chart(fig_ind, use_container_width=True)

    # ── Bar chart: events per species ────────────────────────────────────── #
    st.markdown("#### Events where species was caught")
    fig_ev = px.bar(
        grp.sort_values("events"),
        x="events",
        y="vernacularName",
        orientation="h",
        labels={"events": "Gear deployments (events)", "vernacularName": ""},
        color="events",
        color_continuous_scale="Greens",
    )
    fig_ev.update_layout(showlegend=False, coloraxis_showscale=False, height=350)
    st.plotly_chart(fig_ev, use_container_width=True)

    # ── Species richness per lake ─────────────────────────────────────────── #
    st.markdown("#### Species richness per lake (top 20)")
    event = data["event"]
    if not event.empty and "waterBody" in event.columns:
        ev_body = event[["eventID", "waterBody"]].dropna(subset=["waterBody"])
        merged  = occ.merge(ev_body, on="eventID", how="left")
        richness_lake = (
            merged[merged["vernacularName"].notna()]
            .groupby("waterBody")["vernacularName"]
            .nunique()
            .sort_values(ascending=False)
            .head(20)
            .reset_index()
            .rename(columns={"vernacularName": "species_richness"})
        )
        fig_r = px.bar(
            richness_lake.sort_values("species_richness"),
            x="species_richness",
            y="waterBody",
            orientation="h",
            labels={"species_richness": "Species richness", "waterBody": "Lake"},
            color="species_richness",
            color_continuous_scale="Oranges",
        )
        fig_r.update_layout(showlegend=False, coloraxis_showscale=False, height=450)
        st.plotly_chart(fig_r, use_container_width=True)


# --------------------------------------------------------------------------- #
# Tab: Sampling Effort
# --------------------------------------------------------------------------- #
def tab_effort(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Sampling effort over time")

    event = _gear_level(data["event"]).copy()
    humb  = data["humboldt"]

    if event.empty:
        st.warning("No gear-level events found.")
        return

    event["year"] = _extract_year(event)
    event_yr = event.dropna(subset=["year"])

    # ── Events per year ──────────────────────────────────────────────────── #
    ev_per_year = (
        event_yr.groupby("year")
        .agg(
            n_events  = ("eventID",   "count"),
            n_lakes   = ("waterBody", "nunique"),
        )
        .reset_index()
    )

    # ── Net-nights per year (from humboldt samplingEffortValue) ──────────── #
    if not humb.empty and "eventID" in humb.columns:
        humb2 = humb[["eventID", "samplingEffortValue"]].copy()
        humb2["samplingEffortValue"] = pd.to_numeric(
            humb2["samplingEffortValue"], errors="coerce"
        )
        ev_humb = event_yr[["eventID", "year"]].merge(humb2, on="eventID", how="left")
        nn_per_year = (
            ev_humb.groupby("year")["samplingEffortValue"]
            .sum()
            .reset_index()
            .rename(columns={"samplingEffortValue": "net_nights"})
        )
        ev_per_year = ev_per_year.merge(nn_per_year, on="year", how="left")
    else:
        ev_per_year["net_nights"] = 0

    ev_per_year["year"] = ev_per_year["year"].astype(str)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Gear deployments per year")
        fig1 = px.bar(
            ev_per_year,
            x="year", y="n_events",
            labels={"year": "Year", "n_events": "Gear deployments"},
            color_discrete_sequence=["#3186cc"],
        )
        fig1.update_layout(height=300)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.markdown("#### Lakes surveyed per year")
        fig2 = px.bar(
            ev_per_year,
            x="year", y="n_lakes",
            labels={"year": "Year", "n_lakes": "Unique lakes"},
            color_discrete_sequence=["#2ca02c"],
        )
        fig2.update_layout(height=300)
        st.plotly_chart(fig2, use_container_width=True)

    if "net_nights" in ev_per_year.columns and ev_per_year["net_nights"].notna().any():
        st.markdown("#### Net-nights per year")
        fig3 = px.bar(
            ev_per_year,
            x="year", y="net_nights",
            labels={"year": "Year", "net_nights": "Net-nights"},
            color_discrete_sequence=["#d62728"],
        )
        fig3.update_layout(height=300)
        st.plotly_chart(fig3, use_container_width=True)

    with st.expander("Effort table"):
        st.dataframe(ev_per_year, use_container_width=True, hide_index=True)

    # ── Protocol breakdown ────────────────────────────────────────────────── #
    if "samplingProtocol" in event.columns:
        st.markdown("#### Gear type breakdown")
        prot = (
            event["samplingProtocol"]
            .value_counts()
            .reset_index()
            .rename(columns={"samplingProtocol": "Protocol", "count": "Events"})
        )
        fig4 = px.pie(prot, names="Protocol", values="Events", hole=0.4)
        fig4.update_layout(height=350)
        st.plotly_chart(fig4, use_container_width=True)


# --------------------------------------------------------------------------- #
# Tab: Data Quality
# --------------------------------------------------------------------------- #
def tab_quality(dataset_path: str) -> None:
    st.subheader("Data quality report")

    report_path = Path(dataset_path) / "data_quality_report.md"
    if not report_path.exists():
        st.warning(
            f"`data_quality_report.md` not found at `{report_path}`. "
            "Run the pipeline script to generate it."
        )
        return

    content = report_path.read_text(encoding="utf-8")
    st.markdown(content)

    log_path = Path(dataset_path) / "logs" / "quality_log.md"
    if log_path.exists():
        with st.expander("Historical quality log"):
            st.markdown(log_path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# Main app
# --------------------------------------------------------------------------- #
def main() -> None:
    st.set_page_config(
        page_title="Biodiversity Dataset Viewer",
        page_icon="🦋",
        layout="wide",
    )

    args = _parse_args()
    dataset_path = args.dataset

    # Verify the dataset folder exists
    proc = Path(dataset_path) / "processed"
    if not proc.exists():
        st.error(
            f"No `processed/` sub-directory found at `{dataset_path}`. "
            "Make sure the path is correct and the pipeline has been run."
        )
        st.stop()

    dataset_name = Path(dataset_path).name.upper()
    st.title(f"Dataset: {dataset_name}")
    st.caption(f"Source: `{dataset_path}/processed/`")

    data = load_data(dataset_path)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["🗺 Map", "🐟 Species Overview", "📊 Sampling Effort", "✅ Data Quality"]
    )

    with tab1:
        tab_map(data)

    with tab2:
        tab_species(data)

    with tab3:
        tab_effort(data)

    with tab4:
        tab_quality(dataset_path)


if __name__ == "__main__":
    main()
