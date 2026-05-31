# FMSF Dataset Inspection Report

**Dataset:** Freshwater fish survey data (FMSF) — gill-net catch data, Sogn og Fjordane  
**Periods:** 1994–1997, 2001–2004, 2006–2009  
**Inspected:** 2026-05-31  
**Source files:**
- `raw/FMSF_Aggregerte_garnfangster_1994-1997.xlsx`
- `raw/FMSF_Aggregerte_garnfangster_2001-2004.xlsx`
- `raw/FMSF_Aggregerte_garnfangster_2006-2009.xlsx`
- `processed/DwC_FMSF_1994-2009.xlsx`
- `processed/MODIFIED_DwC_FMSF_1994-2009.xlsx_LAKKA_08092016.xlsx`
- `processed/readme.txt`

---

## a) Raw Data

### Sheet structure

All three files have the same sheet layout and near-identical column names.

| Sheet | 1994–1997 | 2001–2004 | 2006–2009 | Role |
|---|---|---|---|---|
| `Innsjøen` | 78 rows | 85 rows | 80 rows | Lake metadata — one row per lake visit |
| `Fangsten` | 82 rows | 109 rows | 99 rows | Catch data — one row per gear-type × species |
| `Kjemien` | 78 rows | 106 rows | 80 rows | Water chemistry (ancillary) |
| `Ald_vekst` | 81 rows | 95 rows | 99 rows | Age/growth (ancillary) |
| `Diett` | 84 rows | 99 rows | 107 rows | Diet analysis (ancillary) |
| `Parasitter` | 0 rows | — | 85 rows | Parasites (ancillary) |
| `Koder` | 84 rows | 84 rows | 84 rows | Code lookup table |
| `Hjelperegning` | empty | empty | empty | Calculation scratch sheet |

The key sheets for DwC conversion are **`Innsjøen`** and **`Fangsten`**.

### `Innsjøen` — lake metadata fields

| Raw field | Role | Coverage | Notes |
|---|---|---|---|
| `Ugedalnr` | Field/lake identifier (e.g. RSF-001) | 100% | Links to Fangsten; → `fieldNumber` |
| `Innsjø` | Lake name (Norwegian) | 100% | → `waterBody` and `locality` |
| `Vatn_lnr` | NVE lake number | 100% / 99% / 100% | → `locationID`; used for coordinate lookup |
| `Kommune_fr` | Municipality | 100% | → `municipality` |
| `Fylke_fr` | County (abbreviated, e.g. S-F) | 100% | → `stateProvince` (needs expansion) |
| `Aar` | Year | 100% | → `year` component of `eventDate` |
| `Md` | Month | 15% / 99% / 100% | → `month` component of `eventDate` |
| `Dag` | Day | **0% — never filled in** | Cannot be used |
| `HOH (HRV-Nat)` | Elevation m.a.s.l. | 100% | → `minimumElevationInMeters` / EML coverage |
| `Areal_HRV_Nat)` | Lake area (ha) | 100% | → Humboldt or eMoF |
| `Dyp_max` | Max depth (m) | ~15–33% | → `maximumDepthInMeters` where present |
| `Pavirk_reg` | Hydropower regulation code | 100% | → `habitat` / `eventRemarks` |
| `Utsett_typ`, `Utsett_n`, `Utsett_ald` | Stocking info (type, count, age) | Partial | → `occurrenceRemarks` / `establishmentMeans` |
| `Referanse` | Report reference (e.g. FMSF-4-1997) | 100% | → `parentEventID` |
| `Aure`, `Roye`, `Abbor`, etc. | Species presence flags (binary) | Partial | Not needed — catch data is in Fangsten |

### `Fangsten` — catch data fields

