"""
Exploratory Pilot Audit of OpenAlex Global Health Funding Metadata
Author: Randy Asiamah, O.D. (University of Cape Coast, Ghana)
ORCID: 0009-0006-9200-4122

Purpose:
  1. Profile OpenAlex /awards ingestion provenances.
  2. Prototype the Metadata Completeness Index (MCI) across provenances.
  3. Compare ROR and role-linkage equity between African and top global funders.
  4. Quantify Tier 1 (Core Health) vs. Tier 2 (Convergence Health) funded works (2015–2026).
  5. Export concrete metadata edge cases + a ready-to-paste Markdown summary for GitHub README.md.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://api.openalex.org"
API_KEY = os.getenv("OPENALEX_API_KEY", "").strip()
MAILTO = "randyasiamah@gmail.com"
OUT_DIR = Path("outputs")
OUT_DIR.mkdir(exist_ok=True)

AFRICA_ISO2 = {
    "DZ", "AO", "BJ", "BW", "BF", "BI", "CV", "CM", "CF", "TD", "KM", "CG",
    "CD", "CI", "DJ", "EG", "GQ", "ER", "SZ", "ET", "GA", "GM", "GH", "GN",
    "GW", "KE", "LS", "LR", "LY", "MG", "MW", "ML", "MR", "MU", "MA", "MZ",
    "NA", "NE", "NG", "RW", "ST", "SN", "SC", "SL", "SO", "ZA", "SS", "SD",
    "TZ", "TG", "TN", "UG", "ZM", "ZW",
}


def build_session() -> requests.Session:
    """Create a resilient HTTP session with automatic backoff for 429/5xx responses."""
    session = requests.Session()
    retries = Retry(
        total=4,
        backoff_factor=0.8,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    session.mount("https://", HTTPAdapter(max_retries=retries))
    session.headers.update(
        {"User-Agent": f"OpenAlexHealthFundingPilot/0.2 (mailto:{MAILTO})"}
    )
    return session


SESSION = build_session()


def get_openalex(endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Polite wrapper for OpenAlex REST API requests."""
    query = dict(params or {})
    if API_KEY:
        query["api_key"] = API_KEY
    url = f"{BASE_URL}/{endpoint.lstrip('/')}"
    resp = SESSION.get(url, params=query, timeout=30)
    resp.raise_for_status()
    time.sleep(0.12)
    return resp.json()


def audit_award_provenance() -> pd.DataFrame:
    """1. Profile how OpenAlex awards distribute across ingestion provenances."""
    data = get_openalex("awards", {"group_by": "provenance", "per_page": 200})
    df = pd.DataFrame(data.get("group_by", []))
    if not df.empty:
        df["share_pct"] = (df["count"] / df["count"].sum() * 100).round(2)
        df = df.sort_values("count", ascending=False).reset_index(drop=True)
        df.to_csv(OUT_DIR / "provenance_breakdown.csv", index=False)
    return df


