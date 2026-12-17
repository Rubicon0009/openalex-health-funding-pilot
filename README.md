# OpenAlex Global Health Funding Metadata: Exploratory Pilot Audit

**Author:** Randy Asiamah, O.D. (PhD Candidate: Clinical Optometry), University of Cape Coast (UCC), Ghana  
**ORCID:** [0009-0006-9200-4122](https://orcid.org/0009-0006-9200-4122)  
**Purpose:** Pre-proposal technical prototype for the [OpenAlex Call for Proposals: Global Landscape Analysis of Health Research Funding](https://blog.openalex.org/call-for-proposals-health-research-funding-landscape/) (audited live via the OpenAlex REST API on 17 December 2026).

---

## Preliminary Metadata Edge Cases Observed

Running a lightweight live probe across OpenAlex's `/awards` and `/funders` endpoints identified five patterns that directly inform the proposed landscape framework and data-quality partnership:

1. **Over Half of Indexed Awards Are Paper-Derived, With 0% Financial & Institutional Metadata:** Across ~15.56M awards, just three work-derived provenances (`crossref_work_funders` 43.07%, `europepmc_work_funders` 5.71%, and `crossref_work.grants` 1.75%) account for **50.53% (7.86M records)**. In a random 200-award sample, **99 of 200 awards (49.5%)** came from work-derived provenances and had **0% completeness** for monetary amounts, start dates, grant DOIs, PI ORCIDs, and awarded-institution ROR/country codes. Naive dollar totals across OpenAlex awards would therefore systematically undercount funders reliant on publication acknowledgments.
2. **Rich Federal Registries Still Miss Institutional ROR & Country Links:** Even among direct funder registries with 100% monetary and date completeness, all sampled awards from `usaspending` (`n=4`), `hrsa_data_warehouse` (`n=3`), `usaspending_subaward` (`n=1`), and `usaspending_usda` (`n=1`) showed **0% awarded-institution ROR and 0% institution country**, while `nih_exporter` (`n=9`) populated monetary amounts for only **55.6%** of sampled records. Across the entire 200-award sample, PI ORCID coverage stood at just **1.0% (2/200)**.
3. **Continental Representation Gap vs. Top-Funder PID Quality:** Only **596 of 39,589 indexed OpenAlex funders (1.51%)** carry an African country code, and zero African national funder registries appear among top award provenances. Notably, among the *top 200 indexed* African funders, ROR linkage is actually strong (**95%** vs. **90%** globally), showing that structural visibility gaps are driven less by top-tier ROR coverage and more by **funder-registry ingestion gaps** and **specific high-output edge cases**.
4. **Flagship African Funders With Missing RORs, Fragmented Sub-Units, or Zero Linked Awards:**
   - *Missing ROR on major national/university funders:* **Department of Science and Innovation, South Africa** (`F4320317010`, 2,115 works, 229 awards), **Alexandria University** (`F4320326056`, 4,595 works, 23 awards), **Nelson Mandela University** (`F4320328240`, 2,449 works, 10 awards), and **Covenant University Centre for Research, Innovation and Discovery** (`F4320335893`, 1,576 works, 8 awards) all lack ROR links.
   - *Flat sub-agency fragmentation:* **Division of Research Capacity Development** (`F4320336389`, ZA, 1,160 works) appears as a standalone funder without parent-agency roll-up.
   - *Works-to-awards disconnect:* **South Valley University** (`F4320331543`, EG, 819 funded works) and **Aswan University** (`F4320331544`, EG, 546 funded works) both have valid ROR IDs yet record **0 awards**.
5. **Empirical Confirmation of Two-Tier Health Scope:** Querying `/awards` directly (`topics.domain.id:4`) yields **2,176,065 health-touching awards** with a primary domain assigned: **64.58% (1,405,194)** sit inside Health Sciences (*Tier 1: Core Health*), while **35.42% (770,871)** have primary domains in Life Sciences (21.67%), Social Sciences (8.36%), or Physical Sciences (5.40%) (*Tier 2: Convergence Health*), closely matching OpenAlex's published 35% cross-disciplinary benchmark.

---

## Pilot Audit Outputs

### 1. Award Ingestion Provenance Breakdown (Top 10)

| Provenance (`key`) | Awards Count | Share (%) |
|:---|---:|---:|
| `crossref_work_funders` | 6,701,701 | 43.07 |
| `kaken` | 1,120,252 | 7.20 |
| `nih_exporter` | 992,097 | 6.38 |
| `europepmc_work_funders` | 888,319 | 5.71 |
| `nsf_award_search` | 651,234 | 4.19 |
| `nserc_open_data` | 366,028 | 2.35 |
| `erasmus_plus` | 326,752 | 2.10 |
| `crossref_work.grants` | 272,216 | 1.75 |
| `nsfc_kd` | 230,869 | 1.48 |
| `usaspending` | 206,839 | 1.33 |

### 2. Sample Metadata Completeness Index (MCI, %) by Provenance (`n = 200`, `seed = 42`, Top Provenances)

| Provenance | Funder ID | Award ID | Amounts | Start Date | Grant DOI | PI ORCID | Inst. ROR | Inst. Country | Sample `n` |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `crossref_work_funders` | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 77 |
| `europepmc_work_funders` | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 14 |
| `kaken` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 13 |
| `nih_exporter` | 100.0 | 100.0 | 55.6 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 9 |
| `nsf_award_search` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 85.7 | 85.7 | 7 |
| `crossref_work.grants` | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 6 |
| `nserc_open_data` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 80.0 | 80.0 | 5 |
| `erasmus_plus` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 60.0 | 60.0 | 5 |
| `nsfc_kd` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 4 |
| `usaspending` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 4 |
| `cordis` | 100.0 | 100.0 | 100.0 | 100.0 | 33.3 | 0.0 | 100.0 | 100.0 | 3 |
| `fapesp_bv` | 100.0 | 100.0 | 0.0 | 100.0 | 0.0 | 0.0 | 66.7 | 66.7 | 3 |
| `hrsa_data_warehouse` | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3 |

*(Full 46-provenance breakdown available in [`outputs/award_completeness_sample.csv`](outputs/award_completeness_sample.csv).)*

### 3. Funder ROR & Role-Linkage Equity Audit (African vs. Global Top 200)

| Cohort | Total Indexed | Audited `n` | With ROR (%) | With Crossref ID (%) | Multi-Role Linked (%) | Zero Awards (%) |
|:---|---:|---:|---:|---:|---:|---:|
| African Funders (Top 200) | 596 | 200 | 95.0 | 100.0 | 94.0 | 1.5 |
| Global Funders (Top 200) | 39,589 | 200 | 90.0 | 100.0 | 90.0 | 0.0 |

### 4. Notable African Funder Metadata Edge Cases (`works_count >= 50`, Missing ROR or 0 Awards)

| OpenAlex Funder ID | Display Name | Country | Works | Awards | Has ROR |
|:---|:---|:---|---:|---:|:---:|
| [F4320326056](https://openalex.org/F4320326056) | Alexandria University | EG | 4,595 | 23 | False |
| [F4320328240](https://openalex.org/F4320328240) | Nelson Mandela University | ZA | 2,449 | 10 | False |
| [F4320317010](https://openalex.org/F4320317010) | Department of Science and Innovation, South Africa | ZA | 2,115 | 229 | False |
| [F4320335893](https://openalex.org/F4320335893) | Covenant University Centre for Research, Innovation and Discovery | NG | 1,576 | 8 | False |
| [F4320336389](https://openalex.org/F4320336389) | Division of Research Capacity Development | ZA | 1,160 | 20 | False |
| [F4320331543](https://openalex.org/F4320331543) | South Valley University | EG | 819 | 0 | True |
| [F4320331622](https://openalex.org/F4320331622) | Department of Forestry, Fisheries and the Environment | ZA | 792 | 6 | False |
| [F4320336534](https://openalex.org/F4320336534) | CSIR National Laser Centre | ZA | 705 | 26 | False |
| [F4320320694](https://openalex.org/F4320320694) | South Africa Netherlands research Programme on Alternatives in Development | ZA | 640 | 19 | False |
| [F4320331544](https://openalex.org/F4320331544) | Aswan University | EG | 546 | 0 | True |

### 5. Health-Touching Awards by Primary Domain (`/awards`)

| Primary Domain | Awards Count | Inclusion Tier | Share (%) |
|:---|---:|:---|---:|
| Health Sciences (`domains/4`) | 1,405,194 | Tier 1 (Core Health) | 64.58 |
| Life Sciences (`domains/1`) | 471,623 | Tier 2 (Convergence Health) | 21.67 |
| Social Sciences (`domains/2`) | 181,847 | Tier 2 (Convergence Health) | 8.36 |
| Physical Sciences (`domains/3`) | 117,401 | Tier 2 (Convergence Health) | 5.40 |
| **Total (with primary domain)** | **2,176,065** | **Tier 1: 64.58% / Tier 2: 35.42%** | **100.00** |

---

## Reproducing Locally

```bash
pip install -r requirements.txt
python audit_openalex_funding.py
```

Set `OPENALEX_API_KEY` as an environment variable if you wish to run expanded samples at higher rate limits. All code and derived CSV outputs are released under the MIT License.
