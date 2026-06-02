#!/usr/bin/env python3
"""
FMSF (Freshwater fish survey, Sogn og Fjordane) → DwC-A processed CSVs.

Reads the three raw FMSF Excel files (1994-1997, 2001-2004, 2006-2009) and
produces four DwC-A component CSVs in datasets/fmsf/processed/:
  event.csv, occurrence.csv, humboldt.csv, emof.csv

GBIF taxonomy results are cached in datasets/fmsf/gbif_taxonomy_cache.json.

Usage:
    python datasets/fmsf/fmsf_to_dwca.py
"""

from __future__ import annotations

import json
import logging
import sys
import time
import uuid as _uuid
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
DATASET_DIR = Path(__file__).parent
RAW_DIR = DATASET_DIR / "raw"
PROCESSED_DIR = DATASET_DIR / "processed"
LOGS_DIR = DATASET_DIR / "logs"
TAXONOMY_CACHE_PATH = DATASET_DIR / "gbif_taxonomy_cache.json"
UUID_MAP_PATH = DATASET_DIR / "uuid_map.json"
PIPELINE_DIR = DATASET_DIR.parents[1] / "pipeline"

sys.path.insert(0, str(PIPELINE_DIR))
from nve_lake_lookup import get_lake_coordinates  # noqa: E402

RAW_FILES = [
    RAW_DIR / "FMSF_Aggregerte_garnfangster_1994-1997.xlsx",
    RAW_DIR / "FMSF_Aggregerte_garnfangster_2001-2004.xlsx",
    RAW_DIR / "FMSF_Aggregerte_garnfangster_2006-2009.xlsx",
]

# --------------------------------------------------------------------------- #
# Lookup tables
# --------------------------------------------------------------------------- #
FYLKE_MAP = {
    "S-F": "Sogn og Fjordane",
    "SF":  "Sogn og Fjordane",
    "Ho":  "Hordaland",
    "HO":  "Hordaland",
    "Ro":  "Rogaland",
    "RO":  "Rogaland",
    "MR":  "Møre og Romsdal",
    "NT":  "Nord-Trøndelag",
    "ST":  "Sør-Trøndelag",
    "He":  "Hedmark",
    "Op":  "Oppland",
    "Bu":  "Buskerud",
    "Te":  "Telemark",
    "AA":  "Aust-Agder",
    "VA":  "Vest-Agder",
    "Vf":  "Vestfold",
    "Ak":  "Akershus",
    "Os":  "Oslo",
    "Øf":  "Østfold",
    "Tr":     "Troms",
    "Fi":     "Finnmark",
    "No":     "Nordland",
    # Border-county combinations recorded in source data
    "S-F/Opp": "Sogn og Fjordane / Oppland",
    "S-F/M-R": "Sogn og Fjordane / Møre og Romsdal",
    "S-F/Ho":  "Sogn og Fjordane / Hordaland",
}

VERNACULAR_TO_SCIENTIFIC = {
    "Aure":                  "Salmo trutta",
    "Røye":                  "Salvelinus alpinus",
    "Sjøaure":               "Salmo trutta",
    "Sjørøye":               "Salvelinus alpinus",
    "Laks":                  "Salmo salar",
    "Regnbueaure":           "Oncorhynchus mykiss",
    "Bekkerøye":             "Salvelinus fontinalis",
    "Kanadarøye":            "Salvelinus namaycush",
    "Skrubbe":               "Platichthys flesus",
    "Ørekyte":               "Phoxinus phoxinus",
    "Abbor":                 "Perca fluviatilis",
    "Gjedde":                "Esox lucius",
    "Lake":                  "Lota lota",
    "Harr":                  "Thymallus thymallus",
    "Sik":                   "Coregonus lavaretus",
    "Krøkle":                "Osmerus eperlanus",
    "Trepigget stingsild":   "Gasterosteus aculeatus",
    "Nipigget stingsild":    "Pungitius pungitius",
    "Ål":                    "Anguilla anguilla",
    "Mort":                  "Rutilus rutilus",
    "Brasme":                "Abramis brama",
    "Flire":                 "Blicca bjoerkna",
    "Karuss":                "Carassius carassius",
}

# Gear type descriptions from the Koder sheet (keyed by Type_ser integer)
GEAR_NAME = {
    1:  "Nordic multimesh bottom gillnet",
    2:  "SNSF bottom gillnet series",
    3:  "Jensen bottom gillnet series",
    4:  "Single bottom gillnet",
    5:  "Extended Jensen gillnet series",
    9:  "SNSF pelagic multimesh gillnet",
    10: "Ugedal bottom gillnet (individual)",
    11: "Ugedal bottom gillnet (chain)",
}

GEAR_PROTOCOL_DESC = {
    1:  "Nordic multimesh gillnet; mesh sizes 6.25–55 mm; net size 30×1.5 m; net area 45 m²",
    2:  "SNSF single-mesh gillnet series; mesh sizes 10–45 mm; net size 27×1.5 m",
    3:  "Jensen single-mesh gillnet series; mesh sizes 21–52 mm",
    4:  "Single-mesh bottom gillnet; mesh size in remarks",
    5:  "Extended Jensen series with 16 mm net; series area 337.5 m²",
    9:  "SNSF pelagic multimesh gillnet; mesh sizes 10–45 mm; net size 54×6 m",
    10: "Ugedal bottom gillnet, individual nets; mesh sizes 12.5–35 mm; net size 25×1.5 m; series area 225 m²",
    11: "Ugedal bottom gillnet, chain; mesh sizes 12.5–35 mm; net size 25×1.5 m; series area 225 m²",
}

PROTOCOL_REFERENCE = (
    "Appelberg M. et al. (1995) Standardised sampling of freshwater fish: "
    "a national programme in Sweden. Bull. Fr. Pêche Piscic. 337/338/339: 281-298"
)


# --------------------------------------------------------------------------- #
# Quality reporter
# --------------------------------------------------------------------------- #
class QualityReporter:
    """Collects data quality events during a pipeline run for markdown reporting."""

    def __init__(self, run_ts: str) -> None:
        self.run_ts = run_ts
        self.n_raw_inn: int = 0
        self.n_raw_fang: int = 0
        self.deletions: list[dict] = []
        self.interpretations: list[dict] = []
        self.flags: list[dict] = []

    def deletion(self, row_id: str, original_value: str, reason: str) -> None:
        self.deletions.append(
            {"row_id": row_id, "original_value": original_value, "reason": reason}
        )

    def interpretation(
        self, row_id: str, field: str, original_value: str,
        interpreted_as: str, reason: str,
    ) -> None:
        self.interpretations.append({
            "row_id": row_id, "field": field,
            "original_value": original_value,
            "interpreted_as": interpreted_as,
            "reason": reason,
        })

    def flag(self, row_id: str, issue: str, suggested_action: str) -> None:
        self.flags.append(
            {"row_id": row_id, "issue": issue, "suggested_action": suggested_action}
        )


