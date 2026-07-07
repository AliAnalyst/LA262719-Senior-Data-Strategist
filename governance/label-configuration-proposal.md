# Label-Configuration Proposal

## Position

I would configure Microsoft Purview sensitivity labels using the Assembly's four-label framework from `data/INFORMATION_PROTECTION.pptx`:

1. Public
2. Internal
3. Confidential
4. Restricted

I would not relabel Assembly content using the BC Government Protected A / B / C names. The BC Government model has similar risk thinking, but the assignment deck gives an Assembly-specific label model, so I would use that model for this rollout.

I would also avoid classifying too much content as Restricted. If everything becomes Restricted, staff may find the system hard to use and may create workarounds. At the same time, under-classifying sensitive content creates privacy, legal, and Copilot exposure risk. My recommendation is to use Restricted only where the audience and harm level justify it, and use Confidential plus descriptors for most controlled business content.

## Guiding Rule

The parent label answers: **Who should be able to open this?**

The descriptor answers: **What kind of data is this?**

Descriptors apply only to Confidential and Restricted content:

- People
- Proceedings
- Legal
- Commercial
- Financial
- Audit
- Security
- Member Support

## Recommended Label Rules

| Content signal | Recommended label |
|---|---|
| Approved public releases, public website content, public job postings | Public |
| Routine project plans, training material, internal meeting notes | Internal |
| SIN, credit card, national ID, HR records, personal data at scale | Confidential — People |
| Constituency casework or MLA service records | Confidential — Member Support |
| Vendor contracts, procurement proposals, bid evaluations, vendor pricing | Confidential — Commercial |
| Budgets, invoices, expense claims, financial statements before publication | Confidential — Financial |
| Audit reports, reviews, investigations, compliance findings | Confidential — Audit |
| Network diagrams, secrets, API keys, runbooks, threat assessments | Confidential — Security |
| Closed-door committee records, pre-tabling materials, confidential minutes | Restricted — Proceedings |
| Privileged legal communications for named individuals only | Restricted — Legal |
| Personnel reorganization plans before announcement | Restricted — People |
| Active security incident response | Restricted — Security |

## Site-Level Label Proposal

| Site ID | Site | Current label | Recommended label | Rationale |
|---|---|---|---|---|
| S-001 | Corporate Communications | Public | Public | Public communications content. |
| S-002 | ITD Project Plans | Internal | Internal | Routine project planning; review external guest access. |
| S-003 | HR Benefits Enrolment | Confidential / All Employees | Confidential — People | SIN and PII matches; audience should not be all employees. |
| S-004 | Finance Draft Budgets | Highly Confidential / Specific People | Confidential — Financial | Draft financial content. |
| S-005 | Hansard Broadcast Ops | Internal | Confidential — People | Contractor PII plus anonymous link. |
| S-006 | Legal Opinions Library | Restricted | Restricted — Legal | Privileged legal content; anonymous link must be removed. |
| S-007 | Member Services Portal | Blank | Confidential — Member Support | Blank label; likely Member service content. |
| S-008 | Vendor Contracts (active) | Confidential / Anyone (not protected) | Confidential — Commercial | Active vendor contracts and pricing. |
| S-009 | IT Security Runbooks | Confidential | Confidential — Security | API key/secret detections. |
| S-010 | Committee Closed Sessions | Restricted | Restricted — Proceedings | Closed-door committee content. |
| S-011 | General Staff Share | Internal | Internal | Label is plausible, but anonymous sharing is a blocker. |
| S-012 | Constituency Office Files | Confidential / Trusted People | Confidential — Member Support | Constituency files with PII/SINs. |
| S-013 | ITD Project Plans | Internal | Internal | Appears to duplicate S-002; review and merge if appropriate. |
| S-014 | Payroll Records | Highly Confidential / All Employees | Confidential — People | Payroll records with SIN and credit-card detections. |
| S-015 | Public Job Postings | General | Public | Public job-posting content; migrate from old label. |
| S-016 | Audit and Review Findings | Confidential | Confidential — Audit | Audit/review findings. |
| S-017 | Leadership Briefing Notes | Internal | Restricted — Proceedings | Pre-tabling/privileged keywords and leadership context. |
| S-018 | Training Materials | Internal | Internal | Routine internal training content. |
| S-019 | Network Diagrams and Plans | Internal | Confidential — Security | Security-sensitive architecture content and anonymous link. |
| S-020 | Personnel Reorg Planning | Confidential | Restricted — People | Reorganization planning before announcement. |
| S-021 | Expense Claims Archive | Internal | Confidential — Financial | Expense-claim exports and budget/financial patterns. |
| S-022 | Old Records (pre-2015) | Blank | Confidential — People | Legacy archive with high-volume PII and anonymous sharing; block pending triage. |
| S-023 | Media Releases Approved | Public | Public | Approved media releases. |
| S-024 | Incident Response Active | Restricted | Restricted — Security | Active security incident response. |

## Auto-Labelling Configuration

| Trigger | Proposed action |
|---|---|
| Credit card numbers, SINs, or national IDs | Suggest Confidential — People |
| 10+ PII matches, such as names + emails + addresses | Suggest Confidential — People |
| File saved in HR/payroll library | Auto-apply Confidential — People |
| Budget, invoice, expense, or financial-statement pattern | Suggest Confidential — Financial |
| Vendor contract, bid evaluation, procurement proposal, vendor pricing | Suggest Confidential — Commercial |
| Audit finding, compliance review, investigation summary | Suggest Confidential — Audit |
| API keys, secrets, connection strings, runbooks | Suggest Confidential — Security |
| In-camera, privileged, or pre-tabling keywords | Suggest Restricted — Proceedings |
| Active incident response notes | Suggest Restricted — Security |
| Blank current label | Do not default to Public; route to triage queue |

## Copilot Go-Live Scoping

I recommend a phased rollout. This gives ITD time to fix the riskiest access and labelling issues before Copilot can surface sensitive content more easily:

### Phase 1 — Low-risk launch

Allow Copilot to use Public and low-risk Internal content where there are no anonymous links and no high-risk detections.

### Phase 2 — Confidential after remediation

Allow Confidential content only after:

- retired labels are migrated;
- audience membership is confirmed;
- anonymous links are removed;
- external guests are named and justified;
- data owner signs off.

### Phase 3 — Broader rollout with monitoring

Expand after audit logging, label-change monitoring, DLP alert review, and user education are in place.

### Excluded from Copilot

Restricted content should be excluded entirely. The information-protection deck states that Copilot cannot access or reference Restricted content because no-forward, no-print, no-copy, watermarking, and screenshot controls cannot reliably follow into generated answers.

## Go-Live Blockers

Before go-live, I would treat the following as blockers:

1. Anonymous links on non-Public sites.
2. Blank labels on sensitive or legacy repositories.
3. Retired labels such as `Confidential / All Employees` and `Highly Confidential / All Employees` on HR or payroll content.
4. Internal labels on content that contains sensitive financial, HR, security, privileged, or Member-support data.
5. Unresolved PII detections such as non-numeric `many` or orphaned scan records.
6. Restricted content not technically excluded from Copilot indexing/reference.