| Raw field | Role | Notes |
|---|---|---|
| `Ugedalnr` | Lake identifier | Join key to Innsjøen |
| `Innsjø` | Lake name | Redundant with Innsjøen |
| `Md` / `År` | Month / year | Date; day always 0% |
| `Redsk` | Gear position: 1=bottom, 2=pelagic/float | → part of gear description |
| `Unnamed: 6` | Gear short name (Bunng / Flyteg) | Decoded from Koder |
| `Type_ser` | Gear series type code (1 = Nordic multimesh) | → `samplingProtocol` |
| `Unnamed: 8` | Gear full name (e.g. "Nordic bunng") | → `samplingProtocol` |
| `G_antser` | Number of series deployed (net-nights) | → `samplingEffort` |
| `G_garnperser` | Nets per series (always 1) | Constant |
| `G_arealpergarn` | Area per net m² (almost always 45 m²) | Near-constant |
| `G_totareal` | Total net area m² (= G_antser × 45) | → `sampleSizeValue` |
| `Art` | Species code (integer from Koder) | Internal code only |
| `Art_form` | Species name in Norwegian | → `vernacularName` |
| `Fangst_n` | Number of individuals caught | → `individualCount` |
| `Fangst_w` | Total weight of catch (grams) | → `organismQuantity` / eMoF |
| `W_snitt` | Mean individual weight (g) | → eMoF |
| `LF_n`, `LF_u15` … `LF_ov40` | Length-frequency bins | → eMoF (optional) |
| `Modhunn_n`, `Modhunn_snitt` | Mature female count/mean weight | → eMoF (optional) |
| `Merknader` | Free-text remarks | → `eventRemarks` / `occurrenceRemarks` |

### Gear type codes (from `Koder` sheet — identical across all three files)

| Code | Short name | Description |
|---|---|---|
| 1 | Nordic bunng | Nordic multimesh bottom gillnet; mesh sizes variable; net area 45 m² |
| 2 | SNSFserie enkeltgarn | SNSF single-mesh bottom gillnets (10–45 mm); 27×1.5 m |
| 3 | Jensenserie enkeltgarn | Jensen series single-mesh gillnets (21–52 mm) |
| 4 | Bunngarn enkeltgarn | Single bottom gillnet; mesh size in remarks |
| 5 | Utvidet Jensen16 | Extended Jensen series + 16 mm; net area 337.5 m² |
| 9 | SNSF flytegarn | SNSF pelagic multimesh gillnet (10–45 mm); 54×6 m |
| 10/11 | Ugedal bunngarn | Ugedal bottom gillnets (12.5–35 mm); series area 225 m² |

Gear position code 1 (bottom) dominates in all periods. Code 2 (pelagic/float) occurs in ~10–13% of Fangsten rows.

### Species detected (from `Art_form`)

| Norwegian name | Scientific name | Periods |
|---|---|---|
| Aure | *Salmo trutta* | All three |
| Røye | *Salvelinus alpinus* | All three |
| Ørekyte | *Pseudorasbora parva* | 2001–2004 |
| Laks | *Salmo salar* | 2006–2009 |
| Sjøaure | *Salmo trutta* (sea-run) | 2006–2009 |
| Regnbueaure | *Oncorhynchus mykiss* | 2006–2009 |
| Skrubbe | *Platichthys flesus* | 2006–2009 |

### Consistency across the three periods

Column names, sheet structure, and Koder lookup tables are **identical** across all three files. Minor differences:
- Year column is `Aar` in Innsjøen and `År` in Fangsten (both consistent within each sheet)
- 2006–2009 `Kjemien` has two extra unnamed columns
- `Habitat` column present in `Ald_vekst` for 1994–1997 only
- Month (`Md`) coverage is very low (15%) in 1994–1997 Innsjøen, improving to 99–100% in later periods

---

## b) Processed / Manual DwC Mapping

### Overview

The two processed files (`DwC_FMSF_1994-2009.xlsx` and `MODIFIED_DwC_FMSF_1994-2009.xlsx_LAKKA_08092016.xlsx`) are **identical in content** — the second is a renamed copy with no changes.

Each file has four sheets: `occurence`, `event`, `location`, `notes`.

