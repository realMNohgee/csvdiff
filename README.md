# csvdiff 🔀
![CI](https://github.com/realMNohgee/csvdiff/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Diff two CSV files — find added, removed, and changed rows.** Zero dependencies, pure Python stdlib.

> Part of the **Trust & Reliability Layer for Agentic AI**

## Why it exists

CSV is everywhere — exports, data pipelines, test fixtures, agent outputs. But diffing CSVs with `diff` gives line-level noise. csvdiff understands rows and columns: it tells you **which rows were added, removed, or changed**, and exactly which cells differ.

For agentic AI: compare structured outputs across runs, validate data transformations, audit batch processing results.

## One tool, many domains

| Domain | What csvdiff does |
|---|---|
| **Data Engineering** | Compare ETL outputs, validate pipeline changes |
| **QA / Testing** | Diff test fixtures, catch regressions in tabular data |
| **Finance** | Compare trade logs, reconciliation reports |
| **Agentic AI** | Diff structured agent outputs across runs |
| **DevOps** | Compare CSV configs, audit data migrations |

## Install

```bash
git clone git@github.com:realMNohgee/csvdiff.git
cd csvdiff
python3 csvdiff.py --help
```

## Quick start

```bash
# Compare two CSVs (matches by first column as key)
python3 csvdiff.py compare old.csv new.csv

# Specify a key column
python3 csvdiff.py compare old.csv new.csv --key id

# Get stats on a CSV
python3 csvdiff.py stats data.csv

# Machine-readable output
python3 csvdiff.py compare old.csv new.csv --format json
```

## License

MIT — see [LICENSE](LICENSE).

---
🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
