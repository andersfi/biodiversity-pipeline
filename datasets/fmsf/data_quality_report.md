# FMSF Data Quality Report

## Run info

| Field | Value |
|-------|-------|
| Run timestamp | 20260531_224511 |
| Raw Innsjøen rows loaded | 243 |
| Raw Fangsten rows loaded | 290 |
| Rows deleted | 23 |
| Rows with interpretations | 10 |
| Rows flagged for review | 145 |

## Summary statistics

| File | Rows |
|------|------|
| event.csv | 274 (12 report-level, 262 gear-level) |
| occurrence.csv | 267 |
| humboldt.csv | 262 |
| emof.csv | 501 |

**Coordinates resolved:** 258 / 262 gear-level events

**Species recorded (8):**

| Vernacular name | Scientific name | Total individuals |
|-----------------|-----------------|-------------------|
| Aure | Salmo trutta | 10438 |
| Røye | Salvelinus alpinus | 281 |
| Ørekyte | Phoxinus phoxinus | 91 |
| Sjøaure | Salmo trutta | 12 |
| Laks | Salmo salar | 7 |
| Regnbueaure | Oncorhynchus mykiss | 3 |
|  |  | 2 |
| Skrubbe | Platichthys flesus | 1 |

## Rows deleted

| row_id | original_value | reason |
|--------|----------------|--------|
| Fangsten: rows with missing Ugedalnr | 1 rows | Ugedalnr missing — cannot link to any survey unit |
| Ugedalnr=RSF-160; Referanse=? | Innsjø=0; Redsk=nan | Innsjø='0' is a placeholder row with no valid survey data |
| Ugedalnr=RSF-161; Referanse=? | Innsjø=0; Redsk=nan | Innsjø='0' is a placeholder row with no valid survey data |
| Ugedalnr=RSF-162; Referanse=? | Innsjø=0; Redsk=nan | Innsjø='0' is a placeholder row with no valid survey data |
| Ugedalnr=RSF-163; Referanse=? | Innsjø=0; Redsk=nan | Innsjø='0' is a placeholder row with no valid survey data |
| Ugedalnr=RSF-164; Referanse=? | Innsjø=0; Redsk=nan | Innsjø='0' is a placeholder row with no valid survey data |
| Ugedalnr=RSF-165; Referanse=? | Innsjø=0; Redsk=nan | Innsjø='0' is a placeholder row with no valid survey data |
| Ugedalnr=RSF-008; Redsk=nan | Art_form=blank; Fangst_n=blank | No species name and no catch count — row has no data content |
| Ugedalnr=RSF-010; Redsk=nan | Art_form=blank; Fangst_n=blank | No species name and no catch count — row has no data content |
| Ugedalnr=RSF-130; Redsk=nan | Art_form=blank; Fangst_n=blank | No species name and no catch count — row has no data content |
| Ugedalnr=RSF-131; Redsk=2.0 | Art_form=blank; Fangst_n=blank | No species name and no catch count — row has no data content |
| Ugedalnr=RSF-142; Redsk=2.0 | Art_form=blank; Fangst_n=blank | No species name and no catch count — row has no data content |
| eventID=RSF-060-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-068-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-083-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-086-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-090-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-091-2 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-093-2 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-105-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-111-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-159-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |
| eventID=RSF-226-1 | Art_form=blank; Fangst_n=0.0 | Zero-catch row with no species — valid sampling event but not recorded as an occurrence |

## Rows with interpretations / assumptions