**readme.txt summary:** Created by Sigrid Skoglund (2016-01-20, modified 2016-03-10). Describes the dataset as CPUE data from Nordic gill-net surveys in hydropower-regulated lakes in Sogn og Fjordane, 1994–2009. Contact: Ola Ugedal (NINA). Lists intended DwC tables: LOCATION, EVENT, OCCURRENCE AND MEASUREMENTS.

### What was mapped — field inventory

**`occurence` sheet (283 rows):**

| DwC field | Populated | Source |
|---|---|---|
| `occurrenceID` | 283/283 | Constructed (OU-FMSF-OCC-NNNN) |
| `eventID` | 283/283 | Ugedalnr + gear suffix |
| `basisOfRecord` | 283/283 | "HumanObservation" |
| `vernacularName_NO` | 283/283 | Art_form |
| `scientificName` | 283/283 | Looked up from Art_form |
| `individualcount` | 266/283 | Fangst_n |
| `organmisQuantity` | 246/283 | Fangst_w (weight in grams) |
| `organismQuantityType` | 258/283 | "mass in grams" |
| `establishmentMeans` | 144/283 | Partially from stocking fields |
| `occurenceRemarks` | 136/283 | Partially filled |
| `waterBody`, `locationID` | 283/283 | Innsjø, Vatn_lnr |

**`event` sheet (281 rows):**

| DwC field | Populated | Source |
|---|---|---|
| `eventID` | 281/281 | Report ref + Ugedalnr |
| `parenteventID` | 269/281 | Referanse |
| `year` | 281/281 | Aar |
| `month` | 204/281 | Md |
| `day` | 190/281 | Dag (mostly zeros — unclear source) |
| `samplingEffort` | 269/281 | G_antser |
| `sampleSizeValue` | 269/281 | G_totareal |
| `sampleSizeUnit` | 269/281 | "area m2" |
| `samplingProtocol` | 281/281 | "report" (wrong — see below) |
| `eventDate` | **0/281** | Never constructed |
| `recordedBy`, `rightsHolder` | 281/281 | "FM Sogn og Fjordane" |

**`location` sheet (154 rows):**

| DwC field | Populated | Notes |
|---|---|---|
| `waterBody` | 154/154 | Lake name |
| `locationID` | 154/154 | Vatn_lnr |
| `municipality` | 154/154 | Kommune_fr |
| `country` | 154/154 | Norway |
| `countrycode` | 154/154 | NO |
| `decimalLatitude` | **0/154** | Entirely empty |
| `decimalLongitude` | **0/154** | Entirely empty |
| `geodeticDatum` | **0/154** | Entirely empty |
| `locationRemarks` | **0/154** | Entirely empty |

### Problems with the manual mapping

| # | Problem | Severity |
|---|---|---|
| 1 | **Coverage: only 1994–1997 processed** (~283 rows out of ~290 total across all three periods) | Critical |
| 2 | **Coordinates entirely missing** — location sheet columns present but all empty | Critical |
| 3 | **`eventDate` never constructed** — only separate year/month/day columns; `eventDate` = 0/281 | Critical |
| 4 | **`samplingProtocol = "report"`** — should describe the actual gear type | Wrong |
| 5 | **`scientificNameID` absent** — no GBIF Backbone taxon URI | Missing |
| 6 | **Full taxonomy absent** — no kingdom, phylum, class, order, family, genus, etc. | Missing |
| 7 | **Humboldt Core entirely absent** | Missing |
| 8 | **eMoF absent** | Missing |
| 9 | **`occurrenceStatus` absent** | Missing |
| 10 | Typo: `organmisQuantity` (not `organismQuantity`) | Wrong |
| 11 | Typo: `occurenceRemarks` (not `occurrenceRemarks`) | Wrong |
| 12 | `art_ID` is an internal code, not a valid DwC/GBIF identifier | Wrong |
| 13 | `measurementDeterminedBy` is not a standard DwC field | Non-standard |
| 14 | `day` values suspicious — source `Dag` field is 0% populated in raw data | Unclear |

---

## c) Gaps vs Target Format

### Event core

