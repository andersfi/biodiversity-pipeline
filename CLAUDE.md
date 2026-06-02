# Biodiversity Data Pipeline — Claude Code Instructions

## Purpose
This project converts raw biodiversity survey data (from any source and format) into
Darwin Core Archives (DwC-A) of type **Event core** with **Humboldt Core extension**,
ready for publication on GBIF via the NTNU IPT instance (https://gbif.vm.ntnu.no).

The pipeline follows the GBIF EIA best practices guide:
https://docs.gbif.org/eia-best-practices/1.0/en/

Reference datasets showing the target output format:
- https://gbif.vm.ntnu.no/resource?r=benthic_invertebrates_biogeographical_mapping_ntnu_university_museum
- https://gbif.vm.ntnu.no/resource?r=fish_status_survey_of_nordic_lakes
- https://www.gbif.org/dataset/e306fa70-381e-4330-8e68-1f447b46a850

Always fetch the original DwC-A archive (not the GBIF scraped version) for field-level
reference, since GBIF's representation does not contain all information.

---

## Repository structure

```
biodiversity-pipeline/
├── CLAUDE.md                        ← this file
├── README.md
├── .gitignore
├── pipeline/                        ← shared, reusable scripts
│   ├── to_dwca.py                   ← converts processed data to DwC-A format
│   ├── eml_writer.py                ← generates EML metadata XML
│   ├── summary.py                   ← generates per-dataset summary.md
│   └── validate.py                  ← validates output against DwC-A schema
├── datasets/
│   └── {dataset-slug}/              ← one folder per source dataset
│       ├── notes.md                 ← dataset-specific notes, quirks, decisions
│       ├── raw/                     ← UNTOUCHED source files (never modify)
│       ├── processed/               ← cleaned, structured intermediate files
│       │   ├── event.csv
│       │   ├── occurrence.csv
│       │   ├── humboldt.csv
│       │   └── emof.csv             ← ExtendedMeasurementOrFact (optional)
│       ├── dwca/                    ← final Darwin Core Archive output
│       │   ├── event.csv
│       │   ├── occurrence.csv
│       │   ├── humboldt.csv
│       │   ├── emof.csv
│       │   ├── meta.xml
│       │   └── eml.xml
│       ├── summary.md               ← auto-generated summary statistics
│       └── logs/
│           └── run_YYYYMMDD_HHMMSS.log
└── pdf-pipeline/                    ← separate sub-project for OCR/scanned sources
    └── CLAUDE.md                    ← its own instructions (developed separately)
```

**Rule: never modify anything in `raw/`. All transformations write to `processed/` or `dwca/`.**

---

## Output format specification

### Darwin Core Archive structure
Every dataset must produce a valid DwC-A with:

| File | Role | Required |
|------|------|----------|
| `event.csv` | Event core | Yes |
| `occurrence.csv` | Occurrence extension | Yes |
| `humboldt.csv` | Humboldt Core extension | Yes |
| `emof.csv` | ExtendedMeasurementOrFact extension | If sampling effort data exists |
| `meta.xml` | DwC-A descriptor | Yes |
| `eml.xml` | Dataset metadata | Yes |

### Event core — required fields
```
eventID, parentEventID, eventDate, eventTime, habitat, samplingProtocol,
samplingEffort, sampleSizeValue, sampleSizeUnit, locationID, waterBody,
country, countryCode, stateProvince, municipality, locality,
decimalLatitude, decimalLongitude, geodeticDatum, coordinateUncertaintyInMeters,
verbatimCoordinates, verbatimCoordinateSystem, verbatimSRS,
minimumDepthInMeters, maximumDepthInMeters, footprintWKT
```

### Occurrence extension — required fields
```
occurrenceID, eventID, basisOfRecord, occurrenceStatus,
scientificName, scientificNameID, kingdom, phylum, class, order,
family, genus, specificEpithet, taxonRank, vernacularName,
individualCount, organismQuantity, organismQuantityType,
identifiedBy, dateIdentified, identificationRemarks,
occurrenceRemarks, recordedBy
```

### Humboldt Core extension — required fields
```
eventID, verbatimSiteDescriptions, verbatimSiteNames, siteCount,
siteNestingDescription, isSamplingEffortReported, samplingEffortValue,
samplingEffortUnit, isAbundanceReported, isAbundanceCapReported,
isVelocityReported, isLeastSpecificTargetCategoryQuantityInclusive,
targetTaxonomicScope, excludedTaxonomicScope, taxonomicScopeIsReadily,
hasNonTargetTaxa, reportedWeather, reportedExtremeConditions,
compilationSourceTypes, protocolNames, protocolDescriptions,
protocolReferences, isProtocolReported
```

### EML metadata — required elements
The `eml.xml` must follow the GBIF EML profile (eml-2.2.0) and include:
- `<title>` — full descriptive dataset title
- `<creator>` — with ORCID if available
- `<metadataProvider>`
- `<contact>`
- `<pubDate>`
- `<language>` — always `eng`
- `<abstract>` — substantive description of the dataset
- `<keywordSet>` — including GBIF dataset type vocabulary terms
- `<intellectualRights>` — default to CC-BY 4.0 unless stated otherwise
- `<coverage>` — temporal and geographic
- `<methods>` — methodStep with sampling protocol details
- `<project>` — title and personnel
- `<maintenanceUpdateFrequency>`

---

## Sampling effort — critical rule

**This is the most important data quality requirement.**

For every dataset, sampling effort and sampling protocol must be either:
1. **Recorded** in `samplingProtocol`, `samplingEffort`, `sampleSizeValue`,
   `sampleSizeUnit` (Event core) and the Humboldt Core effort fields, OR
2. **Explicitly flagged** as absent with a note in `notes.md` explaining why
   the information is not available and what is known about the sampling design.

Never leave these fields silently empty. If unknown, use `eventRemarks` to state
`"Sampling effort not recorded in source data"` and document in `notes.md`.

---

## Identifier policy — UUID for eventID and occurrenceID

**This is a hard requirement for all datasets.**

- `eventID` and `occurrenceID` in the output CSVs must be **UUID4 URNs**
  in the form `urn:uuid:<uuid4>`.
- The original source identifiers are **preserved but moved**:
  - Original event ID → `dwc:fieldNumber`
  - Original occurrence ID → `dwc:recordNumber`
- UUIDs are generated **once** on the first pipeline run and stored in a
  file `datasets/{slug}/uuid_map.json` with the structure:
  ```json
  {
    "event":      { "<original_id>": "urn:uuid:<uuid4>", ... },
    "occurrence": { "<original_id>": "urn:uuid:<uuid4>", ... }
  }
  ```
- On every subsequent run the same UUIDs are reused (loaded from the file).
  New UUIDs are only minted for IDs not already present in the map.
- `uuid_map.json` **must be committed to git** — it is the authoritative
  provenance link between raw source IDs and published UUIDs.
- `parentEventID` references must also be resolved via the same map so all
  cross-references remain consistent.
- Log how many UUIDs were newly minted vs reused on each run.

---

## Taxonomic handling

- Always attempt to match scientific names against the GBIF Backbone Taxonomy
  using the GBIF species API: `https://api.gbif.org/v1/species/match?name=...`
- Store the matched `scientificNameID` (GBIF taxon key as a URI:
  `https://www.gbif.org/species/{key}`) in the occurrence file
- If a name cannot be matched, flag it in `occurrenceRemarks` and log it
- Norwegian vernacular names should be preserved in `vernacularName`
- Taxonomic groups expected in freshwater datasets:
  Ephemeroptera, Plecoptera, Trichoptera (EPT), Diptera, Coleoptera,
  Odonata, Crustacea, Mollusca, Annelida, fish (Actinopterygii), Amphibia

---

## Coordinate handling

- Target CRS: WGS84 (EPSG:4326), `geodeticDatum = "WGS84"`
- Norwegian historical data often uses NGO48 or EUREF89/UTM — always convert
  and record `verbatimCoordinates` + `verbatimCoordinateSystem` + `verbatimSRS`
- Use `pyproj` for coordinate conversion
- Norwegian water body names should be preserved in `waterBody` and `locality`
- NVE lake/river IDs should be stored in `locationID` if present

---

## Coding conventions

- Python 3, using: `pandas`, `numpy`, `lxml`, `pyproj`, `requests`, `pathlib`
- All file paths use `pathlib.Path` — no hardcoded absolute paths
- UTF-8 encoding throughout
- Date format: ISO 8601 (`YYYY-MM-DD` or `YYYY-MM-DD/YYYY-MM-DD` for ranges)
- All scripts must write a timestamped log to the dataset's `logs/` folder
- Scripts must be runnable standalone: `python pipeline/to_dwca.py datasets/my-dataset/`

---

## Per-session workflow

When starting a session on a new or existing dataset:

1. Read `datasets/{slug}/notes.md` first if it exists
2. Inspect the raw files — understand structure, language, encoding, field names
3. Compare against any previous processed output — flag differences explicitly
4. Ask before making assumptions about ambiguous fields
5. Write a cleaning/mapping script to `pipeline/` (reuse if one exists)
6. Run the script, inspect output, iterate
7. Generate DwC-A to `datasets/{slug}/dwca/`
8. Generate `eml.xml` using `pipeline/eml_writer.py`
9. Generate `summary.md` using `pipeline/summary.py`
10. Update `datasets/{slug}/notes.md` with decisions made this session
11. Commit with a descriptive message: `git add -A && git commit -m "..."`

---

## Git conventions

- Commit after every successful dataset run
- Commit message format: `[dataset-slug] action — brief description`
  Examples:
  - `[benthic-ntnu] init — first clean run from raw Excel`
  - `[fish-nordic-lakes] fix — corrected UTM→WGS84 conversion`
  - `pipeline: add Humboldt Core field mapper`
- Never commit files in `raw/` — these are in `.gitignore`
- Never commit large binary files — zip/DwC-A archives go in `.gitignore` too
  (they are regenerated from source)

---

## Do not

- Modify any file in `raw/` — ever
- Use hardcoded absolute paths
- Leave sampling effort fields silently empty
- Trust GBIF's web representation as ground truth — always use original DwC-A
- Commit sensitive data (personal field notes, unpublished locality data
  for sensitive species)
- Guess at ambiguous taxonomy — flag it and ask

---

## PDF / OCR pipeline

Scanned field forms and PDF reports are handled in `pdf-pipeline/` as a
**separate sub-project** with its own `CLAUDE.md`. Its output lands in
`datasets/{slug}/raw/` and is then processed by this main pipeline.
Do not mix OCR work into this pipeline's scripts.

---

## Publisher information (for EML)

```
organizationName: NTNU University Museum
deliveryPoint: Høgskoleringen 1
city: Trondheim
postalCode: NO-7491
country: NO
IPT instance: https://gbif.vm.ntnu.no
GBIF publisher UUID: a8144f37-5ff7-4137-9400-94b5b2ea4ec4
Default license: CC-BY 4.0 (http://creativecommons.org/licenses/by/4.0/legalcode)
```