| row_id | field | original_value | interpreted_as | reason |
|--------|-------|----------------|----------------|--------|
| Fylke_fr='S-F' | stateProvince | S-F | Sogn og Fjordane | Abbreviated county code expanded to full historical Norwegian county name |
| Fylke_fr='S-F/Opp' | stateProvince | S-F/Opp | Sogn og Fjordane / Oppland | Abbreviated county code expanded to full historical Norwegian county name |
| Fylke_fr='S-F/M-R' | stateProvince | S-F/M-R | Sogn og Fjordane / Møre og Romsdal | Abbreviated county code expanded to full historical Norwegian county name |
| species:'Aure' (249 rows) | scientificName | Aure | Salmo trutta | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |
| species:'Laks' (2 rows) | scientificName | Laks | Salmo salar | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |
| species:'Regnbueaure' (1 rows) | scientificName | Regnbueaure | Oncorhynchus mykiss | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |
| species:'Røye' (10 rows) | scientificName | Røye | Salvelinus alpinus | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |
| species:'Sjøaure' (2 rows) | scientificName | Sjøaure | Salmo trutta | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |
| species:'Skrubbe' (1 rows) | scientificName | Skrubbe | Platichthys flesus | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |
| species:'Ørekyte' (1 rows) | scientificName | Ørekyte | Phoxinus phoxinus | Norwegian vernacular name translated to scientific name via VERNACULAR_TO_SCIENTIFIC lookup table |

## Flagged for manual review

| row_id | issue | suggested_action |
|--------|-------|------------------|
| Ugedalnr=RSF-024; lake='Kaldavatn' | vatn_lnr=15504 not found in NVE Innsjødatabase (stale ID, deregistered lake, or watercourse) | Verify lake identity; update vatn_lnr or enter coordinates manually |
| Ugedalnr=RSF-125; lake='Nedre Storebotnvatnet' | vatn_lnr=23135 not found in NVE Innsjødatabase (stale ID, deregistered lake, or watercourse) | Verify lake identity; update vatn_lnr or enter coordinates manually |
| Ugedalnr=RSF-130; lake='Lærdalelva' | No vatn_lnr recorded and NVE name match failed for 'Lærdalelva' | Locate lake manually and add vatn_lnr or coordinates to source data |
| Ugedalnr=RSF-154; lake='Oslandsvatnet/Stongsvatnet' | vatn_lnr=1740 not found in NVE Innsjødatabase (stale ID, deregistered lake, or watercourse) | Verify lake identity; update vatn_lnr or enter coordinates manually |
| eventID=RSF-001-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-002-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-003-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-004-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-005-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-006-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-007-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-012-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-014-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-015-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-016-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-017-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-018-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-019-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-020-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-021-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-022-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-023-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-024-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-025-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-026-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-027-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-028-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-029-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-030-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-031-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-032-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-033-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-041-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-043-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-044-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-045-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-046-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-047-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-048-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-049-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-050-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-052-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-053-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-054-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-055-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-056-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-057-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-058-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-059-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-061-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-062-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-063-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-064-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-066-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-067-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-069-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-070-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-071-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-072-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-073-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-074-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-075-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-076-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-076-2; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-077-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-078-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-084-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-084-2; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-091-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-092-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-093-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-094-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-095-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-096-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-101-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-112-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-117-2 | Unidentified catch: 2 individuals with no species name | Review original field forms for species identification |
| eventID=RSF-120-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-131-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-132-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-134-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-135-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-136-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-138-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-140-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-141-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-142-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-144-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-145-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-146-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-147-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-148-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-164-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-165-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-167-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-168-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-169-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-170-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-171-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-172-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-172-2; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-174-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-175-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-176-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-177-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-178-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-178-2; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-181-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-183-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-184-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-186-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-187-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-188-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-190-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-191-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-192-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-193-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-194-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-195-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-196-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-197-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-198-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-199-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-200-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-201-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-202-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-203-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-203-2; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-204-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-205-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-206-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-207-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-210-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-212-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-213-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-214-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-215-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-217-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-218-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-220-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-221-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-239-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-240-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-241-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
| eventID=RSF-243-1; species='Aure' | Stocking recorded for this lake (Utsett_typ=1); caught fish may include introduced individuals | Consider adding establishmentMeans='introduced' if stocked species cannot be distinguished from wild fish |