| Field | Status | Action needed |
|---|---|---|
| `eventID` | Partial (1994–1997 only) | Rebuild for all three periods |
| `parentEventID` | Partial | Rebuild |
| `eventDate` | Missing | Construct as `YYYY-MM` or `YYYY` from Aar + Md |
| `samplingProtocol` | Wrong ("report") | Decode from Type_ser + Redsk via Koder |
| `samplingEffort` | Present | = G_antser (net-nights); retain |
| `sampleSizeValue` | Present | = G_totareal (m²); retain |
| `sampleSizeUnit` | Present | Standardise to "square metres" |
| `locationID` | Present | = Vatn_lnr |
| `waterBody` | Present | = Innsjø |
| `locality` | Missing | → Innsjø |
| `decimalLatitude` | **Missing** | Resolve via `nve_lake_lookup(Vatn_lnr)` |
| `decimalLongitude` | **Missing** | Resolve via `nve_lake_lookup(Vatn_lnr)` |
| `geodeticDatum` | **Missing** | → "WGS84" |
| `coordinateUncertaintyInMeters` | **Missing** | → "500" (NVE centroid) |
| `country` / `countryCode` | Present | Norway / NO |
| `stateProvince` | Present but abbreviated | Expand Fylke_fr codes to full names |
| `municipality` | Present | = Kommune_fr |
| `habitat` | Missing | → "lake" or "regulated lake" from Pavirk_reg |
| `minimumDepthInMeters` | Sparse (15–33%) | Include where available |
| `footprintWKT` | Missing | Optional; could derive from NVE polygon |
| `verbatimCoordinates` | Missing | Not in source; omit |

### Occurrence extension

| Field | Status | Action needed |
|---|---|---|
| `occurrenceID` | Partial | Rebuild for all periods |
| `eventID` | Partial | Rebuild |
| `scientificName` | Present | Verify against GBIF backbone |
| `scientificNameID` | **Missing** | GBIF backbone lookup → taxon URI |
| `vernacularName` | Present | = Art_form (Norwegian) |
| `kingdom` → `genus` | **Missing** | Derive from GBIF backbone match |
| `taxonRank` | **Missing** | → "species" for all |
| `individualCount` | Present | = Fangst_n |
| `organismQuantity` | Present | = Fangst_w (grams) |
| `organismQuantityType` | Present | Standardise to "grams (total wet mass)" |
| `occurrenceStatus` | **Missing** | → "present" for all catch rows |
| `basisOfRecord` | Present | "HumanObservation" — correct |
| `identifiedBy` | Missing | → "Fylkesmannen i Sogn og Fjordane" |
| `recordedBy` | Missing | → same |
| `occurrenceRemarks` | Sparse | From stocking info + Merknader |

### Humboldt Core extension

Entirely absent. All fields need to be constructed.

Key fields to derive from available data:

| Humboldt field | Source |
|---|---|
| `eventID` | Event ID (same as Event core) |
| `verbatimSiteDescriptions` | "Regulated mountain lake, hydropower reservoir" from Pavirk_reg |
| `verbatimSiteNames` | Innsjø |
| `isSamplingEffortReported` | true |
| `samplingEffortValue` | G_antser |
| `samplingEffortUnit` | "net-nights" |
| `isAbundanceReported` | true |
| `targetTaxonomicScope` | "Actinopterygii" |
| `protocolNames` | Decoded from Type_ser + Redsk |
| `protocolDescriptions` | From Koder full description |
| `isProtocolReported` | true |
| `compilationSourceTypes` | "fieldWork" |

### eMoF extension

Not present in existing mapping. Recommended additions:

| measurementType | Source field | Unit |
|---|---|---|
| total catch weight | Fangst_w | g |
| mean individual weight | W_snitt | g |

---

## d) vatn_lnr

`Vatn_lnr` is present in all three raw files:

| Period | Coverage |
|---|---|
| 1994–1997 | 78 / 78 (100%) |
| 2001–2004 | 84 / 85 (99%) — one lake missing |
| 2006–2009 | 80 / 80 (100%) |

