"""
Streamlit visualisation dashboard for biodiversity pipeline datasets.

Usage:
    streamlit run tools/visualise_dataset.py -- --dataset datasets/fmsf

Tabs:
  Map              — click a locality → event table; click event → Occurrences tab
  Occurrences      — click an occurrence → Detail tab
  Occurrence Detail— GBIF-style record card
  Species Overview — bar charts and summary table
  Sampling Effort  — events, net-nights, and lakes surveyed per year
  Data Quality     — renders data_quality_report.md
"""

from __future__ import annotations

import argparse
from pathlib import Path

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium


# --------------------------------------------------------------------------- #
# CLI args
# --------------------------------------------------------------------------- #
def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--dataset", default="datasets/fmsf")
    args, _ = parser.parse_known_args()
    return args


# --------------------------------------------------------------------------- #
# Data loading
# --------------------------------------------------------------------------- #
@st.cache_data
def load_data(dataset_path: str) -> dict[str, pd.DataFrame]:
    base = Path(dataset_path)
    processed = base / "processed"

    def _read(name: str) -> pd.DataFrame:
        p = processed / name
        return pd.read_csv(p, dtype=str, na_values=["", "nan"]) if p.exists() else pd.DataFrame()

    event = _read("event.csv")
    occ   = _read("occurrence.csv")
    humb  = _read("humboldt.csv")
    emof  = _read("emof.csv")

    for col in ["decimalLatitude", "decimalLongitude"]:
        if col in event.columns:
            event[col] = pd.to_numeric(event[col], errors="coerce")
    for col in ["individualCount", "organismQuantity"]:
        if col in occ.columns:
            occ[col] = pd.to_numeric(occ[col], errors="coerce")
    if "samplingEffortValue" in humb.columns:
        humb["samplingEffortValue"] = pd.to_numeric(humb["samplingEffortValue"], errors="coerce")

    return {"event": event, "occurrence": occ, "humboldt": humb, "emof": emof}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _gear_level(event: pd.DataFrame) -> pd.DataFrame:
    if "parentEventID" not in event.columns:
        return event
    return event[event["parentEventID"].notna() & (event["parentEventID"] != "")]


def _extract_year(event: pd.DataFrame) -> pd.Series:
    if "eventDate" not in event.columns:
        return pd.Series(dtype="Int64", index=event.index)
    return event["eventDate"].str[:4].pipe(pd.to_numeric, errors="coerce").astype("Int64")


def _locality_label(row: pd.Series) -> str:
    for col in ("waterBody", "locality", "locationID", "eventID"):
        val = row.get(col)
        if val and str(val) not in ("nan", ""):
            return str(val)
    return "Unknown"


def _val_or_dash(d: dict, key: str) -> str:
    v = d.get(key)
    if v is None or (isinstance(v, float) and pd.isna(v)) or str(v) in ("nan", ""):
        return "—"
    return str(v)