# --------------------------------------------------------------------------- #
# Logging
# --------------------------------------------------------------------------- #
def setup_logging(run_ts: str | None = None) -> logging.Logger:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if run_ts is None:
        run_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOGS_DIR / f"run_{run_ts}.log"
    log = logging.getLogger("fmsf")
    log.setLevel(logging.DEBUG)
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)-7s %(message)s", datefmt="%H:%M:%S")
    fh.setFormatter(fmt)
    ch.setFormatter(fmt)
    log.addHandler(fh)
    log.addHandler(ch)
    log.info(f"Log: {log_file}")
    return log


# --------------------------------------------------------------------------- #
# Raw data loading
# --------------------------------------------------------------------------- #
def _rename_col_after(df: pd.DataFrame, after: str, new_name: str) -> pd.DataFrame:
    """Rename the Unnamed column immediately following `after` to `new_name`."""
    cols = list(df.columns)
    if after in cols:
        idx = cols.index(after)
        if idx + 1 < len(cols) and str(cols[idx + 1]).startswith("Unnamed"):
            df = df.rename(columns={cols[idx + 1]: new_name})
    return df


def load_all_raw(
    log: logging.Logger,
    qr: QualityReporter | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load and concatenate Innsjøen + Fangsten from all three raw files."""
    inn_parts, fang_parts = [], []

    for path in RAW_FILES:
        log.info(f"Reading {path.name}")
        inn = pd.read_excel(path, sheet_name="Innsjøen")
        fang = pd.read_excel(path, sheet_name="Fangsten")

        # Standardise column names
        inn = inn.rename(columns={"Aar": "year_inn", "Md": "month_inn"})
        fang_year = "År" if "År" in fang.columns else "Aar"
        fang = fang.rename(columns={fang_year: "year", "Md": "month"})
        fang = _rename_col_after(fang, "Redsk",    "gear_pos_label")
        fang = _rename_col_after(fang, "Type_ser", "protocol_label")

        # Force numeric
        for col in ["Vatn_lnr", "year_inn", "month_inn"]:
            if col in inn.columns:
                inn[col] = pd.to_numeric(inn[col], errors="coerce")
        for col in ["year", "month", "Redsk", "Type_ser",
                    "G_antser", "G_garnperser", "G_arealpergarn", "G_totareal",
                    "Fangst_n", "Fangst_w", "W_snitt"]:
            if col in fang.columns:
                fang[col] = pd.to_numeric(fang[col], errors="coerce")

        inn_parts.append(inn)
        fang_parts.append(fang)

    inn_all = pd.concat(inn_parts, ignore_index=True)
    fang_all = pd.concat(fang_parts, ignore_index=True)

    if qr:
        qr.n_raw_inn = len(inn_all)
        qr.n_raw_fang = len(fang_all)

    # Drop rows with no Ugedalnr
    n_inn_before = len(inn_all)
    inn_all = inn_all.dropna(subset=["Ugedalnr"])
    n_dropped = n_inn_before - len(inn_all)
    if n_dropped > 0 and qr:
        qr.deletion(
            row_id="Innsjøen: rows with missing Ugedalnr",
            original_value=f"{n_dropped} rows",
            reason="Ugedalnr (survey-unit identifier) missing — rows unidentifiable",
        )

    n_fang_before = len(fang_all)
    fang_all = fang_all.dropna(subset=["Ugedalnr"])
    n_dropped = n_fang_before - len(fang_all)
    if n_dropped > 0 and qr:
        qr.deletion(
            row_id="Fangsten: rows with missing Ugedalnr",
            original_value=f"{n_dropped} rows",
            reason="Ugedalnr missing — cannot link to any survey unit",
        )

    # Drop garbage rows: Innsjø = "0"
    fang_all["Innsjø"] = fang_all["Innsjø"].astype(str).str.strip()
    zero_mask = fang_all["Innsjø"] == "0"
    if qr:
        for _, row in fang_all[zero_mask].iterrows():
            qr.deletion(
                row_id=(
                    f"Ugedalnr={row.get('Ugedalnr','?')}; "
                    f"Referanse={row.get('Referanse','?')}"
                ),
                original_value=f"Innsjø=0; Redsk={row.get('Redsk','?')}",
                reason="Innsjø='0' is a placeholder row with no valid survey data",
            )
    fang_all = fang_all[~zero_mask]

    # Drop rows with neither species name nor catch count
    no_data_mask = fang_all["Art_form"].isna() & fang_all["Fangst_n"].isna()
    if qr:
        for _, row in fang_all[no_data_mask].iterrows():
            qr.deletion(
                row_id=(
                    f"Ugedalnr={row.get('Ugedalnr','?')}; "
                    f"Redsk={row.get('Redsk','?')}"
                ),
                original_value="Art_form=blank; Fangst_n=blank",
                reason="No species name and no catch count — row has no data content",
            )
    fang_all = fang_all[fang_all["Art_form"].notna() | fang_all["Fangst_n"].notna()]

    log.info(f"Combined: {inn_all.shape[0]} lake records, {fang_all.shape[0]} catch records")
    return inn_all, fang_all


# --------------------------------------------------------------------------- #
# NVE coordinate lookup
# --------------------------------------------------------------------------- #
def _name_lookup(lake_name: str, log: logging.Logger) -> int | None:
    """Try to match a lake name against the NVE Parquet to get vatn_lnr."""
    parquet = PIPELINE_DIR / "reference_data" / "NVE_innsjo" / "nve_lake_centroids.parquet"
    if not parquet.exists():
        return None
    df = pd.read_parquet(parquet)
    norm = lake_name.strip().lower()
    hits = df[df["lake_name"].str.lower().str.strip() == norm]
    if len(hits) == 1:
        vid = int(hits.iloc[0]["vatn_lnr"])
        log.info(f"  Name lookup success: '{lake_name}' → vatn_lnr={vid}")
        return vid
    if len(hits) > 1:
        log.warning(f"  Ambiguous name match for '{lake_name}': {hits['vatn_lnr'].tolist()}")
    else:
        log.warning(f"  No NVE name match for '{lake_name}'")
    return None


def resolve_coordinates(
    inn: pd.DataFrame,
    log: logging.Logger,
    qr: QualityReporter | None = None,
) -> pd.DataFrame:
    """Add coordinate columns to Innsjøen DataFrame via NVE lookup."""
    inn = inn.copy()
    inn["decimalLatitude"]               = np.nan
    inn["decimalLongitude"]              = np.nan
    inn["geodeticDatum"]                 = ""
    inn["coordinateUncertaintyInMeters"] = ""

    unresolved = []
    for idx, row in inn.iterrows():
        vatn_lnr  = row["Vatn_lnr"]
        lake_name = str(row.get("Innsjø", ""))
        ug        = row.get("Ugedalnr", "?")
        result    = None

        if pd.notna(vatn_lnr):
            result = get_lake_coordinates(int(vatn_lnr))

        if result is None and pd.isna(vatn_lnr):
            resolved_id = _name_lookup(lake_name, log)
            if resolved_id is not None:
                result = get_lake_coordinates(resolved_id)
                if result is not None and qr:
                    qr.interpretation(
                        row_id=f"Ugedalnr={ug}",
                        field="decimalLatitude / decimalLongitude",
                        original_value=f"vatn_lnr=missing; lake_name='{lake_name}'",
                        interpreted_as=f"vatn_lnr={resolved_id} via NVE name match",
                        reason=(
                            "vatn_lnr not recorded in source; coordinates resolved "
                            "by exact lake-name match against NVE Innsjødatabase"
                        ),
                    )

        if result is not None:
            inn.at[idx, "decimalLatitude"]                = result["decimalLatitude"]
            inn.at[idx, "decimalLongitude"]               = result["decimalLongitude"]
            inn.at[idx, "geodeticDatum"]                  = result["geodeticDatum"]
            inn.at[idx, "coordinateUncertaintyInMeters"]  = result["coordinateUncertaintyInMeters"]
        else:
            unresolved.append(f"  vatn_lnr={vatn_lnr!r}  name='{lake_name}'")
            if qr:
                if pd.notna(vatn_lnr):
                    qr.flag(
                        row_id=f"Ugedalnr={ug}; lake='{lake_name}'",
                        issue=(
                            f"vatn_lnr={int(vatn_lnr)} not found in NVE Innsjødatabase "
                            "(stale ID, deregistered lake, or watercourse)"
                        ),
                        suggested_action=(
                            "Verify lake identity; update vatn_lnr or enter "
                            "coordinates manually"
                        ),
                    )
                else:
                    qr.flag(
                        row_id=f"Ugedalnr={ug}; lake='{lake_name}'",
                        issue=(
                            f"No vatn_lnr recorded and NVE name match failed "
                            f"for '{lake_name}'"
                        ),
                        suggested_action=(
                            "Locate lake manually and add vatn_lnr or coordinates "
                            "to source data"
                        ),
                    )

    resolved = inn["decimalLatitude"].notna().sum()
    log.info(f"Coordinates resolved: {resolved} / {len(inn)}")
    for u in unresolved:
        log.warning(u)
    return inn


# --------------------------------------------------------------------------- #
# Merge raw tables
# --------------------------------------------------------------------------- #
def build_merged(
    inn: pd.DataFrame,
    fang: pd.DataFrame,
    log: logging.Logger,
    qr: QualityReporter | None = None,
) -> pd.DataFrame:
    """
    Join Fangsten to Innsjøen on Ugedalnr. Fangsten drives the row count
    (one row per gear-deployment × species).
    """
    inn_resolved = resolve_coordinates(inn, log, qr)

    INN_COLS = [
        "Ugedalnr", "Vatn_lnr", "Innsjø", "Kommune_fr", "Fylke_fr",
        "Referanse", "HOH (HRV-Nat)", "Pavirk_reg", "Utsett_typ",
        "decimalLatitude", "decimalLongitude", "geodeticDatum",
        "coordinateUncertaintyInMeters",
    ]
    inn_cols_present = [c for c in INN_COLS if c in inn_resolved.columns]
    inn_sub = (
        inn_resolved[inn_cols_present]
        .drop_duplicates("Ugedalnr")
        .rename(columns={"Innsjø": "lake_name_inn"})  # avoid collision with fang's Innsjø
    )

    merged = fang.drop(columns=["Innsjø"], errors="ignore").merge(
        inn_sub, on="Ugedalnr", how="left"
    )

    merged["stateProvince"] = (
        merged["Fylke_fr"].map(FYLKE_MAP).fillna(merged["Fylke_fr"].fillna(""))
    )

    if qr:
        seen_codes: set[str] = set()
        for _, mrow in merged.drop_duplicates("Ugedalnr").iterrows():
            code = mrow.get("Fylke_fr")
            if pd.isna(code):
                continue
            code_str = str(code)
            if code_str in seen_codes:
                continue
            seen_codes.add(code_str)
            expanded = mrow.get("stateProvince", "")
            if expanded and expanded != code_str:
                qr.interpretation(
                    row_id=f"Fylke_fr='{code_str}'",
                    field="stateProvince",
                    original_value=code_str,
                    interpreted_as=expanded,
                    reason=(
                        "Abbreviated county code expanded to full historical "
                        "Norwegian county name"
                    ),
                )

    def habitat_label(v):
        try:
            v = int(float(v))
        except (TypeError, ValueError):
            return "lake"
        return "regulated lake" if v > 0 else "lake"

    merged["habitat"] = merged["Pavirk_reg"].apply(habitat_label)

    log.info(f"Merged: {merged.shape[0]} rows")
    return merged


# --------------------------------------------------------------------------- #
# Event ID assignment
# --------------------------------------------------------------------------- #
def assign_event_ids(merged: pd.DataFrame) -> pd.DataFrame:
    """
    Assign a unique eventID per gear deployment.

    Base ID = {Ugedalnr}-{Redsk}.  If the same (Ugedalnr, Redsk) has duplicate
    Art_form values they represent distinct spatial sections (N/S); those rows
    get a letter suffix: {Ugedalnr}-{Redsk}a, {Ugedalnr}-{Redsk}b, …
    """
    merged = merged.copy()
    merged["eventID"] = ""

    redsk_str = merged["Redsk"].apply(
        lambda v: str(int(v)) if pd.notna(v) else "X"
    )
    base_ids = merged["Ugedalnr"].astype(str) + "-" + redsk_str

    # Find (Ugedalnr, Redsk) pairs that have duplicate Art_form → spatial sections
    dup_mask = merged.duplicated(subset=["Ugedalnr", "Redsk", "Art_form"], keep=False)
    needs_suffix = set(
        zip(merged.loc[dup_mask, "Ugedalnr"], merged.loc[dup_mask, "Redsk"])
    )

    if not needs_suffix:
        merged["eventID"] = base_ids
        return merged

    # For groups needing suffixes, assign letters in row order
    merged["eventID"] = base_ids  # default; overwrite below
    for ug, redsk in needs_suffix:
        mask = (merged["Ugedalnr"] == ug) & (
            merged["Redsk"].eq(redsk) if pd.notna(redsk)
            else merged["Redsk"].isna()
        )
        indices = merged.index[mask].tolist()
        seen: dict[str, int] = {}
        for idx in indices:
            art = str(merged.at[idx, "Art_form"])
            cnt = seen.get(art, 0)
            seen[art] = cnt + 1
            suffix = chr(ord("a") + cnt)
            base = merged.at[idx, "eventID"]
            merged.at[idx, "eventID"] = f"{base}{suffix}"

    return merged


# --------------------------------------------------------------------------- #
# GBIF taxonomy
# --------------------------------------------------------------------------- #
def load_taxonomy_cache() -> dict:
    if TAXONOMY_CACHE_PATH.exists():
        with open(TAXONOMY_CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


# --------------------------------------------------------------------------- #
# UUID mapping  (stable across re-runs)
# --------------------------------------------------------------------------- #
def load_uuid_map() -> dict:
    """
    Load the persistent UUID mapping from uuid_map.json.

    Structure:
        {
          "event":      { "<original_event_id>": "<uuid4>" },
          "occurrence": { "<original_occurrence_id>": "<uuid4>" }
        }

    UUIDs are generated once on first run and reused on every subsequent run.
    The file is committed to git so the mapping is fully traceable.
    """
    if UUID_MAP_PATH.exists():
        with open(UUID_MAP_PATH, encoding="utf-8") as f:
            data = json.load(f)
        # Back-compat: ensure both namespaces exist
        data.setdefault("event", {})
        data.setdefault("occurrence", {})
        return data
    return {"event": {}, "occurrence": {}}


def save_uuid_map(uuid_map: dict) -> None:
    with open(UUID_MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(uuid_map, f, indent=2, ensure_ascii=False, sort_keys=True)


def _get_or_create_uuid(namespace: dict, original_id: str) -> str:
    """Return existing UUID for *original_id*, or mint a new UUID4 and store it."""
    key = str(original_id)
    if key not in namespace:
        namespace[key] = "urn:uuid:" + str(_uuid.uuid4())
    return namespace[key]


def apply_uuid_mapping(
    merged: pd.DataFrame,
    all_referanse: list[str],
    uuid_map: dict,
    log: logging.Logger,
) -> pd.DataFrame:
    """
    Replace the computed string eventIDs with stable UUID URNs.

    - merged["eventID"]       → UUID (in-place replacement)
    - merged["_orig_event_id"]→ original string ID (for fieldNumber)
    - All Referanse (L0) IDs are also registered in uuid_map["event"].

    Returns the modified DataFrame.
    Logs how many UUIDs were newly minted vs reused.
    """
    ev_ns = uuid_map["event"]
    before = len(ev_ns)

    # Register L0 (report-level) IDs from Referanse column
    for ref in all_referanse:
        _get_or_create_uuid(ev_ns, str(ref))

    # Register and replace L1 (gear-level) IDs
    merged = merged.copy()
    merged["_orig_event_id"] = merged["eventID"]
    merged["eventID"] = merged["_orig_event_id"].apply(
        lambda oid: _get_or_create_uuid(ev_ns, str(oid))
    )

    new_count = len(ev_ns) - before
    log.info(
        f"UUID mapping (events): {new_count} new, "
        f"{len(ev_ns) - new_count} reused  →  {len(ev_ns)} total in map"
    )
    return merged


def save_taxonomy_cache(cache: dict) -> None:
    with open(TAXONOMY_CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def _gbif_match(scientific_name: str, log: logging.Logger) -> dict:
    url = "https://api.gbif.org/v1/species/match"
    try:
        r = requests.get(url, params={"name": scientific_name, "kingdom": "Animalia"}, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as exc:
        log.warning(f"  GBIF API error for '{scientific_name}': {exc}")
        return {}


def build_taxonomy(merged: pd.DataFrame, log: logging.Logger) -> dict[str, dict]:
    """
    Returns a dict keyed by vernacular name, values are GBIF match results.
    Calls API only for names not already in the JSON cache.
    """
    cache = load_taxonomy_cache()
    unique_vernaculars = sorted(merged["Art_form"].dropna().unique())
    log.info(f"Unique species ({len(unique_vernaculars)}): {unique_vernaculars}")

    taxonomy: dict[str, dict] = {}
    api_calls = 0

    for vname in unique_vernaculars:
        sci_name = VERNACULAR_TO_SCIENTIFIC.get(vname, vname)
        if sci_name not in cache:
            log.info(f"  GBIF lookup: '{sci_name}' (vernacular: '{vname}')")
            cache[sci_name] = _gbif_match(sci_name, log)
            api_calls += 1
            time.sleep(0.3)
        taxonomy[vname] = cache[sci_name]

    if api_calls > 0:
        save_taxonomy_cache(cache)
        log.info(f"  Taxonomy cache updated ({api_calls} new API calls): {TAXONOMY_CACHE_PATH}")
    else:
        log.info("  All species served from cache — no API calls made")

    return taxonomy


def _taxon_fields(result: dict) -> dict:
    """Extract DwC taxon fields from a GBIF species/match result dict."""
    if not result or result.get("matchType") == "NONE":
        return {}
    usage_key = result.get("usageKey") or result.get("speciesKey")
    species = result.get("species", "")
    epithet = species.split()[-1] if species and len(species.split()) >= 2 else ""
    return {
        "scientificName":   species or result.get("scientificName", ""),
        "scientificNameID": f"https://www.gbif.org/species/{usage_key}" if usage_key else "",
        "kingdom":          result.get("kingdom", ""),
        "phylum":           result.get("phylum", ""),
        "class":            result.get("class", ""),
        "order":            result.get("order", ""),
        "family":           result.get("family", ""),
        "genus":            result.get("genus", ""),
        "specificEpithet":  epithet,
        "taxonRank":        result.get("rank", "SPECIES").capitalize(),
        "_confidence":      result.get("confidence", ""),
        "_matchType":       result.get("matchType", ""),
    }


# --------------------------------------------------------------------------- #
# Build event.csv
# --------------------------------------------------------------------------- #
def build_events(merged: pd.DataFrame, uuid_map: dict, log: logging.Logger) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build two-level event CSV.
    Returns (events_df, l1_df) where l1_df is the deduplicated Level-1 table.
    """
    def first_valid(s):
        s = s.dropna()
        return s.iloc[0] if len(s) > 0 else np.nan

    # ── Level 1: one row per eventID (gear deployment) ───────────────────── #
    l1 = (
        merged.groupby("eventID", sort=False)
        .agg(
            Ugedalnr         = ("Ugedalnr",          first_valid),
            Referanse        = ("Referanse",          first_valid),
            year             = ("year",               first_valid),
            month            = ("month",              first_valid),
            Redsk            = ("Redsk",              first_valid),
            Type_ser         = ("Type_ser",           first_valid),
            G_antser         = ("G_antser",           first_valid),
            G_totareal       = ("G_totareal",         first_valid),
            lake_name        = ("lake_name_inn",      first_valid),
            Vatn_lnr         = ("Vatn_lnr",           first_valid),
            Kommune_fr       = ("Kommune_fr",         first_valid),
            Fylke_fr         = ("Fylke_fr",           first_valid),
            stateProvince    = ("stateProvince",      first_valid),
            habitat          = ("habitat",            first_valid),
            decimalLatitude  = ("decimalLatitude",    first_valid),
            decimalLongitude = ("decimalLongitude",   first_valid),
            geodeticDatum    = ("geodeticDatum",      first_valid),
            coordUncert      = ("coordinateUncertaintyInMeters", first_valid),
            Pavirk_reg       = ("Pavirk_reg",         first_valid),
            HOH              = ("HOH (HRV-Nat)",      first_valid),
            Merknader        = ("Merknader",          first_valid),
            _orig_event_id   = ("_orig_event_id",     first_valid),
        )
        .reset_index()
    )

    def event_date(row):
        yr = row["year"]
        mo = row["month"]
        if pd.isna(yr):
            return ""
        yr = int(yr)
        if pd.notna(mo) and mo > 0:
            return f"{yr}-{int(mo):02d}"
        return str(yr)

    def protocol_name(row):
        try:
            ts = int(float(row["Type_ser"])) if pd.notna(row["Type_ser"]) else 1
        except (ValueError, TypeError):
            ts = 1
        name = GEAR_NAME.get(ts, f"Gillnet series type {ts}")
        pos = "bottom" if row.get("Redsk") == 1 else "pelagic"
        return f"{name} ({pos})"

    def protocol_desc(row):
        try:
            ts = int(float(row["Type_ser"])) if pd.notna(row["Type_ser"]) else 1
        except (ValueError, TypeError):
            ts = 1
        return GEAR_PROTOCOL_DESC.get(ts, "")

    def event_remarks(row):
        parts = []
        if pd.isna(row["decimalLatitude"]):
            if pd.isna(row["Vatn_lnr"]):
                parts.append("vatn_lnr not recorded; coordinates could not be resolved")
            else:
                parts.append(f"vatn_lnr={int(row['Vatn_lnr'])} present but coordinate lookup failed")
        try:
            reg = int(float(row["Pavirk_reg"])) if pd.notna(row["Pavirk_reg"]) else 0
            if reg > 0:
                parts.append(f"Hydropower regulation code: {reg}")
        except (TypeError, ValueError):
            pass
        if pd.notna(row.get("Merknader")):
            parts.append(str(row["Merknader"]))
        return "; ".join(parts)

    l1["_event_date"]     = l1.apply(event_date,    axis=1)
    l1["_protocol_name"]  = l1.apply(protocol_name, axis=1)
    l1["_protocol_desc"]  = l1.apply(protocol_desc, axis=1)
    l1["_event_remarks"]  = l1.apply(event_remarks, axis=1)

    ev_ns = uuid_map["event"]
    l1_out = pd.DataFrame({
        "eventID":                        l1["eventID"],
        "parentEventID":                  l1["Referanse"].apply(
            lambda r: ev_ns.get(str(r), "") if pd.notna(r) else ""
        ),
        "eventDate":                      l1["_event_date"],
        "eventTime":                      "",
        "habitat":                        l1["habitat"].fillna("lake"),
        "samplingProtocol":               l1["_protocol_name"],
        "samplingProtocolDescription":    l1["_protocol_desc"],
        "samplingEffort":                 l1["G_antser"].apply(
            lambda v: f"{int(v)} net-nights" if pd.notna(v) else ""
        ),
        "sampleSizeValue":                l1["G_totareal"].apply(
            lambda v: round(float(v), 1) if pd.notna(v) else ""
        ),
        "sampleSizeUnit":                 l1["G_totareal"].apply(
            lambda v: "square metres" if pd.notna(v) else ""
        ),
        "locationID":                     l1["Vatn_lnr"].apply(
            lambda v: str(int(v)) if pd.notna(v) else ""
        ),
        "waterBody":                      l1["lake_name"].fillna(""),
        "country":                        "Norway",
        "countryCode":                    "NO",
        "stateProvince":                  l1["stateProvince"].fillna(""),
        "municipality":                   l1["Kommune_fr"].fillna(""),
        "locality":                       l1["lake_name"].fillna(""),
        "verbatimLocality":               l1["Fylke_fr"].fillna(""),
        "decimalLatitude":                l1["decimalLatitude"],
        "decimalLongitude":               l1["decimalLongitude"],
        "geodeticDatum":                  l1["geodeticDatum"].fillna(""),
        "coordinateUncertaintyInMeters":  l1["coordUncert"].fillna(""),
        "verbatimCoordinates":            "",
        "verbatimCoordinateSystem":       "",
        "verbatimSRS":                    "",
        "minimumDepthInMeters":           "",
        "maximumDepthInMeters":           "",
        "footprintWKT":                   "",
        "eventRemarks":                   l1["_event_remarks"],
        "fieldNumber":                    l1["_orig_event_id"].fillna(""),
        "datasetName":                    "FMSF",
        "rightsHolder":                   "Fylkesmannen i Sogn og Fjordane",
        "recordedBy":                     "Fylkesmannen i Sogn og Fjordane",
    })

    # ── Level 0: one row per unique report (Referanse) ───────────────────── #
    ref_year = (
        merged.dropna(subset=["Referanse"])
        .groupby("Referanse")["year"]
        .first()
        .to_dict()
    )
    l0_refs = merged["Referanse"].dropna().unique()

    l0_out = pd.DataFrame({
        "eventID":       [ev_ns.get(str(r), str(r)) for r in l0_refs],
        "parentEventID": "",
        "eventDate":     [str(int(ref_year[r])) if pd.notna(ref_year.get(r)) else "" for r in l0_refs],
        "eventTime":     "", "habitat": "", "samplingProtocol": "",
        "samplingProtocolDescription": "", "samplingEffort": "",
        "sampleSizeValue": "", "sampleSizeUnit": "",
        "locationID": "", "waterBody": "", "country": "Norway", "countryCode": "NO",
        "stateProvince": "", "municipality": "", "locality": "",
        "verbatimLocality": "", "decimalLatitude": "", "decimalLongitude": "",
        "geodeticDatum": "", "coordinateUncertaintyInMeters": "",
        "verbatimCoordinates": "", "verbatimCoordinateSystem": "", "verbatimSRS": "",
        "minimumDepthInMeters": "", "maximumDepthInMeters": "", "footprintWKT": "",
        "eventRemarks": "", "fieldNumber": [str(r) for r in l0_refs],
        "datasetName": "FMSF",
        "rightsHolder": "Fylkesmannen i Sogn og Fjordane",
        "recordedBy": "Fylkesmannen i Sogn og Fjordane",
    })

    events = pd.concat([l0_out, l1_out], ignore_index=True)
    log.info(
        f"Events: {len(l0_out)} report-level + {len(l1_out)} gear-level "
        f"= {len(events)} total"
    )
    return events, l1


# --------------------------------------------------------------------------- #
# Build occurrence.csv
# --------------------------------------------------------------------------- #
def build_occurrences(
    merged: pd.DataFrame,
    taxonomy: dict[str, dict],
    uuid_map: dict,
    log: logging.Logger,
    qr: QualityReporter | None = None,
) -> pd.DataFrame:
    """One occurrence row per Fangsten row (one species per gear deployment)."""
    # Record species-name translations once per unique vernacular name
    if qr:
        for vname in sorted(merged["Art_form"].dropna().unique()):
            sci_name = VERNACULAR_TO_SCIENTIFIC.get(str(vname))
            if sci_name and sci_name != str(vname):
                n_rows = int((merged["Art_form"] == vname).sum())
                qr.interpretation(
                    row_id=f"species:'{vname}' ({n_rows} rows)",
                    field="scientificName",
                    original_value=str(vname),
                    interpreted_as=sci_name,
                    reason=(
                        "Norwegian vernacular name translated to scientific name "
                        "via VERNACULAR_TO_SCIENTIFIC lookup table"
                    ),
                )

    occ_ns = uuid_map["occurrence"]
    occ_before = len(occ_ns)

    rows = []
    occ_n = 0
    for _, row in merged.iterrows():
        vname  = str(row.get("Art_form", "")) if pd.notna(row.get("Art_form")) else ""
        fangst_n = row.get("Fangst_n")

        # Skip zero-catch rows with no species — valid events but not occurrences
        if not vname and (pd.isna(fangst_n) or float(fangst_n) == 0):
            if qr:
                qr.deletion(
                    row_id=f"eventID={row.get('eventID','?')}",
                    original_value=f"Art_form=blank; Fangst_n={fangst_n}",
                    reason=(
                        "Zero-catch row with no species — valid sampling event "
                        "but not recorded as an occurrence"
                    ),
                )
            continue

        occ_n += 1
        tax    = _taxon_fields(taxonomy.get(vname, {}))

        remarks = []
        utsett = row.get("Utsett_typ")
        try:
            utsett_int = int(float(utsett)) if pd.notna(utsett) else 0
        except (ValueError, TypeError):
            utsett_int = 0
        if utsett_int == 1:
            remarks.append("Stocking recorded for this lake (Utsett_typ=1)")
            if qr:
                qr.flag(
                    row_id=f"eventID={row.get('eventID','?')}; species='{vname}'",
                    issue=(
                        "Stocking recorded for this lake (Utsett_typ=1); "
                        "caught fish may include introduced individuals"
                    ),
                    suggested_action=(
                        "Consider adding establishmentMeans='introduced' if "
                        "stocked species cannot be distinguished from wild fish"
                    ),
                )
        if pd.notna(row.get("Merknader")):
            remarks.append(str(row["Merknader"]))
        if vname and not tax:
            remarks.append(f"GBIF backbone match failed for '{vname}'")
            if qr:
                sci_fb = VERNACULAR_TO_SCIENTIFIC.get(vname, vname)
                qr.flag(
                    row_id=f"FMSF-OCC-{occ_n:05d}; species='{vname}'",
                    issue=(
                        f"GBIF backbone match failed for '{vname}' "
                        f"(scientific: '{sci_fb}')"
                    ),
                    suggested_action=(
                        "Check species name spelling; manually verify correct "
                        "GBIF taxon key"
                    ),
                )
        if not vname and pd.notna(fangst_n) and float(fangst_n) > 0:
            if qr:
                qr.flag(
                    row_id=f"eventID={row.get('eventID','?')}",
                    issue=(
                        f"Unidentified catch: {int(float(fangst_n))} individuals "
                        "with no species name"
                    ),
                    suggested_action=(
                        "Review original field forms for species identification"
                    ),
                )

        sci_fallback = VERNACULAR_TO_SCIENTIFIC.get(vname, "")

        orig_occ_id = f"FMSF-OCC-{occ_n:05d}"
        rows.append({
            "occurrenceID":           _get_or_create_uuid(occ_ns, orig_occ_id),
            "recordNumber":           orig_occ_id,
            "eventID":                row.get("eventID", ""),
            "basisOfRecord":          "HumanObservation",
            "occurrenceStatus":       "present",
            "scientificName":         tax.get("scientificName", sci_fallback),
            "scientificNameID":       tax.get("scientificNameID", ""),
            "kingdom":                tax.get("kingdom", ""),
            "phylum":                 tax.get("phylum", ""),
            "class":                  tax.get("class", ""),
            "order":                  tax.get("order", ""),
            "family":                 tax.get("family", ""),
            "genus":                  tax.get("genus", ""),
            "specificEpithet":        tax.get("specificEpithet", ""),
            "taxonRank":              tax.get("taxonRank", ""),
            "vernacularName":         vname,
            "individualCount":        int(row["Fangst_n"]) if pd.notna(row.get("Fangst_n")) else "",
            "organismQuantity":       round(float(row["Fangst_w"]), 1) if pd.notna(row.get("Fangst_w")) else "",
            "organismQuantityType":   "grams (total wet mass)" if pd.notna(row.get("Fangst_w")) else "",
            "identifiedBy":           "Fylkesmannen i Sogn og Fjordane",
            "dateIdentified":         "",
            "identificationRemarks":  (
                f"GBIF matchType={tax.get('_matchType', '')}; "
                f"confidence={tax.get('_confidence', '')}"
            ) if tax else "",
            "occurrenceRemarks":      "; ".join(remarks),
            "recordedBy":             "Fylkesmannen i Sogn og Fjordane",
            # kept for emof construction, stripped before writing
            "_fangst_w":              row.get("Fangst_w"),
            "_w_snitt":               row.get("W_snitt"),
        })

    occ_df = pd.DataFrame(rows)
    occ_new = len(occ_ns) - occ_before
    log.info(
        f"Occurrences: {len(occ_df)}  |  UUID mapping: "
        f"{occ_new} new, {len(occ_ns) - occ_new} reused"
    )
    return occ_df


# --------------------------------------------------------------------------- #
# Build humboldt.csv
# --------------------------------------------------------------------------- #
def build_humboldt(l1: pd.DataFrame, log: logging.Logger) -> pd.DataFrame:
    """One Humboldt Core row per Level-1 event."""
    rows = []
    for _, row in l1.iterrows():
        effort = row.get("G_antser")
        try:
            ts = int(float(row["Type_ser"])) if pd.notna(row["Type_ser"]) else 1
        except (ValueError, TypeError):
            ts = 1
        pos  = "bottom" if row.get("Redsk") == 1 else "pelagic"
        name = GEAR_NAME.get(ts, f"Gillnet series type {ts}") + f" ({pos})"
        desc = GEAR_PROTOCOL_DESC.get(ts, "")

        try:
            reg = int(float(row["Pavirk_reg"])) if pd.notna(row.get("Pavirk_reg")) else 0
        except (TypeError, ValueError):
            reg = 0
        site_desc = "Hydropower-regulated mountain lake" if reg > 0 else "Mountain lake"

        rows.append({
            "eventID":                                     row["eventID"],
            "verbatimSiteDescriptions":                    site_desc,
            "verbatimSiteNames":                           str(row.get("lake_name", "")),
            "siteCount":                                   1,
            "siteNestingDescription":                      "Single lake",
            "isSamplingEffortReported":                    "true" if pd.notna(effort) else "false",
            "samplingEffortValue":                         int(effort) if pd.notna(effort) else "",
            "samplingEffortUnit":                          "net-nights" if pd.notna(effort) else "",
            "isAbundanceReported":                         "true",
            "isAbundanceCapReported":                      "false",
            "isVelocityReported":                          "false",
            "isLeastSpecificTargetCategoryQuantityInclusive": "true",
            "targetTaxonomicScope":                        "Actinopterygii",
            "excludedTaxonomicScope":                      "",
            "taxonomicScopeIsReadily":                     "true",
            "hasNonTargetTaxa":                            "false",
            "reportedWeather":                             "",
            "reportedExtremeConditions":                   "",
            "compilationSourceTypes":                      "fieldWork",
            "protocolNames":                               name,
            "protocolDescriptions":                        desc,
            "protocolReferences":                          PROTOCOL_REFERENCE,
            "isProtocolReported":                          "true",
        })

    hum_df = pd.DataFrame(rows)
    log.info(f"Humboldt Core: {len(hum_df)}")
    return hum_df


# --------------------------------------------------------------------------- #
# Build emof.csv
# --------------------------------------------------------------------------- #
def build_emof(occ_df: pd.DataFrame, log: logging.Logger) -> pd.DataFrame:
    """Two eMoF rows per occurrence: total catch weight + mean individual weight."""
    rows = []
    for _, row in occ_df.iterrows():
        oid = row["occurrenceID"]
        fw  = row.get("_fangst_w")
        ws  = row.get("_w_snitt")

        if pd.notna(fw):
            rows.append({
                "occurrenceID":              oid,
                "measurementID":             f"{oid}-total-weight",
                "measurementType":           "total catch weight",
                "measurementValue":          round(float(fw), 1),
                "measurementUnit":           "g",
                "measurementDeterminedDate": "",
                "measurementDeterminedBy":   "Fylkesmannen i Sogn og Fjordane",
                "measurementMethod":         "Weighed on scale in field",
                "measurementRemarks":        "",
            })
        if pd.notna(ws):
            rows.append({
                "occurrenceID":              oid,
                "measurementID":             f"{oid}-mean-weight",
                "measurementType":           "mean individual weight",
                "measurementValue":          round(float(ws), 1),
                "measurementUnit":           "g",
                "measurementDeterminedDate": "",
                "measurementDeterminedBy":   "Fylkesmannen i Sogn og Fjordane",
                "measurementMethod":         "Total catch weight divided by individual count",
                "measurementRemarks":        "",
            })

    emof_df = pd.DataFrame(rows)
    log.info(f"eMoF: {len(emof_df)}")
    return emof_df


# --------------------------------------------------------------------------- #
# Validation summary
# --------------------------------------------------------------------------- #
def print_validation(
    events: pd.DataFrame,
    occ_df: pd.DataFrame,
    hum_df: pd.DataFrame,
    emof_df: pd.DataFrame,
    log: logging.Logger,
) -> None:
    sep = "=" * 60
    log.info(f"\n{sep}")
    log.info("VALIDATION SUMMARY")
    log.info(sep)

    l0 = events[events["parentEventID"] == ""]
    l1 = events[events["parentEventID"] != ""]
    log.info(f"event.csv:      {len(events):5d} rows  "
             f"({len(l0)} report-level, {len(l1)} gear-level)")
    log.info(f"occurrence.csv: {len(occ_df):5d} rows")
    log.info(f"humboldt.csv:   {len(hum_df):5d} rows")
    log.info(f"emof.csv:       {len(emof_df):5d} rows")

    # Coordinates
    has_coords = l1["decimalLatitude"].notna() & (l1["decimalLatitude"] != "")
    log.info(f"\nGear-level events with coordinates: {has_coords.sum()} / {len(l1)}")
    no_coords = l1[~has_coords][["parentEventID", "locationID", "waterBody"]]
    for _, r in no_coords.iterrows():
        log.warning(f"  No coords: parentEventID={r['parentEventID']}  "
                    f"locationID={r['locationID']}  waterBody={r['waterBody']}")

    # Taxonomy
    with_id = occ_df["scientificNameID"].notna() & (occ_df["scientificNameID"] != "")
    log.info(f"\nOccurrences with scientificNameID: {with_id.sum()} / {len(occ_df)}")
    no_match = occ_df.loc[~with_id, "vernacularName"].value_counts()
    if len(no_match):
        log.warning(f"Species without GBIF match: {no_match.to_dict()}")

    log.info(sep)


# --------------------------------------------------------------------------- #
# Quality report writer
# --------------------------------------------------------------------------- #
def _md_row(*cells: str) -> str:
    escaped = [str(c).replace("|", "\\|") for c in cells]
    return "| " + " | ".join(escaped) + " |"


def write_quality_report(
    qr: QualityReporter,
    events: pd.DataFrame,
    occ_df: pd.DataFrame,
    hum_df: pd.DataFrame,
    emof_df: pd.DataFrame,
    log: logging.Logger,
) -> None:
    """Write data_quality_report.md and append a summary line to quality_log.md."""
    l0 = events[events["parentEventID"] == ""]
    l1 = events[events["parentEventID"] != ""]
    has_coords = l1["decimalLatitude"].notna() & (l1["decimalLatitude"] != "")

    lines: list[str] = []

    # ── Run info ─────────────────────────────────────────────────────────── #
    lines += [
        "# FMSF Data Quality Report",
        "",
        "## Run info",
        "",
        "| Field | Value |",
        "|-------|-------|",
        _md_row("Run timestamp",            qr.run_ts),
        _md_row("Raw Innsjøen rows loaded", qr.n_raw_inn),
        _md_row("Raw Fangsten rows loaded", qr.n_raw_fang),
        _md_row("Rows deleted",             len(qr.deletions)),
        _md_row("Rows with interpretations", len(qr.interpretations)),
        _md_row("Rows flagged for review",  len(qr.flags)),
        "",
    ]

    # ── Summary statistics ────────────────────────────────────────────────── #
    lines += [
        "## Summary statistics",
        "",
        "| File | Rows |",
        "|------|------|",
        _md_row(
            "event.csv",
            f"{len(events)} ({len(l0)} report-level, {len(l1)} gear-level)",
        ),
        _md_row("occurrence.csv", len(occ_df)),
        _md_row("humboldt.csv",   len(hum_df)),
        _md_row("emof.csv",       len(emof_df)),
        "",
        f"**Coordinates resolved:** {has_coords.sum()} / {len(l1)} gear-level events",
        "",
    ]

    if len(occ_df) > 0:
        ind_counts = (
            occ_df.assign(
                _n=pd.to_numeric(occ_df["individualCount"], errors="coerce")
            )
            .groupby("vernacularName")["_n"]
            .sum()
            .sort_values(ascending=False)
        )
        sci_map = (
            occ_df.drop_duplicates("vernacularName")
            .set_index("vernacularName")["scientificName"]
        )
        lines += [
            f"**Species recorded ({len(ind_counts)}):**",
            "",
            "| Vernacular name | Scientific name | Total individuals |",
            "|-----------------|-----------------|-------------------|",
        ]
        for vname, total in ind_counts.items():
            sci = sci_map.get(vname, "")
            total_str = str(int(total)) if pd.notna(total) else "?"
            lines.append(_md_row(vname, sci, total_str))
        lines.append("")

    # ── Rows deleted ─────────────────────────────────────────────────────── #
    lines += ["## Rows deleted", ""]
    if qr.deletions:
        lines += [
            "| row_id | original_value | reason |",
            "|--------|----------------|--------|",
        ]
        for d in qr.deletions:
            lines.append(_md_row(d["row_id"], d["original_value"], d["reason"]))
    else:
        lines.append("None.")
    lines.append("")

    # ── Interpretations ───────────────────────────────────────────────────── #
    lines += ["## Rows with interpretations / assumptions", ""]
    if qr.interpretations:
        lines += [
            "| row_id | field | original_value | interpreted_as | reason |",
            "|--------|-------|----------------|----------------|--------|",
        ]
        for item in qr.interpretations:
            lines.append(_md_row(
                item["row_id"], item["field"],
                item["original_value"], item["interpreted_as"], item["reason"],
            ))
    else:
        lines.append("None.")
    lines.append("")

    # ── Flags ────────────────────────────────────────────────────────────── #
    lines += ["## Flagged for manual review", ""]
    if qr.flags:
        lines += [
            "| row_id | issue | suggested_action |",
            "|--------|-------|------------------|",
        ]
        for item in qr.flags:
            lines.append(_md_row(item["row_id"], item["issue"], item["suggested_action"]))
    else:
        lines.append("None.")
    lines.append("")

    report_path = DATASET_DIR / "data_quality_report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    log.info(f"Quality report written: {report_path}")

    # ── Append timestamped summary to quality_log.md ──────────────────────── #
    log_path = LOGS_DIR / "quality_log.md"
    header = "" if log_path.exists() else "# FMSF Quality Log\n"
    summary = (
        f"\n## {qr.run_ts}\n\n"
        f"- Raw Innsjøen rows: {qr.n_raw_inn}\n"
        f"- Raw Fangsten rows: {qr.n_raw_fang}\n"
        f"- Rows deleted: {len(qr.deletions)}\n"
        f"- Interpretations: {len(qr.interpretations)}\n"
        f"- Flags: {len(qr.flags)}\n"
        f"- event.csv: {len(events)} rows | "
        f"occurrence.csv: {len(occ_df)} rows | "
        f"humboldt.csv: {len(hum_df)} rows | "
        f"emof.csv: {len(emof_df)} rows\n"
        f"- Coordinates resolved: {has_coords.sum()} / {len(l1)} gear-level events\n"
    )
    with open(log_path, "a", encoding="utf-8") as lf:
        lf.write(header + summary)
    log.info(f"Quality log updated: {log_path}")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    run_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log = setup_logging(run_ts)
    qr  = QualityReporter(run_ts)
    log.info("FMSF → DwC-A pipeline starting")

    inn, fang = load_all_raw(log, qr)
    merged = build_merged(inn, fang, log, qr)
    merged = assign_event_ids(merged)

    # ── UUID mapping: load stable map, mint new UUIDs for any new IDs ──────── #
    uuid_map = load_uuid_map()
    all_refs = merged["Referanse"].dropna().unique().tolist()
    merged = apply_uuid_mapping(merged, all_refs, uuid_map, log)

    taxonomy = build_taxonomy(merged, log)

    events, l1 = build_events(merged, uuid_map, log)
    occ_df  = build_occurrences(merged, taxonomy, uuid_map, log, qr)
    hum_df  = build_humboldt(l1, log)
    emof_df = build_emof(occ_df, log)

    # Save UUID map (persists new UUIDs for future runs)
    save_uuid_map(uuid_map)
    log.info(f"UUID map saved → {UUID_MAP_PATH}")

    # Strip internal columns before writing
    occ_out = occ_df.drop(columns=[c for c in occ_df.columns if c.startswith("_")])

    events.to_csv(  PROCESSED_DIR / "event.csv",      index=False, encoding="utf-8")
    occ_out.to_csv( PROCESSED_DIR / "occurrence.csv", index=False, encoding="utf-8")
    hum_df.to_csv(  PROCESSED_DIR / "humboldt.csv",   index=False, encoding="utf-8")
    emof_df.to_csv( PROCESSED_DIR / "emof.csv",       index=False, encoding="utf-8")

    log.info(f"\nOutput written to {PROCESSED_DIR}")
    print_validation(events, occ_df, hum_df, emof_df, log)
    write_quality_report(qr, events, occ_df, hum_df, emof_df, log)


if __name__ == "__main__":
    main()
