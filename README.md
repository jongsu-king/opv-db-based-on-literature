# OPV-DB Scientific Data Release Package

**English** · [한국어](README.ko.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23682463.svg)](https://doi.org/10.5281/zenodo.23682463)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/jongsu-king/opv-db-based-on-literature)](https://github.com/jongsu-king/opv-db-based-on-literature/releases/latest)

A database of organic photovoltaic (OPV) devices mined from the literature: donor and acceptor, open-circuit voltage, short-circuit current, fill factor, power conversion efficiency and, where reported, the layer stack and processing conditions. It holds 38,849 single-junction device records from 7,873 DOIs in one CSV table, with two stricter subsets marked for modelling.

This package is the publication-facing OPV-DB release intended for Scientific Data review and Zenodo deposition. It is deliberately smaller than the internal working release directory.

![Density map of short-circuit current density against open-circuit voltage with dashed lines of constant efficiency. The densest cells lie near 0.85 V and 26 mA per square centimetre.](docs/images/voc_jsc.png)

*Open-circuit voltage and short-circuit current of the strict performance benchmark. Darker cells hold more records (log scale). Dashed lines show the PCE a device would have at a fill factor of 70%. 85 of 31,360 records lie outside the axes.*

**Contents:** [Relationship to the original OPV-DB](#relationship-to-the-original-opv-db) · [Download](#download) · [A look at the data](#a-look-at-the-data) · [Data files](#included-data-files) · [Columns](#column-dictionary) · [Example queries](#example-queries) · [Validation files](#included-validation-files) · [Limits](#limits) · [Citation](#citation-and-license)

## Relationship to the original OPV-DB

This release is a **derivative work**. It builds on the original OPV-DB by Qiu, Jiangjie (Zenodo, https://doi.org/10.5281/zenodo.20841543, CC BY 4.0) and extends it by merging in an independently literature-mined device-record collection, so the record counts and coverage here differ from the original release. As required by CC BY 4.0, the original is credited above and the changes are stated here.

Changes relative to the original OPV-DB:

- Merged an independently literature-mined OPV device-record collection into the device table.
- Consolidated the three previously separate device tiers into a single `data/opv_devices.csv` carrying `in_strict_performance_benchmark` and `in_strict_molecular_benchmark` tier columns (see below).

Cite both this release and the original OPV-DB when using these data. See `CITATION.cff` for this release and `THIRD_PARTY_ATTRIBUTION.md` for other external resources used during construction.

## Download

The [latest release](https://github.com/jongsu-king/opv-db-based-on-literature/releases/latest) has two ready-made downloads plus `SHA256SUMS.txt`:

| File | Size | Contents |
|---|---:|---|
| `opv-db-<version>-csv.zip` | 3.6 MB | This package: `data/`, `validation/`, `metadata/` (with the frozen checksums), README, data dictionary, licence and citation files |
| `opv-db-<version>-sqlite.zip` | 4.9 MB | The same tables in one SQLite database (`opv_devices`, `materials_reference`, the validation tables and `release_info`), with the documentation |

The tables inside both archives are byte-identical to the files of the release tag and match `metadata/SHA256SUMS.txt`.

**Staying up to date.** [`scripts/update_opv_db.py`](scripts/update_opv_db.py) (Python standard library only, so you can copy it into your project) downloads the newest release, checks it against `SHA256SUMS.txt`, and replaces your local copy, recording the version in `VERSION`:

```bash
python update_opv_db.py                    # CSV package into ./opv-db
python update_opv_db.py --format sqlite    # SQLite database instead
python update_opv_db.py --check            # exit code 10 when a newer release exists
```

```python
from update_opv_db import ensure_latest
folder = ensure_latest("opv-db")           # downloads only when a newer release exists
```

## A look at the data

![Stacked histogram of reported PCE from 0 to 22 percent, split into the strict molecular benchmark, the rest of the strict performance benchmark and the rest of the archive. Records are spread evenly up to 11 percent, dip near 14 percent and rise again between 15 and 19 percent.](docs/images/pce_hist.png)

*Reported PCE of the full archive, split by tier. 156 records have no PCE and are not drawn. The median is 8.65% for the full archive, 9.47% for the strict performance benchmark and 9.26% for the strict molecular benchmark.*

![Three bar charts of field completeness. Voc, Jsc, FF and PCE are present in 96 to 100 percent of records, layers in about 75 to 82 percent, solvent in about 54 percent, annealing temperature in about 24 percent.](docs/images/field_coverage.png)

*Share of records in which a field has a value. The two strict tiers have all four device metrics by definition, and the molecular tier has both SMILES. Processing conditions are missing from many records, so check coverage before you use them as model inputs.*

Both figures and the one at the top are drawn by [`docs/make_figures.py`](docs/make_figures.py), which also prints how many records each one uses:

```bash
pip install pandas numpy matplotlib
python docs/make_figures.py
```

## Included data files

- `data/opv_devices.csv`: single consolidated device table. It contains the publication-facing single-junction OPV device-record archive after excluding physically non-single-cell records and nonstandard module, tandem/subcell, silicon-hybrid, perovskite/lead-halide hybrid, theoretical/computational/device-simulation, photodiode, Schottky, and Voc >2.0 V and PCE-recomputation error >50% rows. The two recommended modelling benchmarks are marked in-place by the boolean columns `in_strict_performance_benchmark` and `in_strict_molecular_benchmark` rather than shipped as separate files.
- `data/materials_reference.csv`: 4,548 supporting material labels with SMILES, aliases, classes, and available HOMO and LUMO annotations.

### Selecting a tier

The three published layers are nested subsets of the same records (molecular ⊂ performance ⊂ full) with identical field values, so each is recovered by filtering the consolidated table:

| Layer | Filter | Records | What it requires |
|---|---|---:|---|
| Full archive | no filter | 38,849 | the exclusions listed above |
| Strict performance benchmark | `in_strict_performance_benchmark == true` | 31,360 | DOI, donor and acceptor labels, all four metrics, physical-range checks, no exact duplicates, and PCE within 2% of `voc * jsc * ff / 100` |
| Strict molecular benchmark | `in_strict_molecular_benchmark == true` | 21,720 | the above, and both donor and acceptor SMILES |

```python
import pandas as pd

devices = pd.read_csv("data/opv_devices.csv", low_memory=False)
performance = devices[devices["in_strict_performance_benchmark"]]
molecular = devices[devices["in_strict_molecular_benchmark"]]
```

The complete rules are in [`validation/opv_quality_tier_rules.json`](validation/opv_quality_tier_rules.json).

## Column dictionary

The main columns of `data/opv_devices.csv`. The full list, including `materials_reference.csv`, is in [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md).

| Column | Meaning |
|---|---|
| `id` | device-record identifier |
| `doi`, `doi_norm` | source DOI and its normalized form |
| `donor`, `acceptor` | donor and acceptor labels as extracted |
| `donor_canonical`, `acceptor_canonical` | normalized material labels |
| `donor_smiles`, `acceptor_smiles` | molecular strings, when mapped |
| `voc` | open-circuit voltage (V) |
| `jsc` | short-circuit current density (mA cm⁻²) |
| `ff` | fill factor (%) |
| `pce` | reported power conversion efficiency (%) |
| `pce_recomputed` | `voc * jsc * ff / 100`, blank when a value is missing |
| `pce_relative_error_percent` | difference between reported and recomputed PCE |
| `device_structure`, `device_type` | layer stack and architecture |
| `etl`, `htl` (and `_canonical`) | electron and hole transport layers |
| `solvent`, `annealing_temp`, `active_layer_thickness` | processing conditions, when reported |
| `homo_d`, `lumo_d`, `homo_a`, `lumo_a` | energy levels from the material reference, not measured on the device |
| `in_strict_performance_benchmark` | `true` in the strict performance tier |
| `in_strict_molecular_benchmark` | `true` in the strict molecular tier |

## Example queries

The most frequent donor and acceptor pairs, from the SQLite file:

```sql
SELECT donor_canonical, acceptor_canonical,
       count(*) AS n, round(avg(pce), 2) AS mean_pce, round(max(pce), 2) AS max_pce
FROM opv_devices
WHERE in_strict_molecular_benchmark = 'true'
GROUP BY donor_canonical, acceptor_canonical
ORDER BY n DESC LIMIT 8;
```

```text
donor_canonical  acceptor_canonical   n    mean_pce  max_pce
---------------  ------------------  ----  --------  -------
PM6              Y6                  2580     14.23    20.28
PM6              L8-BO               1231     17.09    20.52
P3HT             PCBM                 950      2.80    10.02
PM6              BTP-eC9              944     16.18    20.40
PTB7-Th          PC71BM               628      7.96    12.50
D18              L8-BO                507     18.19    20.94
PBDB-T           ITIC                 486      9.00    21.83
PTB7             PC71BM               417      6.25    16.38
```

Summary statistics with pandas:

```python
import pandas as pd

df = pd.read_csv("data/opv_devices.csv", low_memory=False)
perf = df[df["in_strict_performance_benchmark"]]
print(perf[["voc", "jsc", "ff", "pce"]].describe().round(2))
```

```text
            voc       jsc        ff       pce
count  31360.00  31360.00  31360.00  31360.00
mean       0.83     17.10     62.57      9.72
std        0.13      7.73     12.88      5.72
min        0.00      0.00      3.90      0.00
25%        0.78     10.64     54.60      4.58
50%        0.85     17.42     65.25      9.47
75%        0.90     24.73     72.90     15.12
max        1.97     44.32     88.52     21.83
```

## Included validation files

- `validation/opv_quality_tier_rules.json`
- `validation/opv_quality_tier_summary.csv`
- `validation/opv_quality_tier_field_coverage.csv`
- `validation/opv_pce_consistency_records.csv`

In `opv_quality_tier_summary.csv`, `all_four_metrics_records` is the raw count of records where PCE, Voc, Jsc, and FF are all non-empty. The separate `pce_consistency_checkable_records` column counts records with all four metrics plus retained `pce_recomputed` and retained `pce_relative_error_percent`.

## Limits

- **The strict tiers check consistency, not truth.** They test that the four metrics agree with each other and lie in physical ranges. A value copied wrongly from a paper can still pass. The highest PBDB-T:ITIC records, for example, report a PCE of 21.8% at a Voc of 1.54 V, while the mean for that pair is 9.0%. Check extreme values against the cited paper.
- **Records are not independent.** One paper often contributes many devices, so split training and test sets by DOI.
- **Processing conditions are sparse**, as the coverage figure shows.
- **Row-level third-party provenance is not given.** See [`THIRD_PARTY_ATTRIBUTION.md`](THIRD_PARTY_ATTRIBUTION.md).

## Code availability

Custom code used for manuscript figure generation and release checks should be archived separately through the manuscript Code Availability statement. This data deposition package intentionally contains only data, validation summaries, metadata, attribution, and checksums. The repository also holds the script that draws the README figures and the scripts that build and update the downloads.

See `metadata/release_manifest.json` and `metadata/SHA256SUMS.txt` for the exact file list and checksums of the data release. Documentation edited after the release, such as this README, no longer matches its frozen checksum; the data files do.

## Citation and license

Cite this release from [`CITATION.cff`](CITATION.cff) (GitHub shows a "Cite this repository" button) **and the original OPV-DB** by Qiu, Jiangjie (https://doi.org/10.5281/zenodo.20841543). The DOI [10.5281/zenodo.23682463](https://doi.org/10.5281/zenodo.23682463) always leads to the latest archived version.

The data are licensed under **CC BY 4.0**, see [LICENSE](LICENSE). Report wrong records or other problems in [Issues](https://github.com/jongsu-king/opv-db-based-on-literature/issues), with the `id` and DOI.