def audit_award_metadata_completeness(
    sample_size: int = 200, seed: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """2. Prototype Metadata Completeness Index (MCI) on a random sample of awards."""
    data = get_openalex(
        "awards",
        {"sample": sample_size, "seed": seed, "per_page": min(sample_size, 200)},
    )
    records = []
    for a in data.get("results", []):
        lead_pi = a.get("lead_investigator") or {}
        insts = a.get("institution_awarded") or []
        if isinstance(insts, dict):
            insts = [insts]
        has_inst_ror = any(bool(i.get("ror")) for i in insts if isinstance(i, dict))
        has_inst_country = any(
            bool(i.get("country_code")) for i in insts if isinstance(i, dict)
        )
        records.append(
            {
                "award_id": a.get("id"),
                "provenance": a.get("provenance") or "unknown",
                "has_funder_id": bool((a.get("funder") or {}).get("id")),
                "has_funder_award_id": bool(a.get("funder_award_id")),
                "has_amounts": bool(a.get("amounts_by_year") or a.get("amount")),
                "has_start_date": bool(a.get("start_date")),
                "has_doi": bool(a.get("doi")),
                "has_pi_orcid": bool(lead_pi.get("orcid")),
                "has_institution_ror": has_inst_ror,
                "has_institution_country": has_inst_country,
            }
        )

    raw_df = pd.DataFrame(records)
    if raw_df.empty:
        return raw_df, raw_df

    bool_cols = [c for c in raw_df.columns if c.startswith("has_")]
    summary = (
        raw_df.groupby("provenance", dropna=False)[bool_cols]
        .mean()
        .mul(100)
        .round(1)
        .assign(sample_n=raw_df.groupby("provenance", dropna=False).size())
        .sort_values("sample_n", ascending=False)
        .reset_index()
    )
    summary.to_csv(OUT_DIR / "award_completeness_sample.csv", index=False)
    return summary, raw_df


def audit_funder_ror_equity(per_page: int = 200) -> tuple[pd.DataFrame, pd.DataFrame]:
    """3. Compare ROR & role-linkage rates between African and top global funders,
    and extract concrete African funder edge cases (high works, missing ROR or 0 awards)."""
    africa_filter = "|".join(sorted(AFRICA_ISO2))
    subsets = {
        "African_Funders_Top200": {
            "filter": f"country_code:{africa_filter}",
            "sort": "works_count:desc",
            "per_page": per_page,
        },
        "Global_Funders_Top200": {
            "sort": "works_count:desc",
            "per_page": per_page,
        },
    }

    rows = []
    edge_cases = []
    for label, params in subsets.items():
        data = get_openalex("funders", params)
        results = data.get("results", [])
        n = len(results)
        if n == 0:
            continue

        has_ror = sum(bool((f.get("ids") or {}).get("ror")) for f in results)
        has_crossref = sum(bool((f.get("ids") or {}).get("crossref")) for f in results)
        has_multi_role = sum(len(f.get("roles") or []) > 1 for f in results)
        zero_awards = sum((f.get("awards_count") or 0) == 0 for f in results)

        rows.append(
            {
                "cohort": label,
                "total_indexed": data.get("meta", {}).get("count"),
                "audited_n": n,
                "pct_with_ror": round(has_ror / n * 100, 1),
                "pct_with_crossref_id": round(has_crossref / n * 100, 1),
                "pct_with_linked_roles": round(has_multi_role / n * 100, 1),
                "pct_zero_awards": round(zero_awards / n * 100, 1),
            }
        )

        if label == "African_Funders_Top200":
            for f in results:
                ror = (f.get("ids") or {}).get("ror")
                awards_cnt = f.get("awards_count") or 0
                works_cnt = f.get("works_count") or 0
                if works_cnt >= 50 and (not ror or awards_cnt == 0):
                    edge_cases.append(
                        {
                            "funder_id": f.get("id"),
                            "display_name": f.get("display_name"),
                            "country_code": f.get("country_code"),
                            "works_count": works_cnt,
                            "awards_count": awards_cnt,
                            "has_ror": bool(ror),
                        }
                    )

    summary_df = pd.DataFrame(rows)
    edge_df = pd.DataFrame(edge_cases).head(15)
    summary_df.to_csv(OUT_DIR / "funder_ror_equity_audit.csv", index=False)
    edge_df.to_csv(OUT_DIR / "african_funder_edge_cases.csv", index=False)
    return summary_df, edge_df


def audit_cross_disciplinary_health_works() -> pd.DataFrame:
    """4. Quantify Tier 1 (Core Health) vs. Tier 2 (Convergence Health) awards directly."""
    candidates = [
        ("awards", "topics.domain.id:4", "primary_topic.domain.id"),
        ("awards", "topics.domain.id:https://openalex.org/domains/4", "primary_topic.domain.id"),
        ("works", "publication_year:2015-2026,topics.domain.id:4", "primary_topic.domain.id"),
    ]
    data = {}
    used_endpoint = ""
    for endpoint, flt, grp in candidates:
        try:
            data = get_openalex(endpoint, {"filter": flt, "group_by": grp})
            used_endpoint = endpoint
            break
        except requests.HTTPError as exc:
            print(f"Skipping {endpoint} ({flt}): {exc.response.text[:160]}")

    df = pd.DataFrame(data.get("group_by", []))
    if not df.empty:
        df["source_endpoint"] = used_endpoint
        df["tier"] = df["key"].apply(
            lambda k: "Tier 1 (Core Health)"
            if str(k).rstrip("/").endswith("/4") or str(k) == "4"
            else "Tier 2 (Convergence Health)"
        )
        df["share_pct"] = (df["count"] / df["count"].sum() * 100).round(2)
        df = df.sort_values("count", ascending=False).reset_index(drop=True)
        df.to_csv(OUT_DIR / "cross_disciplinary_health_works.csv", index=False)
    return df


def write_markdown_summary(
    prov_df: pd.DataFrame,
    mci_df: pd.DataFrame,
    ror_df: pd.DataFrame,
    edge_df: pd.DataFrame,
    tier_df: pd.DataFrame,
) -> None:
    """5. Export a clean Markdown summary ready to paste into GitHub README.md."""
    md_parts = [
        "# OpenAlex Global Health Funding Metadata — Exploratory Pilot Audit\n",
        "**Author:** Randy Asiamah, O.D. (PhD Candidate, University of Cape Coast, Ghana)  \n",
        "**ORCID:** 0009-0006-9200-4122\n",
        "## 1. Award Ingestion Provenance Breakdown (Top 10)\n",
        prov_df.head(10).to_markdown(index=False) if not prov_df.empty else "_No data_",
        "\n\n## 2. Sample Metadata Completeness Index (MCI, %) by Provenance\n",
        mci_df.to_markdown(index=False) if not mci_df.empty else "_No data_",
        "\n\n## 3. Funder ROR & Role-Linkage Equity Audit (African vs. Global Top 200)\n",
        ror_df.to_markdown(index=False) if not ror_df.empty else "_No data_",
        "\n\n## 4. Notable African Funder Metadata Edge Cases (Works >= 50, Missing ROR or 0 Awards)\n",
        edge_df.head(10).to_markdown(index=False) if not edge_df.empty else "_No edge cases flagged_",
        "\n\n## 5. Funded Health-Touching Works (2015–2026) by Primary Domain\n",
        tier_df.to_markdown(index=False) if not tier_df.empty else "_No data_",
        "\n",
    ]
    (OUT_DIR / "PILOT_SUMMARY.md").write_text("\n".join(md_parts), encoding="utf-8")


if __name__ == "__main__":
    print("Running OpenAlex Global Health Funding Exploratory Pilot Audit...\n")
    prov = audit_award_provenance()
    mci, _ = audit_award_metadata_completeness(sample_size=200, seed=42)
    ror, edges = audit_funder_ror_equity(per_page=200)
    tiers = audit_cross_disciplinary_health_works()
    write_markdown_summary(prov, mci, ror, edges, tiers)

    print("Done! Exported CSVs and GitHub-ready summary to:")
    print(f"  -> {OUT_DIR.resolve() / 'PILOT_SUMMARY.md'}")
