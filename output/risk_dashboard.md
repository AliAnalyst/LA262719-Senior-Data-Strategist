# Copilot Readiness Risk View

This report is generated from the provided working-draft data pack. I treated it as a triage view, not as a compliance certificate.

## Verification Summary

| metric                         |   value | comment                                                                |
|:-------------------------------|--------:|:-----------------------------------------------------------------------|
| real_sites_analyzed            |      24 | Excludes the non-site TOTAL row.                                       |
| site_item_count_sum            |  157174 | Sum of real site rows.                                                 |
| reported_admin_total           |  196900 | From TOTAL row in source file.                                         |
| item_count_reconciliation_gap  |   39726 | Requires validation with source team.                                  |
| valid_new_schema_sites         |      16 | Sites currently using Public/Internal/Confidential/Restricted exactly. |
| blank_label_sites              |       2 | Should be triaged; should not be defaulted to Public.                  |
| retired_or_invalid_label_sites |       6 | Uses old or invalid label naming.                                      |
| sites_with_anonymous_links     |       5 | Anonymous sharing should be blocked for non-Public sites.              |
| critical_risk_sites            |       5 | Prioritize before Copilot enablement.                                  |
| high_risk_sites                |       6 | Review and remediate with data owners.                                 |

## Licence Claim Check

| metric                    |   value | comment                                                                               |
|:--------------------------|--------:|:--------------------------------------------------------------------------------------|
| licence_file_records      |      25 | Cannot validate 900 staff claim from a 25-row file.                                   |
| active_accounts           |      22 | Active according to supplied file only.                                               |
| active_E7_accounts        |      16 | Assumes E7 + active means Copilot eligible; must validate in Entra/M365 admin center. |
| disabled_E7_accounts      |       3 | Disabled accounts should not be counted as Copilot-ready.                             |
| non_E7_or_service_records |       6 | Includes E5/E3/service/shared records.                                                |

## SIN Claim Check

| check                                                      |   result | interpretation                                                                                  |
|:-----------------------------------------------------------|---------:|:------------------------------------------------------------------------------------------------|
| Raw numeric SIN matches including duplicate scan pass      |      660 | Not reliable for reporting because duplicate scan pass exists.                                  |
| Cleaned numeric SIN matches across mapped/unique scan rows |      448 | Minimum confirmed numeric SIN matches after de-duplication; excludes non-numeric/unmapped rows. |
| Unresolved SIN rows                                        |        1 | Requires source-system validation before total exposure can be claimed.                         |

## Recommended Label Coverage

| recommended_label   | recommended_descriptor   |   site_count |
|:--------------------|:-------------------------|-------------:|
| Confidential        | Audit                    |            1 |
| Confidential        | Commercial               |            1 |
| Confidential        | Financial                |            2 |
| Confidential        | Member Support           |            2 |
| Confidential        | People                   |            4 |
| Confidential        | Security                 |            2 |
| Internal            |                          |            4 |
| Public              |                          |            3 |
| Restricted          | Legal                    |            1 |
| Restricted          | People                   |            1 |
| Restricted          | Proceedings              |            2 |
| Restricted          | Security                 |            1 |

## Top Risk Sites

| site_id   | site_name                 | current_label                         | recommended_label   | recommended_descriptor   | risk_level   |   risk_score |   total_sensitive_matches_clean | primary_remediation                                       | copilot_go_live_scope                                |
|:----------|:--------------------------|:--------------------------------------|:--------------------|:-------------------------|:-------------|-------------:|--------------------------------:|:----------------------------------------------------------|:-----------------------------------------------------|
| S-022     | Old Records (pre-2015)    |                                       | Confidential        | People                   | Critical     |           14 |                            3300 | Remove anonymous links before Copilot go-live             | Block until records triage is complete               |
| S-006     | Legal Opinions Library    | Restricted                            | Restricted          | Legal                    | Critical     |           12 |                              33 | Exclude from Copilot and confirm named-person access only | Exclude                                              |
| S-005     | Hansard – Broadcast Ops   | Internal                              | Confidential        | People                   | Critical     |           11 |                             150 | Remove anonymous links before Copilot go-live             | Hold until anonymous link is removed                 |
| S-012     | Constituency Office Files | Confidential / Trusted People         | Confidential        | Member Support           | Critical     |           10 |                             506 | Migrate retired/invalid label to Assembly schema          | Hold until access is restricted                      |
| S-003     | HR Benefits Enrolment     | Confidential / All Employees          | Confidential        | People                   | Critical     |           10 |                             410 | Migrate retired/invalid label to Assembly schema          | Hold until access is limited to HR/benefits audience |
| S-020     | Personnel Reorg Planning  | Confidential                          | Restricted          | People                   | High         |            9 |                              60 | Exclude from Copilot and confirm named-person access only | Exclude                                              |
| S-008     | Vendor Contracts (active) | Confidential / Anyone (not protected) | Confidential        | Commercial               | High         |            9 |                              55 | Migrate retired/invalid label to Assembly schema          | Hold until named guest access is validated           |
| S-017     | Leadership Briefing Notes | Internal                              | Restricted          | Proceedings              | High         |            9 |                              14 | Exclude from Copilot and confirm named-person access only | Exclude                                              |
| S-014     | Payroll Records           | Highly Confidential / All Employees   | Confidential        | People                   | High         |            8 |                             152 | Migrate retired/invalid label to Assembly schema          | Hold until audience is limited to Payroll            |
| S-004     | Finance Draft Budgets     | Highly Confidential / Specific People | Confidential        | Financial                | High         |            7 |                              77 | Migrate retired/invalid label to Assembly schema          | Hold until audience is confirmed                     |
| S-024     | Incident Response Active  | Restricted                            | Restricted          | Security                 | High         |            7 |                               9 | Exclude from Copilot and confirm named-person access only | Exclude                                              |
| S-021     | Expense Claims Archive    | Internal                              | Confidential        | Financial                | Medium       |            6 |                             640 | Confirm audience and apply recommended descriptor         | Hold until labelled and access reviewed              |

## Interpretation


The risk view should be used to decide where to remediate first. It does not replace a privacy impact assessment, records review, or final Microsoft Purview configuration validation.

- The data pack does not support the claim that all 900 staff are licensed and Copilot-eligible; the supplied licence file has 25 records only.

- The 847 SIN claim should not be repeated as a fact. The cleaned data confirms 448 numeric SIN matches across mapped unique scan rows, with additional unresolved exposure in an unmapped/non-numeric row.

- Blank labels should not be defaulted to Public. Blank means unknown and should be triaged.

- Anonymous links on non-Public sites are a go-live blocker for Copilot readiness.

- Restricted content should be excluded from Copilot entirely.
