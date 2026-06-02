"""
FastAPI browser for biodiversity pipeline datasets.

Usage:
    DATASET=datasets/fmsf uvicorn tools.browse_dataset:app --reload

Pages:
    /                           — list of localities
    /locality/{name}            — events at a locality
    /event/{event_id}           — event detail + occurrences
    /occurrence/{occurrence_id} — occurrence detail
    /log                        — latest pipeline log
"""

from __future__ import annotations

import os
import urllib.parse
from functools import lru_cache
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

# --------------------------------------------------------------------------- #
# Dataset path — set via env variable DATASET (default: datasets/fmsf)
# --------------------------------------------------------------------------- #
DATASET_PATH = Path(os.environ.get("DATASET", "datasets/fmsf"))
PROCESSED    = DATASET_PATH / "processed"
LOGS_DIR     = DATASET_PATH / "logs"

app = FastAPI(title="Dataset browser")


# --------------------------------------------------------------------------- #
# Data loading (cached for the lifetime of the process)
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=1)
def _load() -> dict[str, pd.DataFrame]:
    def _read(name: str) -> pd.DataFrame:
        p = PROCESSED / name
        return pd.read_csv(p, dtype=str, na_values=["", "nan"]) if p.exists() else pd.DataFrame()

    return {
        "event":      _read("event.csv"),
        "occurrence": _read("occurrence.csv"),
        "humboldt":   _read("humboldt.csv"),
        "emof":       _read("emof.csv"),
    }


def _latest_log() -> str:
    if not LOGS_DIR.exists():
        return ""
    logs = sorted(LOGS_DIR.glob("run_*.log"), reverse=True)
    return logs[0].read_text(encoding="utf-8") if logs else ""


# --------------------------------------------------------------------------- #
# Shared HTML shell
# --------------------------------------------------------------------------- #
CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: system-ui, sans-serif; font-size: 14px;
       background: #f7f8fa; color: #1a1a2e; }