Values are NVE lake numbers (integer). Confirmed working with `pipeline/nve_lake_lookup.py` — the Parquet cache resolves coordinates instantly for all 268,111 Norwegian lakes. The single missing `Vatn_lnr` in 2001–2004 will need manual review.

---

## Proposed Mapping Plan

### Event hierarchy (two levels)

```
Level 0 — Report parent event (one per Referanse value):
  eventID           = Referanse  (e.g. "FMSF-4-1997")
  eventDate         = Aar  (year only)
  datasetName       = "FMSF"
  [no location or sampling fields]

Level 1 — Gear-deployment event (one per Fangsten row = Ugedalnr × Redsk):
  eventID           = "{Ugedalnr}-{Redsk}"  (e.g. "RSF-001-1")
  parentEventID     = Referanse
  eventDate         = "{Aar}-{Md:02d}" if Md present, else "{Aar}"
  samplingProtocol  = decoded from Type_ser + Redsk (e.g. "Nordic multimesh bottom gillnet")
  samplingEffort    = "{G_antser} net-nights"
  sampleSizeValue   = G_totareal
  sampleSizeUnit    = "square metres"
  locationID        = Vatn_lnr
  waterBody         = Innsjø
  locality          = Innsjø
  decimalLatitude   = nve_lake_lookup(Vatn_lnr)
  decimalLongitude  = nve_lake_lookup(Vatn_lnr)
  geodeticDatum     = "WGS84"
  coordinateUncertaintyInMeters = "500"
  country           = "Norway"
  countryCode       = "NO"
  stateProvince     = expanded from Fylke_fr
  municipality      = Kommune_fr
  habitat           = "lake" or "regulated lake" (from Pavirk_reg)
  minimumElevationInMeters = HOH (in eventRemarks or EML)
  eventRemarks      = Merknader (where present)
```

### Occurrence extension

```
  occurrenceID          = "FMSF-OCC-{NNNNN}"  (zero-padded running number)
  eventID               = "{Ugedalnr}-{Redsk}"
  basisOfRecord         = "HumanObservation"
  occurrenceStatus      = "present"
  scientificName        = from GBIF backbone match on Art_form
  scientificNameID      = GBIF taxon URI (https://www.gbif.org/species/{key})
  vernacularName        = Art_form
  kingdom / phylum / class / order / family / genus = from GBIF match
  taxonRank             = "species"
  individualCount       = Fangst_n
  organismQuantity      = Fangst_w
  organismQuantityType  = "grams (total wet mass)"
  identifiedBy          = "Fylkesmannen i Sogn og Fjordane"
  recordedBy            = "Fylkesmannen i Sogn og Fjordane"
  occurrenceRemarks     = stocking status (from Utsett_typ) + Merknader
```

### Humboldt Core extension

One row per Level-1 event, constructed from Innsjøen + Fangsten fields as described in section c.

### eMoF extension

Two measurement rows per occurrence: total catch weight (`Fangst_w`) and mean individual weight (`W_snitt`, where present).

---

## Open Questions

1. **Date precision:** Day is never recorded. Proposed: `eventDate = "1997-07"` when month known, `"1997"` when only year. Confirm this is acceptable for GBIF.

2. **`Fylke_fr` expansion:** Values like "S-F" map to the historical county "Sogn og Fjordane" (now merged into "Vestland"). Should `stateProvince` use the historical name (at time of survey), the current administrative name, or both?

3. **Single missing `Vatn_lnr`** (2001–2004): leave coordinates blank with `eventRemarks = "vatn_lnr not available; coordinates could not be resolved"`, or attempt matching by lake name?

4. **Catch weight units:** `Fangst_w` appears to be in grams (sample values: 1325, 1818, 8381). Please confirm.

5. **Zero-catch records:** The raw data records only positive catches. Should we add explicit `occurrenceStatus = "absent"` rows for species known from a lake (from Innsjøen species flags) but not caught in a given gear deployment, or record only presences?
