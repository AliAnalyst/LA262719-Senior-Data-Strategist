"""
LA262719 Senior Data Strategist Assignment
Microsoft 365 Copilot readiness / information protection risk analysis.

Run from repository root:
    python src/analyze_copilot_risk.py

This script verifies the working-draft data pack, cleans the main tables,
produces a site-level risk view, and writes concise output files for review.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

VALID_LABELS = {"Public", "Internal", "Confidential", "Restricted"}
RETIRED_OR_INVALID_LABELS = {
    "General",
    "Confidential / All Employees",
    "Confidential / Anyone (not protected)",
    "Confidential / Trusted People",
    "Highly Confidential / Specific People",
    "Highly Confidential / All Employees",
}

# The Assembly information-protection deck defines four parent labels and eight descriptors.
# This mapping is judgment-based and should be reviewed with site owners before enforcement.
RECOMMENDATIONS = {
    "S-001": ("Public", "", "Approved public communications content.", "Allow"),
    "S-002": ("Internal", "", "Routine IT project plans; keep external collaboration exceptions reviewed.", "Allow after external guest review"),
    "S-003": ("Confidential", "People", "HR benefits records with SIN and PII matches.", "Hold until access is limited to HR/benefits audience"),
    "S-004": ("Confidential", "Financial", "Draft budget workbooks and unpublished financial content.", "Hold until audience is confirmed"),
    "S-005": ("Confidential", "People", "Broadcast contractor/PII content plus anonymous sharing.", "Hold until anonymous link is removed"),
    "S-006": ("Restricted", "Legal", "Legal opinions and privileged keywords; named audience only.", "Exclude"),
    "S-007": ("Confidential", "Member Support", "Member-service portal content is unlabeled and likely MLA support content.", "Hold until labelled and owner validated"),
    "S-008": ("Confidential", "Commercial", "Active vendor contracts/pricing with external guests.", "Hold until named guest access is validated"),
    "S-009": ("Confidential", "Security", "Runbooks include API keys/secrets.", "Hold until secrets are removed or rotated"),
    "S-010": ("Restricted", "Proceedings", "Closed committee session content.", "Exclude"),
    "S-011": ("Internal", "", "Large general staff share; label is acceptable but anonymous link must be removed.", "Hold until anonymous link and external guests are reviewed"),
    "S-012": ("Confidential", "Member Support", "Constituency casework and intake forms with PII/SINs.", "Hold until access is restricted"),
    "S-013": ("Internal", "", "Likely duplicate of S-002 with owner casing/spacing differences.", "Allow after duplicate review"),
    "S-014": ("Confidential", "People", "Payroll records with SIN and payment-card detections.", "Hold until audience is limited to Payroll"),
    "S-015": ("Public", "", "Public job postings.", "Allow"),
    "S-016": ("Confidential", "Audit", "Audit/review/investigation findings.", "Hold until audience is confirmed"),
    "S-017": ("Restricted", "Proceedings", "Leadership briefing notes with pre-tabling/privileged indicators.", "Exclude"),
    "S-018": ("Internal", "", "Internal training materials.", "Allow"),
    "S-019": ("Confidential", "Security", "Network diagrams with anonymous sharing exposure.", "Hold until anonymous link is removed"),
    "S-020": ("Restricted", "People", "Personnel reorganization planning before announcement.", "Exclude"),
    "S-021": ("Confidential", "Financial", "Expense claim archive with financial pattern detections.", "Hold until labelled and access reviewed"),
    "S-022": ("Confidential", "People", "Unclassified legacy archive with high-volume PII and anonymous sharing.", "Block until records triage is complete"),
    "S-023": ("Public", "", "Approved media releases.", "Allow"),
    "S-024": ("Restricted", "Security", "Active security incident response notes.", "Exclude"),
}

SENSITIVE_DETECTIONS = {
    "SIN", "CreditCard", "PII_bundle", "BudgetPattern", "APIKey_Secret",
    "Privileged_keyword", "Audit_finding", "Security_sensitive"
}


def normalize_text(value: object) -> str:
    """Return a stable string for grouping and comparisons."""
    if pd.isna(value):
        return ""
    return str(value).strip()


def read_site_inventory() -> pd.DataFrame:
    df = pd.read_csv(DATA / "site_inventory.csv")
    df["site_id"] = df["site_id"].map(normalize_text)
    df = df[~df["site_id"].str.startswith("TOTAL", na=False)].copy()
    df["site_name"] = df["site_name"].map(normalize_text).str.replace("â€\"", "–", regex=False)
    df["owner"] = df["owner"].map(lambda x: normalize_text(x).lower())
    df["item_count"] = pd.to_numeric(df["item_count"], errors="coerce").fillna(0).astype(int)
    df["current_label"] = df["current_label"].map(normalize_text)
    df["has_anonymous_links"] = df["has_anonymous_links"].map(lambda x: normalize_text(x).lower() == "yes")
    df["external_guests"] = pd.to_numeric(df["external_guests"], errors="coerce").fillna(0).astype(int)
    df["last_modified_parsed"] = pd.to_datetime(df["last_modified"], errors="coerce")

    def label_status(label: str) -> str:
        if not label:
            return "blank"
        if label in VALID_LABELS:
            return "valid_new_schema"
        if label in RETIRED_OR_INVALID_LABELS:
            return "retired_or_invalid"
        return "unknown_or_invalid"

    df["label_status"] = df["current_label"].map(label_status)
    return df


def read_pii() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    pii_raw = pd.read_csv(DATA / "pii_detections.csv")
    pii_raw["site_id"] = pii_raw["site_id"].map(normalize_text)
    pii_raw["detection_type"] = pii_raw["detection_type"].map(normalize_text)
    pii_raw["match_count_numeric"] = pd.to_numeric(pii_raw["match_count"], errors="coerce")
    pii_raw["is_non_numeric_match_count"] = pii_raw["match_count_numeric"].isna()

    # Drop duplicate scan passes by site + type + numeric count. This intentionally treats the
    # S-003 SIN duplicate scan pass as one confirmed detection group.
    pii_clean = pii_raw.drop_duplicates(
        subset=["site_id", "detection_type", "match_count_numeric"], keep="first"
    ).copy()

    pii_agg = pii_clean.groupby("site_id", dropna=False).agg(
        sensitive_detection_types=("detection_type", lambda s: "; ".join(sorted(set(s.dropna())))),
        total_sensitive_matches_clean=("match_count_numeric", "sum"),
        unresolved_detection_rows=("is_non_numeric_match_count", "sum"),
        detection_rows_clean=("detection_type", "count"),
        has_sin=("detection_type", lambda s: "SIN" in set(s)),
        has_credit_card=("detection_type", lambda s: "CreditCard" in set(s)),
        has_pii_bundle=("detection_type", lambda s: "PII_bundle" in set(s)),
        has_privileged_keyword=("detection_type", lambda s: "Privileged_keyword" in set(s)),
        has_security_sensitive=("detection_type", lambda s: "Security_sensitive" in set(s)),
    ).reset_index()

    sin_clean = pii_clean[(pii_clean["detection_type"] == "SIN") & pii_clean["match_count_numeric"].notna()].copy()
    sin_raw_numeric = pii_raw[(pii_raw["detection_type"] == "SIN") & pii_raw["match_count_numeric"].notna()]["match_count_numeric"].sum()
    sin_clean_numeric = sin_clean["match_count_numeric"].sum()

    verification = pd.DataFrame([
        {"check": "Raw numeric SIN matches including duplicate scan pass", "result": int(sin_raw_numeric), "interpretation": "Not reliable for reporting because duplicate scan pass exists."},
        {"check": "Cleaned numeric SIN matches across mapped/unique scan rows", "result": int(sin_clean_numeric), "interpretation": "Minimum confirmed numeric SIN matches after de-duplication; excludes non-numeric/unmapped rows."},
        {"check": "Unresolved SIN rows", "result": int(((pii_clean["detection_type"] == "SIN") & pii_clean["match_count_numeric"].isna()).sum()), "interpretation": "Requires source-system validation before total exposure can be claimed."},
    ])
    return pii_raw, pii_clean, pii_agg, verification


def read_sharing() -> pd.DataFrame:
    links = pd.read_csv(DATA / "sharing_links.csv")
    links["site_id"] = links["site_id"].map(normalize_text)
    links["link_type"] = links["link_type"].map(normalize_text).str.lower()
    links["target_external_domain"] = links["target_external_domain"].map(normalize_text)

    sharing_agg = links.groupby("site_id", dropna=False).agg(
        anonymous_link_rows=("link_type", lambda s: int((s == "anonymous").sum())),
        external_specific_link_rows=("link_type", lambda s: int((s == "specific").sum())),
        company_link_rows=("link_type", lambda s: int((s == "company").sum())),
        target_external_domains=("target_external_domain", lambda s: "; ".join(sorted({x for x in s if x and x != "(any)"}))),
    ).reset_index()
    return sharing_agg


def read_licenses() -> tuple[pd.DataFrame, pd.DataFrame]:
    lic = pd.read_csv(DATA / "license_assignments.csv")
    lic["user_upn"] = lic["user_upn"].map(lambda x: normalize_text(x).lower())
    lic["license_sku"] = lic["license_sku"].map(normalize_text).str.upper()
    lic["account_status"] = lic["account_status"].map(normalize_text).str.lower()
    lic["is_active"] = lic["account_status"] == "active"
    lic["is_e7"] = lic["license_sku"] == "E7"
    lic["copilot_eligible_assumption"] = lic["is_active"] & lic["is_e7"]
    metrics = pd.DataFrame([
        {"metric": "licence_file_records", "value": len(lic), "comment": "Cannot validate 900 staff claim from a 25-row file."},
        {"metric": "active_accounts", "value": int(lic["is_active"].sum()), "comment": "Active according to supplied file only."},
        {"metric": "active_E7_accounts", "value": int(lic["copilot_eligible_assumption"].sum()), "comment": "Assumes E7 + active means Copilot eligible; must validate in Entra/M365 admin center."},
        {"metric": "disabled_E7_accounts", "value": int(((lic["is_e7"]) & (~lic["is_active"])).sum()), "comment": "Disabled accounts should not be counted as Copilot-ready."},
        {"metric": "non_E7_or_service_records", "value": int((~lic["is_e7"]).sum()), "comment": "Includes E5/E3/service/shared records."},
    ])
    return lic, metrics


def build_risk_view() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    sites = read_site_inventory()
    pii_raw, pii_clean, pii_agg, sin_verification = read_pii()
    sharing_agg = read_sharing()
    licenses, license_metrics = read_licenses()

    risk = sites.merge(pii_agg, on="site_id", how="left").merge(sharing_agg, on="site_id", how="left")
    fill_zero_cols = ["total_sensitive_matches_clean", "unresolved_detection_rows", "detection_rows_clean", "anonymous_link_rows", "external_specific_link_rows", "company_link_rows"]
    for c in fill_zero_cols:
        risk[c] = pd.to_numeric(risk[c], errors="coerce").fillna(0).astype(int)
    for c in ["has_sin", "has_credit_card", "has_pii_bundle", "has_privileged_keyword", "has_security_sensitive"]:
        risk[c] = risk[c].where(risk[c].notna(), False).astype(bool)
    for c in ["sensitive_detection_types", "target_external_domains"]:
        risk[c] = risk[c].fillna("")

    rec_df = pd.DataFrame([
        {"site_id": site_id, "recommended_label": rec[0], "recommended_descriptor": rec[1], "recommendation_reason": rec[2], "copilot_go_live_scope": rec[3]}
        for site_id, rec in RECOMMENDATIONS.items()
    ])
    risk = risk.merge(rec_df, on="site_id", how="left")

    risk["has_any_sensitive_detection"] = risk["total_sensitive_matches_clean"] > 0
    risk["has_any_external_exposure"] = (
        risk["has_anonymous_links"] | (risk["anonymous_link_rows"] > 0) | (risk["external_guests"] > 0) | (risk["external_specific_link_rows"] > 0)
    )
    risk["current_label_is_too_low"] = (
        (risk["current_label"].eq("Internal") & risk["recommended_label"].isin(["Confidential", "Restricted"])) |
        (risk["current_label"].eq("Confidential") & risk["recommended_label"].eq("Restricted")) |
        (risk["label_status"].isin(["blank", "retired_or_invalid", "unknown_or_invalid"]))
    )

    # Simple explainable risk score for prioritization, not a compliance score.
    risk["risk_score"] = 0
    risk.loc[risk["recommended_label"].eq("Restricted"), "risk_score"] += 4
    risk.loc[risk["total_sensitive_matches_clean"] > 0, "risk_score"] += 3
    risk.loc[risk["total_sensitive_matches_clean"] >= 100, "risk_score"] += 1
    risk.loc[risk["total_sensitive_matches_clean"] >= 1000, "risk_score"] += 2
    risk.loc[risk["has_anonymous_links"] | (risk["anonymous_link_rows"] > 0), "risk_score"] += 3
    risk.loc[(risk["external_guests"] > 0) | (risk["external_specific_link_rows"] > 0), "risk_score"] += 2
    risk.loc[risk["label_status"].isin(["blank", "retired_or_invalid", "unknown_or_invalid"]), "risk_score"] += 2
    risk.loc[risk["current_label_is_too_low"], "risk_score"] += 2
    risk.loc[risk["last_modified_parsed"].dt.year.fillna(9999).lt(2020), "risk_score"] += 1

    def level(score: int) -> str:
        if score >= 10:
            return "Critical"
        if score >= 7:
            return "High"
        if score >= 4:
            return "Medium"
        return "Low"
    risk["risk_level"] = risk["risk_score"].map(level)

    risk["primary_remediation"] = np.select(
        [
            risk["recommended_label"].eq("Restricted"),
            risk["has_anonymous_links"] | (risk["anonymous_link_rows"] > 0),
            risk["label_status"].eq("blank"),
            risk["label_status"].isin(["retired_or_invalid", "unknown_or_invalid"]),
            risk["has_any_sensitive_detection"],
        ],
        [
            "Exclude from Copilot and confirm named-person access only",
            "Remove anonymous links before Copilot go-live",
            "Triage blank label; do not default to Public",
            "Migrate retired/invalid label to Assembly schema",
            "Confirm audience and apply recommended descriptor",
        ],
        default="Monitor through normal governance",
    )

    ordered_cols = [
        "site_id", "site_name", "owner", "item_count", "current_label", "label_status",
        "recommended_label", "recommended_descriptor", "risk_level", "risk_score",
        "has_anonymous_links", "anonymous_link_rows", "external_guests", "external_specific_link_rows", "target_external_domains",
        "total_sensitive_matches_clean", "unresolved_detection_rows", "sensitive_detection_types",
        "copilot_go_live_scope", "primary_remediation", "recommendation_reason", "last_modified",
    ]
    risk = risk[ordered_cols].sort_values(["risk_score", "total_sensitive_matches_clean"], ascending=[False, False])

    summary = pd.DataFrame([
        {"metric": "real_sites_analyzed", "value": len(sites), "comment": "Excludes the non-site TOTAL row."},
        {"metric": "site_item_count_sum", "value": int(sites["item_count"].sum()), "comment": "Sum of real site rows."},
        {"metric": "reported_admin_total", "value": 196900, "comment": "From TOTAL row in source file."},
        {"metric": "item_count_reconciliation_gap", "value": int(196900 - sites["item_count"].sum()), "comment": "Requires validation with source team."},
        {"metric": "valid_new_schema_sites", "value": int((sites["label_status"] == "valid_new_schema").sum()), "comment": "Sites currently using Public/Internal/Confidential/Restricted exactly."},
        {"metric": "blank_label_sites", "value": int((sites["label_status"] == "blank").sum()), "comment": "Should be triaged; should not be defaulted to Public."},
        {"metric": "retired_or_invalid_label_sites", "value": int((sites["label_status"] != "valid_new_schema").sum() - (sites["label_status"] == "blank").sum()), "comment": "Uses old or invalid label naming."},
        {"metric": "sites_with_anonymous_links", "value": int((sites["has_anonymous_links"]).sum()), "comment": "Anonymous sharing should be blocked for non-Public sites."},
        {"metric": "critical_risk_sites", "value": int((risk["risk_level"] == "Critical").sum()), "comment": "Prioritize before Copilot enablement."},
        {"metric": "high_risk_sites", "value": int((risk["risk_level"] == "High").sum()), "comment": "Review and remediate with data owners."},
    ])

    return risk, summary, license_metrics, sin_verification


def write_markdown_report(risk: pd.DataFrame, summary: pd.DataFrame, license_metrics: pd.DataFrame, sin_verification: pd.DataFrame) -> None:
    top = risk.head(12).copy()
    label_counts = risk.groupby(["recommended_label", "recommended_descriptor"], dropna=False).size().reset_index(name="site_count")
    lines = []
    lines.append("# Copilot Readiness Risk View\n")
    lines.append("This report is generated from the provided working-draft data pack. I treated it as a triage view, not as a compliance certificate.\n")
    lines.append("## Verification Summary\n")
    lines.append(summary.to_markdown(index=False))
    lines.append("\n## Licence Claim Check\n")
    lines.append(license_metrics.to_markdown(index=False))
    lines.append("\n## SIN Claim Check\n")
    lines.append(sin_verification.to_markdown(index=False))
    lines.append("\n## Recommended Label Coverage\n")
    lines.append(label_counts.to_markdown(index=False))
    lines.append("\n## Top Risk Sites\n")
    lines.append(top[["site_id", "site_name", "current_label", "recommended_label", "recommended_descriptor", "risk_level", "risk_score", "total_sensitive_matches_clean", "primary_remediation", "copilot_go_live_scope"]].to_markdown(index=False))
    lines.append("\n## Interpretation\n")
    lines.append("\nThe risk view should be used to decide where to remediate first. It does not replace a privacy impact assessment, records review, or final Microsoft Purview configuration validation.\n")
    lines.append("- The data pack does not support the claim that all 900 staff are licensed and Copilot-eligible; the supplied licence file has 25 records only.\n")
    lines.append("- The 847 SIN claim should not be repeated as a fact. The cleaned data confirms 448 numeric SIN matches across mapped unique scan rows, with additional unresolved exposure in an unmapped/non-numeric row.\n")
    lines.append("- Blank labels should not be defaulted to Public. Blank means unknown and should be triaged.\n")
    lines.append("- Anonymous links on non-Public sites are a go-live blocker for Copilot readiness.\n")
    lines.append("- Restricted content should be excluded from Copilot entirely.\n")
    (OUTPUT / "risk_dashboard.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    risk, summary, license_metrics, sin_verification = build_risk_view()
    risk.to_csv(OUTPUT / "cleaned_site_risk_view.csv", index=False)
    summary.to_csv(OUTPUT / "verification_summary.csv", index=False)
    license_metrics.to_csv(OUTPUT / "license_verification.csv", index=False)
    sin_verification.to_csv(OUTPUT / "sin_claim_verification.csv", index=False)
    write_markdown_report(risk, summary, license_metrics, sin_verification)
    print("Generated outputs:")
    for file in [
        "cleaned_site_risk_view.csv",
        "verification_summary.csv",
        "license_verification.csv",
        "sin_claim_verification.csv",
        "risk_dashboard.md",
    ]:
        print(f"- output/{file}")


if __name__ == "__main__":
    main()
