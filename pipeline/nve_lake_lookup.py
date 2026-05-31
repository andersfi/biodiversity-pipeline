"""
NVE Innsjødatabase lookup — resolve vatn_lnr to WGS84 coordinates.

Fast path: loads pre-computed centroids from a Parquet cache at
  pipeline/reference_data/NVE_innsjo/nve_lake_centroids.parquet

Slow path (first run or --export-cache): reads the ESRI GDB, computes
centroids, converts to WGS84, and writes the Parquet file.

Requires pyogrio, shapely, pyproj, and pandas.
The GDB must be downloaded separately; see pipeline/reference_data/README.md.
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd

_REF_DIR = Path(__file__).parent / "reference_data" / "NVE_innsjo"
_GDB_PATH = _REF_DIR / "NVEKartdata" / "NVEData.gdb"
_PARQUET_PATH = _REF_DIR / "nve_lake_centroids.parquet"
_LAYER = "Innsjo"

# Module-level cache; populated on first call to get_lake_coordinates()
_CACHE: dict[int, dict] | None = None


def _build_from_gdb() -> pd.DataFrame:
    """Read GDB, compute WGS84 centroids, return DataFrame."""
    import pyogrio.raw as raw
    from pyproj import Transformer
    from shapely import from_wkb, centroid as shapely_centroid

    if not _GDB_PATH.exists():
        raise FileNotFoundError(
            f"NVE GDB not found at {_GDB_PATH}. "
            "See pipeline/reference_data/README.md for download instructions."
        )

    print(f"Reading GDB from {_GDB_PATH} …")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        meta, _, geometry_wkb, fields_data = raw.read(str(_GDB_PATH), layer=_LAYER)

    field_names = list(meta["fields"])
    vatn_idx = field_names.index("vatnLnr")
    navn_idx = field_names.index("navn")

    print("Computing centroids and converting to WGS84 …")
    transformer = Transformer.from_crs("EPSG:25833", "EPSG:4326", always_xy=True)
    geometries = from_wkb(geometry_wkb)
    centroids = shapely_centroid(geometries)
    xs = np.array([c.x for c in centroids])
    ys = np.array([c.y for c in centroids])
    lons, lats = transformer.transform(xs, ys)

    df = pd.DataFrame({
        "vatn_lnr": fields_data[vatn_idx].astype(np.int32),
        "lake_name": fields_data[navn_idx],
        "decimalLatitude": np.round(lats, 7),
        "decimalLongitude": np.round(lons, 7),
    })
    df["lake_name"] = df["lake_name"].fillna("")
    return df


def export_cache() -> Path:
    """Build centroid Parquet from GDB and write it. Returns the path."""
    df = _build_from_gdb()
    _PARQUET_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(_PARQUET_PATH, index=False)
    print(f"Cache written: {_PARQUET_PATH} ({len(df):,} lakes)")
    return _PARQUET_PATH


def _load_cache() -> dict[int, dict]:
    global _CACHE
    if _CACHE is not None:
        return _CACHE

    if _PARQUET_PATH.exists():
        df = pd.read_parquet(_PARQUET_PATH)
    elif _GDB_PATH.exists():
        df = _build_from_gdb()
    else:
        raise FileNotFoundError(
            f"Neither the Parquet cache ({_PARQUET_PATH}) nor the GDB "
            f"({_GDB_PATH}) was found. See pipeline/reference_data/README.md."
        )

    _CACHE = {
        int(row.vatn_lnr): {
            "vatn_lnr": int(row.vatn_lnr),
            "lake_name": row.lake_name,
            "decimalLatitude": float(row.decimalLatitude),
            "decimalLongitude": float(row.decimalLongitude),
            "geodeticDatum": "WGS84",
            "coordinateUncertaintyInMeters": "500",
            "source": "NVE Innsjødatabase vatn_lnr lookup",
        }
        for row in df.itertuples(index=False)
    }
    return _CACHE


def get_lake_coordinates(vatn_lnr: int) -> dict | None:
    """
    Look up a Norwegian lake by vatn_lnr.
    Returns dict with: vatn_lnr, lake_name, decimalLatitude, decimalLongitude,
    geodeticDatum, coordinateUncertaintyInMeters, source
    Returns None if not found.
    """
    return _load_cache().get(vatn_lnr)


if __name__ == "__main__":
    import sys

    args = sys.argv[1:]

    if "--export-cache" in args:
        export_cache()
        args = [a for a in args if a != "--export-cache"]

    ids = [int(x) for x in args] if args else [1, 100, 1000]
    source = "Parquet cache" if _PARQUET_PATH.exists() else "GDB"
    print(f"Looking up lakes (source: {source}) …")
    for vid in ids:
        result = get_lake_coordinates(vid)
        if result:
            print(
                f"  vatn_lnr={result['vatn_lnr']:6d}  "
                f"{result['lake_name']:30s}  "
                f"lat={result['decimalLatitude']:.6f}  "
                f"lon={result['decimalLongitude']:.6f}"
            )
        else:
            print(f"  vatn_lnr={vid}: NOT FOUND")