a { color: #2563eb; text-decoration: none; }
a:hover { text-decoration: underline; }
nav { background: #1a1a2e; padding: 10px 24px; display: flex;
      align-items: center; gap: 8px; font-size: 13px; }
nav a { color: #93c5fd; }
nav span { color: #64748b; }
.container { max-width: 1100px; margin: 0 auto; padding: 24px 16px; }
h1 { font-size: 22px; margin-bottom: 4px; }
h2 { font-size: 17px; margin: 24px 0 10px; color: #374151; }
.subtitle { color: #6b7280; font-size: 13px; margin-bottom: 20px; }
table { width: 100%; border-collapse: collapse; background: white;
        border-radius: 8px; overflow: hidden;
        box-shadow: 0 1px 3px rgba(0,0,0,.08); }
th { background: #1e293b; color: #e2e8f0; text-align: left;
     padding: 9px 12px; font-size: 12px; font-weight: 600;
     text-transform: uppercase; letter-spacing: .04em; }
td { padding: 9px 12px; border-bottom: 1px solid #f1f5f9;
     vertical-align: top; }
tr:last-child td { border-bottom: none; }
tr:hover td { background: #f8fafc; }
.tag { display: inline-block; background: #dbeafe; color: #1e40af;
       border-radius: 4px; padding: 1px 7px; font-size: 12px; }
.tag-green { background: #dcfce7; color: #166534; }
.tag-orange { background: #ffedd5; color: #9a3412; }
.card { background: white; border-radius: 8px; padding: 20px 24px;
        box-shadow: 0 1px 3px rgba(0,0,0,.08); margin-bottom: 20px; }
.field-table td:first-child { color: #6b7280; font-size: 12px;
                               font-weight: 600; white-space: nowrap;
                               width: 220px; }
.field-table td:last-child { font-family: ui-monospace, monospace;
                              font-size: 13px; word-break: break-all; }
.empty { color: #9ca3af; font-style: italic; }
details { margin-top: 16px; }
summary { cursor: pointer; color: #2563eb; font-size: 13px;
          padding: 6px 0; user-select: none; }
summary:hover { text-decoration: underline; }
pre { background: #0f172a; color: #94a3b8; padding: 16px;
      border-radius: 6px; font-size: 12px; overflow-x: auto;
      white-space: pre-wrap; max-height: 400px; overflow-y: auto; }
.meta-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px,1fr));
             gap: 12px; margin-bottom: 16px; }
.meta-item { background: #f8fafc; border-radius: 6px; padding: 10px 14px;
             border-left: 3px solid #3b82f6; }
.meta-item .label { font-size: 11px; color: #6b7280; font-weight: 600;
                    text-transform: uppercase; letter-spacing: .04em; }
.meta-item .value { font-size: 14px; color: #111827; margin-top: 2px;
                    font-family: ui-monospace, monospace; }
"""

LEAFLET_HEAD = """
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>
    .leaflet-map { height: 420px; border-radius: 8px;
                   box-shadow: 0 1px 3px rgba(0,0,0,.12); margin-bottom: 24px; }
  </style>"""


def _shell(title: str, breadcrumbs: list[tuple[str, str]], body: str,
           include_leaflet: bool = False) -> str:
    crumbs_html = ""
    for i, (label, href) in enumerate(breadcrumbs):
        if i:
            crumbs_html += ' <span>›</span> '
        if href:
            crumbs_html += f'<a href="{href}">{label}</a>'
        else:
            crumbs_html += f'<span style="color:#e2e8f0">{label}</span>'

    extra_head = LEAFLET_HEAD if include_leaflet else ""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title}</title>
  <style>{CSS}</style>
  {extra_head}
</head>
<body>
  <nav>{crumbs_html}</nav>
  <div class="container">
    {body}
  </div>
</body>
</html>"""


def _val(v) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)) or str(v) in ("nan", ""):
        return '<span class="empty">—</span>'
    return str(v)


def _enc(s: str) -> str:
    return urllib.parse.quote(str(s), safe="")


def _field_rows(d: dict, skip: set | None = None) -> str:
    skip = skip or set()
    rows = []
    for k, v in d.items():
        if k in skip:
            continue
        rows.append(f"<tr><td>{k}</td><td>{_val(v)}</td></tr>")
    return "\n".join(rows)


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #

@app.get("/", response_class=HTMLResponse)
def index():
    data  = _load()
    event = data["event"]
    occ   = data["occurrence"]

    # Group events by locality (waterBody preferred, fallback locality/eventID)
    def locality_of(row):
        for col in ("waterBody", "locality", "locationID"):
            v = row.get(col)
            if v and str(v) not in ("nan", ""):
                return str(v)
        return str(row.get("eventID", "Unknown"))

    # Only use leaf events (those with a parentEventID, i.e. gear-level)
    if "parentEventID" in event.columns:
        gear = event[event["parentEventID"].notna() & (event["parentEventID"] != "")].copy()
    else:
        gear = event.copy()

    gear["_locality"] = gear.apply(locality_of, axis=1)

    # Merge occurrence counts
    if not occ.empty and "eventID" in occ.columns:
        richness = (
            occ[occ["vernacularName"].notna() if "vernacularName" in occ.columns else occ.index.notna()]
            .groupby("eventID")["scientificName"].nunique().rename("n_species")
        )
        gear = gear.join(richness, on="eventID", how="left")
        gear["n_species"] = gear["n_species"].fillna(0).astype(int)
    else:
        gear["n_species"] = 0

    loc_summary = (
        gear.groupby("_locality")
        .agg(
            n_events  = ("eventID", "count"),
            n_species = ("n_species", "sum"),
            years     = ("eventDate", lambda s: ", ".join(sorted(set(str(x)[:4] for x in s if pd.notna(x))))),
        )
        .reset_index()
        .sort_values("_locality")
    )

    rows = ""
    for _, r in loc_summary.iterrows():
        loc  = r["_locality"]
        href = f"/locality/{_enc(loc)}"
        rows += (
            f"<tr>"
            f"<td><a href='{href}'>{loc}</a></td>"
            f"<td>{int(r['n_events'])}</td>"
            f"<td>{int(r['n_species'])}</td>"
            f"<td>{r['years']}</td>"
            f"</tr>\n"
        )

    # Coordinates per locality (mean of all gear events with coords)
    for col in ("decimalLatitude", "decimalLongitude"):
        if col in gear.columns:
            gear[col] = pd.to_numeric(gear[col], errors="coerce")

    loc_coords = pd.DataFrame()
    if "decimalLatitude" in gear.columns and "decimalLongitude" in gear.columns:
        loc_coords = (
            gear.dropna(subset=["decimalLatitude", "decimalLongitude"])
            .groupby("_locality")
            .agg(lat=("decimalLatitude", "mean"), lon=("decimalLongitude", "mean"))
            .reset_index()
        )

    # Build Leaflet marker JS
    markers_js = ""
    map_center = "[65, 15]"  # fallback: Norway
    map_zoom   = 5
    if not loc_coords.empty:
        map_center = f"[{loc_coords['lat'].mean():.5f}, {loc_coords['lon'].mean():.5f}]"
        map_zoom   = 8
        loc_summary_coords = loc_summary.merge(loc_coords, on="_locality", how="left")
        for _, r in loc_summary_coords.iterrows():
            if pd.isna(r.get("lat")):
                continue
            loc  = r["_locality"].replace("'", "\\'")
            href = f"/locality/{_enc(r['_locality'])}"
            popup = (
                f"<b><a href=\\'{href}\\'>{loc}</a></b><br>"
                f"Events: {int(r['n_events'])}<br>"
                f"Species: {int(r['n_species'])}<br>"
                f"Years: {r['years']}"
            )
            markers_js += (
                f"L.circleMarker([{r['lat']:.5f},{r['lon']:.5f}], "
                f"{{radius:7,color:'#1e40af',fillColor:'#3b82f6',"
                f"fillOpacity:0.8,weight:1.5}})"
                f".bindPopup('{popup}').addTo(map);\n"
            )

    leaflet_block = f"""
    <div id="map" class="leaflet-map"></div>
    <script>
      var map = L.map('map').setView({map_center}, {map_zoom});
      L.tileLayer('https://{{s}}.basemaps.cartocdn.com/light_all/{{z}}/{{x}}/{{y}}{{r}}.png',
        {{attribution:'&copy; OpenStreetMap &amp; CartoDB', maxZoom:19}}).addTo(map);
      {markers_js}
    </script>""" if markers_js else ""

    dataset_name = DATASET_PATH.name.upper()
    body = f"""
    <h1>Dataset: {dataset_name}</h1>
    <p class="subtitle">Source: <code>{PROCESSED}</code> &nbsp;·&nbsp;
       {len(event)} events &nbsp;·&nbsp; {len(occ)} occurrences &nbsp;·&nbsp;
       <a href="/log">Latest log</a></p>

    {leaflet_block}

    <h2>Localities ({len(loc_summary)})</h2>
    <table>
      <thead><tr>
        <th>Locality</th><th>Events</th><th>Species (total)</th><th>Years sampled</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table>
    """
    return _shell(dataset_name, [("🏠 Home", "")], body, include_leaflet=bool(markers_js))


@app.get("/locality/{locality:path}", response_class=HTMLResponse)
def locality_page(locality: str):
    locality = urllib.parse.unquote(locality)
    data  = _load()
    event = data["event"]
    occ   = data["occurrence"]

    def locality_of(row):
        for col in ("waterBody", "locality", "locationID"):
            v = row.get(col)
            if v and str(v) not in ("nan", ""):
                return str(v)
        return str(row.get("eventID", "Unknown"))

    event["_locality"] = event.apply(locality_of, axis=1)
    loc_events = event[event["_locality"] == locality].copy()
    if loc_events.empty:
        raise HTTPException(status_code=404, detail=f"Locality '{locality}' not found")

    # Merge species count
    if not occ.empty and "eventID" in occ.columns:
        spp = occ.groupby("eventID")["scientificName"].nunique().rename("n_species")
        loc_events = loc_events.join(spp, on="eventID", how="left")
        loc_events["n_species"] = loc_events["n_species"].fillna(0).astype(int)
    else:
        loc_events["n_species"] = 0

    if "eventDate" in loc_events.columns:
        loc_events = loc_events.sort_values("eventDate")

    show_cols = [c for c in (
        "eventID", "parentEventID", "eventDate", "samplingProtocol",
        "samplingEffort", "sampleSizeValue", "sampleSizeUnit", "n_species",
    ) if c in loc_events.columns or c == "n_species"]

    header = "".join(f"<th>{c}</th>" for c in show_cols)
    rows = ""
    for _, r in loc_events.iterrows():
        eid = r.get("eventID", "")
        cells = ""
        for c in show_cols:
            v = r.get(c, "")
            if c == "eventID":
                cells += f"<td><a href='/event/{_enc(eid)}'>{_val(v)}</a></td>"
            else:
                cells += f"<td>{_val(v)}</td>"
        rows += f"<tr>{cells}</tr>\n"

    body = f"""
    <h1>{locality}</h1>
    <p class="subtitle">{len(loc_events)} events</p>

    <table>
      <thead><tr>{header}</tr></thead>
      <tbody>{rows}</tbody>
    </table>
    """
    crumbs = [("🏠 Home", "/"), (locality, "")]
    return _shell(locality, crumbs, body)


@app.get("/event/{event_id:path}", response_class=HTMLResponse)
def event_page(event_id: str):
    event_id = urllib.parse.unquote(event_id)
    data  = _load()
    event = data["event"]
    occ   = data["occurrence"]
    humb  = data["humboldt"]

    ev_rows = event[event["eventID"] == event_id]
    if ev_rows.empty:
        raise HTTPException(status_code=404, detail=f"Event '{event_id}' not found")

    ev = ev_rows.iloc[0].to_dict()

    def locality_of(r):
        for col in ("waterBody", "locality", "locationID"):
            v = r.get(col)
            if v and str(v) not in ("nan", ""):
                return str(v)
        return r.get("eventID", "Unknown")

    locality = locality_of(ev)

    # ── Meta grid ────────────────────────────────────────────────────────── #
    meta_keys = ["eventDate", "samplingProtocol", "samplingEffort",
                 "sampleSizeValue", "sampleSizeUnit", "waterBody",
                 "decimalLatitude", "decimalLongitude", "municipality",
                 "stateProvince", "habitat"]
    meta_items = ""
    for k in meta_keys:
        v = _val(ev.get(k))
        meta_items += f'<div class="meta-item"><div class="label">{k}</div><div class="value">{v}</div></div>\n'

    # ── All event fields ─────────────────────────────────────────────────── #
    all_event_fields = _field_rows(ev)

    # ── Humboldt row ─────────────────────────────────────────────────────── #
    humb_section = ""
    if not humb.empty and "eventID" in humb.columns:
        h_rows = humb[humb["eventID"] == event_id]
        if not h_rows.empty:
            h = h_rows.iloc[0].to_dict()
            humb_section = f"""
            <h2>Humboldt Core extension</h2>
            <div class="card">
              <table class="field-table"><tbody>
                {_field_rows(h, skip={"eventID"})}
              </tbody></table>
            </div>"""

    # ── Occurrences ───────────────────────────────────────────────────────── #
    ev_occ = occ[occ["eventID"] == event_id] if not occ.empty and "eventID" in occ.columns else pd.DataFrame()

    occ_rows = ""
    if not ev_occ.empty:
        show = [c for c in (
            "occurrenceID", "vernacularName", "scientificName",
            "individualCount", "organismQuantity", "organismQuantityType",
            "occurrenceStatus", "occurrenceRemarks",
        ) if c in ev_occ.columns]
        occ_header = "".join(f"<th>{c}</th>" for c in show)
        for _, r in ev_occ.iterrows():
            oid = r.get("occurrenceID", "")
            cells = ""
            for c in show:
                v = r.get(c, "")
                if c == "occurrenceID":
                    cells += f"<td><a href='/occurrence/{_enc(oid)}'>{_val(v)}</a></td>"
                else:
                    cells += f"<td>{_val(v)}</td>"
            occ_rows += f"<tr>{cells}</tr>\n"
        occ_table = f"""
        <h2>Occurrences ({len(ev_occ)})</h2>
        <table>
          <thead><tr>{occ_header}</tr></thead>
          <tbody>{occ_rows}</tbody>
        </table>"""
    else:
        occ_table = '<p class="empty">No occurrences linked to this event.</p>'

    # ── Log ───────────────────────────────────────────────────────────────── #
    log_text = _latest_log()
    log_section = f"""
    <details>
      <summary>Pipeline log (latest run)</summary>
      <pre>{log_text or "No log found."}</pre>
    </details>"""

    body = f"""
    <h1>{event_id}</h1>
    <p class="subtitle">Locality: <a href="/locality/{_enc(locality)}">{locality}</a></p>

    <div class="meta-grid">{meta_items}</div>

    {occ_table}

    {humb_section}

    <h2>All event fields</h2>
    <div class="card">
      <table class="field-table"><tbody>
        {all_event_fields}
      </tbody></table>
    </div>

    {log_section}
    """
    crumbs = [("🏠 Home", "/"), (locality, f"/locality/{_enc(locality)}"), (event_id, "")]
    return _shell(event_id, crumbs, body)


@app.get("/occurrence/{occurrence_id:path}", response_class=HTMLResponse)
def occurrence_page(occurrence_id: str):
    occurrence_id = urllib.parse.unquote(occurrence_id)
    data = _load()
    occ  = data["occurrence"]
    event = data["event"]

    occ_rows = occ[occ["occurrenceID"] == occurrence_id]
    if occ_rows.empty:
        raise HTTPException(status_code=404, detail=f"Occurrence '{occurrence_id}' not found")

    o = occ_rows.iloc[0].to_dict()
    event_id = o.get("eventID", "")

    ev_rows = event[event["eventID"] == event_id] if not event.empty and event_id else pd.DataFrame()
    ev = ev_rows.iloc[0].to_dict() if not ev_rows.empty else {}

    def locality_of(r):
        for col in ("waterBody", "locality", "locationID"):
            v = r.get(col)
            if v and str(v) not in ("nan", ""):
                return str(v)
        return r.get("eventID", "Unknown")
    locality = locality_of(ev) if ev else ""

    # ── Taxon header ─────────────────────────────────────────────────────── #
    sci  = _val(o.get("scientificName"))
    vern = _val(o.get("vernacularName"))
    gbif_id = o.get("scientificNameID", "")
    gbif_link = ""
    if gbif_id and str(gbif_id) not in ("nan", ""):
        gbif_link = f'<a href="{gbif_id}" target="_blank">GBIF taxon ↗</a>'

    tax_keys = ["kingdom", "phylum", "class", "order", "family", "genus", "specificEpithet", "taxonRank"]
    tax_items = ""
    for k in tax_keys:
        v = _val(o.get(k))
        tax_items += f'<div class="meta-item"><div class="label">{k}</div><div class="value">{v}</div></div>\n'

    # ── Occurrence fields ─────────────────────────────────────────────────── #
    occ_meta_keys = [
        "individualCount", "organismQuantity", "organismQuantityType",
        "occurrenceStatus", "basisOfRecord", "recordedBy",
        "identifiedBy", "dateIdentified",
    ]
    occ_meta = ""
    for k in occ_meta_keys:
        v = _val(o.get(k))
        occ_meta += f'<div class="meta-item"><div class="label">{k}</div><div class="value">{v}</div></div>\n'

    remarks_section = ""
    for k in ("occurrenceRemarks", "identificationRemarks"):
        v = o.get(k)
        if v and str(v) not in ("nan", ""):
            remarks_section += f'<p style="margin:8px 0"><strong>{k}:</strong> {v}</p>'

    # ── Event context ─────────────────────────────────────────────────────── #
    ev_context = ""
    if ev:
        ev_keys = ["eventDate", "waterBody", "decimalLatitude", "decimalLongitude",
                   "samplingProtocol", "samplingEffort", "habitat", "stateProvince"]
        ev_items = ""
        for k in ev_keys:
            v = _val(ev.get(k))
            ev_items += f'<div class="meta-item"><div class="label">{k}</div><div class="value">{v}</div></div>\n'
        ev_context = f"""
        <h2>Event context &nbsp;
          <small><a href="/event/{_enc(event_id)}">{event_id} ↗</a></small>
        </h2>
        <div class="meta-grid">{ev_items}</div>"""

    # ── All raw fields ────────────────────────────────────────────────────── #
    all_fields = _field_rows(o)

    log_text = _latest_log()
    log_section = f"""
    <details>
      <summary>Pipeline log (latest run)</summary>
      <pre>{log_text or "No log found."}</pre>
    </details>"""

    body = f"""
    <h1><em>{sci}</em> &nbsp;<span style="font-weight:400;color:#6b7280">{vern}</span></h1>
    <p class="subtitle">{gbif_link}</p>

    <h2>Taxonomy</h2>
    <div class="meta-grid">{tax_items}</div>

    <h2>Record</h2>
    <div class="meta-grid">{occ_meta}</div>
    {remarks_section}

    {ev_context}

    <h2>All occurrence fields</h2>
    <div class="card">
      <table class="field-table"><tbody>
        {all_fields}
      </tbody></table>
    </div>

    {log_section}
    """
    crumbs = [
        ("🏠 Home", "/"),
        (locality, f"/locality/{_enc(locality)}"),
        (event_id, f"/event/{_enc(event_id)}"),
        (occurrence_id, ""),
    ]
    return _shell(occurrence_id, crumbs, body)


@app.get("/log", response_class=HTMLResponse)
def log_page():
    log_text = _latest_log()
    if not log_text:
        log_text = "No log files found."

    logs = sorted(LOGS_DIR.glob("run_*.log"), reverse=True) if LOGS_DIR.exists() else []
    log_list = "".join(
        f"<li><a href='/log/{_enc(p.name)}'>{p.name}</a></li>" for p in logs
    )

    body = f"""
    <h1>Pipeline logs</h1>
    <p class="subtitle">Dataset: <code>{DATASET_PATH}</code></p>
    {"<ul style='margin:8px 0 16px'>" + log_list + "</ul>" if log_list else ""}
    <h2>Latest run</h2>
    <pre>{log_text}</pre>
    """
    crumbs = [("🏠 Home", "/"), ("Log", "")]
    return _shell("Log", crumbs, body)


@app.get("/log/{filename}", response_class=HTMLResponse)
def log_file_page(filename: str):
    filename = urllib.parse.unquote(filename)
    p = LOGS_DIR / filename
    if not p.exists() or not p.name.startswith("run_"):
        raise HTTPException(status_code=404, detail="Log not found")
    text = p.read_text(encoding="utf-8")
    body = f"""
    <h1>Log: {filename}</h1>
    <pre>{text}</pre>
    """
    crumbs = [("🏠 Home", "/"), ("Log", "/log"), (filename, "")]
    return _shell(filename, crumbs, body)