# --------------------------------------------------------------------------- #
# Tab: Map  (with inline event table on locality click)
# --------------------------------------------------------------------------- #
def tab_map(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Sampling locations")

    gear_events = _gear_level(data["event"])
    occ = data["occurrence"]

    if gear_events.empty or "decimalLatitude" not in gear_events.columns:
        st.warning("No coordinate data found in event.csv.")
        return

    mapped = gear_events.dropna(subset=["decimalLatitude", "decimalLongitude"]).copy()
    if mapped.empty:
        st.warning("No events have coordinates.")
        return

    colour_by = st.selectbox("Colour markers by", ["Species richness", "Total individuals", "Year"])

    # Per-event metrics
    if not occ.empty and "eventID" in occ.columns and "eventID" in mapped.columns:
        richness = (
            occ[occ["vernacularName"].notna()]
            .groupby("eventID")["vernacularName"].nunique().rename("species_richness")
        )
        total_ind = occ.groupby("eventID")["individualCount"].sum().rename("total_individuals")
        mapped = mapped.join(richness, on="eventID", how="left")
        mapped = mapped.join(total_ind, on="eventID", how="left")

    if "species_richness" not in mapped.columns:
        mapped["species_richness"] = 0
    else:
        mapped["species_richness"] = mapped["species_richness"].fillna(0)

    if "total_individuals" not in mapped.columns:
        mapped["total_individuals"] = 0
    else:
        mapped["total_individuals"] = mapped["total_individuals"].fillna(0)

    mapped["year"] = _extract_year(mapped)
    mapped["_locality"] = mapped.apply(_locality_label, axis=1)

    # Aggregate per locality for map markers
    loc_agg = (
        mapped.groupby("_locality")
        .agg(
            decimalLatitude=("decimalLatitude", "mean"),
            decimalLongitude=("decimalLongitude", "mean"),
            species_richness=("species_richness", "max"),
            total_individuals=("total_individuals", "sum"),
            n_events=("eventID", "count"),
        )
        .reset_index()
    )

    if colour_by == "Year":
        yr_med = mapped.groupby("_locality")["year"].median().rename("year_med")
        loc_agg = loc_agg.join(yr_med, on="_locality")
        loc_agg["_val"] = loc_agg["year_med"].fillna(0)
    elif colour_by == "Total individuals":
        loc_agg["_val"] = loc_agg["total_individuals"].fillna(0)
    else:
        loc_agg["_val"] = loc_agg["species_richness"].fillna(0)

    vmin, vmax = float(loc_agg["_val"].min()), float(loc_agg["_val"].max())

    def _colour(v: float) -> str:
        if vmax == vmin:
            return "#3186cc"
        t = (v - vmin) / (vmax - vmin)
        return f"#{int(50+t*200):02x}{int(100-t*60):02x}{int(200-t*150):02x}"

    centre_lat = loc_agg["decimalLatitude"].mean()
    centre_lon = loc_agg["decimalLongitude"].mean()
    fmap = folium.Map(location=[centre_lat, centre_lon], zoom_start=8, tiles="CartoDB positron")

    selected_locality = st.session_state.get("selected_locality")

    for _, row in loc_agg.iterrows():
        loc = row["_locality"]
        is_selected = loc == selected_locality
        colour = "#e63946" if is_selected else _colour(float(row["_val"]))
        popup_html = (
            f"<b>{loc}</b><br>"
            f"Events: {int(row['n_events'])}<br>"
            f"Species richness: {int(row['species_richness'])}<br>"
            f"Total individuals: {int(row['total_individuals'])}"
        )
        folium.CircleMarker(
            location=[row["decimalLatitude"], row["decimalLongitude"]],
            radius=11 if is_selected else 7,
            color=colour,
            fill=True,
            fill_color=colour,
            fill_opacity=0.9,
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=loc,
        ).add_to(fmap)

    map_data = st_folium(fmap, width=None, height=520)

    # Detect locality click via tooltip
    clicked_tooltip = (map_data or {}).get("last_object_clicked_tooltip")
    if clicked_tooltip and clicked_tooltip != selected_locality:
        st.session_state["selected_locality"] = clicked_tooltip
        st.session_state.pop("selected_event_id", None)
        st.session_state.pop("selected_occurrence", None)
        st.rerun()

    # ── Event table for selected locality ────────────────────────────────── #
    selected_locality = st.session_state.get("selected_locality")
    if not selected_locality:
        st.info("Click a location on the map to see its events.")
        return

    st.markdown(f"### Events at: **{selected_locality}**")
    loc_events = mapped[mapped["_locality"] == selected_locality].copy()

    display_cols = [c for c in [
        "eventID", "eventDate", "samplingProtocol", "samplingEffort",
        "species_richness", "total_individuals", "decimalLatitude", "decimalLongitude",
    ] if c in loc_events.columns]

    loc_display = loc_events[display_cols].reset_index(drop=True)
    if "eventDate" in loc_display.columns:
        loc_display = loc_display.sort_values("eventDate").reset_index(drop=True)

    st.caption("Click a row to explore its occurrences in the **Occurrences** tab.")
    event_sel = st.dataframe(
        loc_display,
        key="event_table",
        on_select="rerun",
        selection_mode="single-row",
        hide_index=True,
        use_container_width=True,
    )

    if event_sel.selection.rows:
        chosen_id = loc_display.iloc[event_sel.selection.rows[0]]["eventID"]
        if chosen_id != st.session_state.get("selected_event_id"):
            st.session_state["selected_event_id"] = chosen_id
            st.session_state.pop("selected_occurrence", None)
            st.rerun()


# --------------------------------------------------------------------------- #
# Tab: Occurrences  (driven by selected_event_id in session state)
# --------------------------------------------------------------------------- #
def tab_occurrences(data: dict[str, pd.DataFrame]) -> None:
    event_id = st.session_state.get("selected_event_id")

    if not event_id:
        st.info("Select an event on the **Map** tab to view its occurrences here.")
        return

    st.subheader(f"Occurrences — event `{event_id}`")

    # Event summary strip
    event = data["event"]
    ev_rows = event[event["eventID"] == event_id]
    if not ev_rows.empty:
        r = ev_rows.iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Date", _val_or_dash(r, "eventDate"))
        c2.metric("Locality", _val_or_dash(r, "waterBody") if _val_or_dash(r, "waterBody") != "—" else _val_or_dash(r, "locality"))
        c3.metric("Protocol", _val_or_dash(r, "samplingProtocol"))
        c4.metric("Effort", _val_or_dash(r, "samplingEffort"))

    occ = data["occurrence"]
    if occ.empty:
        st.warning("occurrence.csv is empty or missing.")
        return

    ev_occ = occ[occ["eventID"] == event_id].copy().reset_index(drop=True)
    if ev_occ.empty:
        st.warning("No occurrences recorded for this event.")
        return

    display_cols = [c for c in [
        "occurrenceID", "vernacularName", "scientificName",
        "individualCount", "organismQuantity", "organismQuantityType",
        "occurrenceStatus", "recordedBy",
    ] if c in ev_occ.columns]

    st.caption("Click a row to see the full occurrence record in the **Occurrence Detail** tab.")
    occ_sel = st.dataframe(
        ev_occ[display_cols],
        key="occ_table",
        on_select="rerun",
        selection_mode="single-row",
        hide_index=True,
        use_container_width=True,
    )

    if occ_sel.selection.rows:
        chosen = ev_occ.iloc[occ_sel.selection.rows[0]].to_dict()
        existing = st.session_state.get("selected_occurrence") or {}
        if chosen.get("occurrenceID") != existing.get("occurrenceID"):
            st.session_state["selected_occurrence"] = chosen
            st.rerun()


# --------------------------------------------------------------------------- #
# Tab: Occurrence Detail  (GBIF-style record card)
# --------------------------------------------------------------------------- #
def tab_occurrence_detail(data: dict[str, pd.DataFrame]) -> None:
    occ = st.session_state.get("selected_occurrence")

    if not occ:
        st.info("Select an occurrence on the **Occurrences** tab to see its full record here.")
        return

    sci_name  = _val_or_dash(occ, "scientificName")
    vern_name = _val_or_dash(occ, "vernacularName")
    heading   = f"*{sci_name}*" if sci_name != "—" else "Occurrence detail"
    if vern_name != "—":
        heading += f"  ·  {vern_name}"
    st.subheader(heading)

    gbif_id = _val_or_dash(occ, "scientificNameID")
    if gbif_id != "—":
        st.markdown(f"**GBIF taxon:** [{gbif_id}]({gbif_id})")

    st.divider()

    # ── Taxonomy ──────────────────────────────────────────────────────────── #
    st.markdown("#### Taxonomy")
    tax_fields = [
        ("Kingdom", "kingdom"), ("Phylum", "phylum"),
        ("Class", "class"),    ("Order", "order"),
        ("Family", "family"),  ("Genus", "genus"),
        ("Species", "specificEpithet"), ("Rank", "taxonRank"),
    ]
    cols = st.columns(4)
    for i, (label, key) in enumerate(tax_fields):
        cols[i % 4].metric(label, _val_or_dash(occ, key))

    st.divider()

    # ── Occurrence record ─────────────────────────────────────────────────── #
    st.markdown("#### Record")
    c1, c2, c3 = st.columns(3)
    c1.metric("Individuals",     _val_or_dash(occ, "individualCount"))
    c2.metric("Quantity",        _val_or_dash(occ, "organismQuantity"))
    c3.metric("Quantity type",   _val_or_dash(occ, "organismQuantityType"))

    c4, c5, c6 = st.columns(3)
    c4.metric("Status",          _val_or_dash(occ, "occurrenceStatus"))
    c5.metric("Basis of record", _val_or_dash(occ, "basisOfRecord"))
    c6.metric("Recorded by",     _val_or_dash(occ, "recordedBy"))

    id_by   = _val_or_dash(occ, "identifiedBy")
    id_date = _val_or_dash(occ, "dateIdentified")
    id_rem  = _val_or_dash(occ, "identificationRemarks")
    if any(v != "—" for v in (id_by, id_date, id_rem)):
        st.markdown("#### Identification")
        ci1, ci2, ci3 = st.columns(3)
        ci1.metric("Identified by",  id_by)
        ci2.metric("Date identified", id_date)
        ci3.metric("Remarks",        id_rem)

    occ_rem = _val_or_dash(occ, "occurrenceRemarks")
    if occ_rem != "—":
        st.markdown(f"**Occurrence remarks:** {occ_rem}")

    st.divider()

    # ── Location (from linked event) ──────────────────────────────────────── #
    st.markdown("#### Location")
    event = data["event"]
    event_id = occ.get("eventID", "")
    ev_row = event[event["eventID"] == event_id] if not event.empty and event_id else pd.DataFrame()

    if not ev_row.empty:
        r = ev_row.iloc[0].to_dict()
        cl1, cl2, cl3 = st.columns(3)
        cl1.metric("Water body",  _val_or_dash(r, "waterBody"))
        cl2.metric("Date",        _val_or_dash(r, "eventDate"))
        cl3.metric("Municipality", _val_or_dash(r, "municipality"))

        lat = r.get("decimalLatitude")
        lon = r.get("decimalLongitude")
        if pd.notna(lat) and pd.notna(lon):
            cl4, cl5, cl6 = st.columns(3)
            cl4.metric("Latitude",  f"{float(lat):.6f}")
            cl5.metric("Longitude", f"{float(lon):.6f}")
            cl6.metric("Datum",     _val_or_dash(r, "geodeticDatum"))

            mini_map = folium.Map(location=[float(lat), float(lon)], zoom_start=10, tiles="CartoDB positron")
            folium.Marker(
                location=[float(lat), float(lon)],
                popup=_val_or_dash(r, "waterBody"),
                tooltip=sci_name,
            ).add_to(mini_map)
            st_folium(mini_map, width=None, height=260, key="detail_map")

        depth_min = _val_or_dash(r, "minimumDepthInMeters")
        depth_max = _val_or_dash(r, "maximumDepthInMeters")
        if depth_min != "—" or depth_max != "—":
            st.markdown(f"**Depth:** {depth_min} – {depth_max} m")

        habitat = _val_or_dash(r, "habitat")
        if habitat != "—":
            st.markdown(f"**Habitat:** {habitat}")

    st.divider()

    # ── Full raw record ───────────────────────────────────────────────────── #
    with st.expander("All fields (raw record)"):
        clean = {k: v for k, v in occ.items()
                 if v is not None and not (isinstance(v, float) and pd.isna(v))
                 and str(v) not in ("nan", "")}
        st.json(clean)


# --------------------------------------------------------------------------- #
# Tab: Species Overview
# --------------------------------------------------------------------------- #
def tab_species(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Species overview")
    occ = data["occurrence"]
    if occ.empty:
        st.warning("occurrence.csv is empty or missing.")
        return

    grp = (
        occ[occ["vernacularName"].notna()]
        .groupby(["vernacularName", "scientificName"], dropna=False)
        .agg(occurrences=("occurrenceID", "count"),
             total_ind=("individualCount", "sum"),
             events=("eventID", "nunique"))
        .reset_index()
        .sort_values("total_ind", ascending=False)
    )
    grp["total_ind"] = grp["total_ind"].fillna(0).astype(int)

    st.dataframe(
        grp.rename(columns={
            "vernacularName": "Vernacular name", "scientificName": "Scientific name",
            "occurrences": "Occurrences", "total_ind": "Total individuals",
            "events": "Events (gear deployments)",
        }),
        use_container_width=True, hide_index=True,
    )

    st.markdown("#### Total individuals per species")
    fig_ind = px.bar(grp.sort_values("total_ind"), x="total_ind", y="vernacularName",
                     orientation="h", labels={"total_ind": "Total individuals", "vernacularName": ""},
                     color="total_ind", color_continuous_scale="Blues")
    fig_ind.update_layout(showlegend=False, coloraxis_showscale=False, height=350)
    st.plotly_chart(fig_ind, use_container_width=True)

    st.markdown("#### Events where species was caught")
    fig_ev = px.bar(grp.sort_values("events"), x="events", y="vernacularName",
                    orientation="h", labels={"events": "Gear deployments", "vernacularName": ""},
                    color="events", color_continuous_scale="Greens")
    fig_ev.update_layout(showlegend=False, coloraxis_showscale=False, height=350)
    st.plotly_chart(fig_ev, use_container_width=True)

    event = data["event"]
    if not event.empty and "waterBody" in event.columns:
        st.markdown("#### Species richness per lake (top 20)")
        ev_body = event[["eventID", "waterBody"]].dropna(subset=["waterBody"])
        merged  = occ.merge(ev_body, on="eventID", how="left")
        richness_lake = (
            merged[merged["vernacularName"].notna()]
            .groupby("waterBody")["vernacularName"].nunique()
            .sort_values(ascending=False).head(20)
            .reset_index().rename(columns={"vernacularName": "species_richness"})
        )
        fig_r = px.bar(richness_lake.sort_values("species_richness"),
                       x="species_richness", y="waterBody", orientation="h",
                       labels={"species_richness": "Species richness", "waterBody": "Lake"},
                       color="species_richness", color_continuous_scale="Oranges")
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

    ev_per_year = (
        event_yr.groupby("year")
        .agg(n_events=("eventID", "count"), n_lakes=("waterBody", "nunique"))
        .reset_index()
    )

    if not humb.empty and "eventID" in humb.columns:
        humb2 = humb[["eventID", "samplingEffortValue"]].copy()
        humb2["samplingEffortValue"] = pd.to_numeric(humb2["samplingEffortValue"], errors="coerce")
        ev_humb = event_yr[["eventID", "year"]].merge(humb2, on="eventID", how="left")
        nn_per_year = (
            ev_humb.groupby("year")["samplingEffortValue"].sum()
            .reset_index().rename(columns={"samplingEffortValue": "net_nights"})
        )
        ev_per_year = ev_per_year.merge(nn_per_year, on="year", how="left")
    else:
        ev_per_year["net_nights"] = 0

    ev_per_year["year"] = ev_per_year["year"].astype(str)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Gear deployments per year")
        fig1 = px.bar(ev_per_year, x="year", y="n_events",
                      labels={"year": "Year", "n_events": "Gear deployments"},
                      color_discrete_sequence=["#3186cc"])
        fig1.update_layout(height=300)
        st.plotly_chart(fig1, use_container_width=True)
    with col2:
        st.markdown("#### Lakes surveyed per year")
        fig2 = px.bar(ev_per_year, x="year", y="n_lakes",
                      labels={"year": "Year", "n_lakes": "Unique lakes"},
                      color_discrete_sequence=["#2ca02c"])
        fig2.update_layout(height=300)
        st.plotly_chart(fig2, use_container_width=True)

    if "net_nights" in ev_per_year.columns and ev_per_year["net_nights"].notna().any():
        st.markdown("#### Net-nights per year")
        fig3 = px.bar(ev_per_year, x="year", y="net_nights",
                      labels={"year": "Year", "net_nights": "Net-nights"},
                      color_discrete_sequence=["#d62728"])
        fig3.update_layout(height=300)
        st.plotly_chart(fig3, use_container_width=True)

    with st.expander("Effort table"):
        st.dataframe(ev_per_year, use_container_width=True, hide_index=True)

    if "samplingProtocol" in event.columns:
        st.markdown("#### Gear type breakdown")
        prot = (
            event["samplingProtocol"].value_counts().reset_index()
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
        st.warning(f"`data_quality_report.md` not found at `{report_path}`.")
        return
    st.markdown(report_path.read_text(encoding="utf-8"))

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

    proc = Path(dataset_path) / "processed"
    if not proc.exists():
        st.error(f"No `processed/` sub-directory found at `{dataset_path}`.")
        st.stop()

    dataset_name = Path(dataset_path).name.upper()
    st.title(f"Dataset: {dataset_name}")
    st.caption(f"Source: `{dataset_path}/processed/`")

    data = load_data(dataset_path)

    # Build tab list dynamically — more tabs unlock as you drill down
    tab_labels = ["🗺 Map"]
    if st.session_state.get("selected_event_id"):
        tab_labels.append("🔍 Occurrences")
    if st.session_state.get("selected_occurrence"):
        tab_labels.append("🦟 Occurrence Detail")
    tab_labels += ["🐟 Species Overview", "📊 Sampling Effort", "✅ Data Quality"]

    tabs = st.tabs(tab_labels)
    tab_iter = iter(tabs)

    with next(tab_iter):
        tab_map(data)

    if st.session_state.get("selected_event_id"):
        with next(tab_iter):
            tab_occurrences(data)

    if st.session_state.get("selected_occurrence"):
        with next(tab_iter):
            tab_occurrence_detail(data)

    with next(tab_iter):
        tab_species(data)

    with next(tab_iter):
        tab_effort(data)

    with next(tab_iter):
        tab_quality(dataset_path)


if __name__ == "__main__":
    main()
