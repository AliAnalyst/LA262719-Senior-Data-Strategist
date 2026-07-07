# LA262719 Senior Data Strategist Assignment

## Overview

This repository contains my take-home exercise for the Legislative Assembly of British Columbia Senior Data Strategist competition LA262719.

My focus was to treat the scan as a working draft, check the main claims in the brief, and provide practical recommendations for a Microsoft 365 Copilot rollout. The work includes data cleaning, risk review, label recommendations, Copilot scoping, and a short ethics memo for the Director.

## Repository Structure

```text
/data
  Source files provided in the assignment, including CSVs, sample documents, and the information-protection deck.

/src
  Python analysis code used to clean, join, verify, and summarize the scan data.

/output
  Generated risk views and verification outputs.

/governance
  Label-configuration proposal, sample-document labels, and ethics memo.

README.md
  How to run the work, assumptions, and what I would do with more time.
```

## How to Run

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install pandas tabulate
python src/analyze_copilot_risk.py
```

The script writes the following files to `/output`:

- `cleaned_site_risk_view.csv`
- `verification_summary.csv`
- `license_verification.csv`
- `sin_claim_verification.csv`
- `risk_dashboard.md`

## Key Assumptions

- The supplied data pack is a working draft, not a final production export.
- The `TOTAL (as reported by ITD admin)` row in `site_inventory.csv` is not a real site, so I excluded it from site-level analysis.
- The licence file has only 25 records. Because of that, it cannot confirm the claim that all 900 staff are licensed and Copilot-eligible.
- For this exercise, I treated active E7 records as a simple proxy for Copilot eligibility. In a real rollout, I would validate this in Entra ID and the Microsoft 365 admin centre.
- Non-numeric PII match counts, such as `many`, are flagged as unresolved. I did not convert them to a guessed number.
- Duplicate scan passes are removed before reporting cleaned sensitive-content totals.
- I used the Assembly's four-label framework instead of BC Government Protected A / B / C names.

## Data Cleaning Approach

I kept the original source files unchanged in the `/data` folder and used the Python script to create cleaned outputs in `/output`.

The main cleaning steps were:

- excluded the reported total row from `site_inventory.csv` because it is not a real site;
- standardized blank text fields and current label values;
- flagged blank, retired, or invalid labels instead of assuming they were valid;
- converted PII match counts to numeric values where possible;
- flagged non-numeric match counts, such as `many`, as unresolved instead of guessing a number;
- removed duplicate scan-pass rows before reporting cleaned sensitive-content totals;
- joined site inventory, PII detections, and sharing-link data into one site-level risk view;
- flagged PII detections that did not match a known site in the site inventory;
- combined sensitivity, label status, anonymous links, external sharing, and Copilot scope to prioritize remediation.

I used Python because the cleaning and verification steps needed to be repeatable, transparent, and easy to review.


## Key Findings

- The supplied data does not confirm that all 900 staff are licensed and Copilot-eligible.
- The 847 SIN claim should not be repeated as a confirmed fact. After removing duplicate scan rows, the data confirms 448 numeric SIN matches across mapped sites. One additional SIN row is still unresolved because it is non-numeric and unmapped.
- Several sites have blank, retired, or invalid labels.
- Anonymous links exist on non-Public sites, including Legal Opinions Library, Network Diagrams and Plans, General Staff Share, Hansard Broadcast Ops, and Old Records.
- Restricted content should be excluded from Copilot.
- Confidential content should only be included after labels, access, external guests, and sharing links are reviewed.

## Governance Files

- `governance/label-configuration-proposal.md`
- `governance/sample-document-labels.md`
- `governance/ethics-memo.md`

## What I Would Do With More Time

- Validate licensing and Copilot eligibility directly from Entra ID and Microsoft 365 admin data.
- Run file-level permission analysis instead of relying only on site-level summaries.
- Confirm false positives and unresolved PII counts with Microsoft Purview scan details.
- Review high-risk sites with business owners, Privacy, Legal, Security, and Records Management.
- Build a remediation tracker with owner, action, due date, risk level, and status.
- Pilot Copilot with low-risk departments before organization-wide enablement.
- Add simple tests for duplicate detection, unmapped site detection, and label-status mapping.

## Tooling Note

I used Python and pandas for the analysis. I also used AI assistance to help structure the work and improve plain-language wording. I reviewed the data, outputs, and final recommendations myself.
