# Ethics Memo

**To:** Director, Information Technology  
**From:** Senior Data Strategist  
**Subject:** Privacy and Ethics Advice for Microsoft 365 Copilot Rollout

The content scan is a helpful early warning tool, but I would not use it alone to support a full Copilot go-live decision. The data has several issues, including incomplete licence records, duplicate PII detections, unmapped scan rows, non-numeric match counts, blank labels, old labels, anonymous sharing links, and a site inventory total that does not match the site-level records.

I recommend a phased rollout instead of turning on Copilot for all staff at once. Public and low-risk Internal content can be included first. Confidential content should only be included after labels, permissions, anonymous links, and external guest access are corrected. Restricted content should be excluded from Copilot because generated answers cannot reliably carry the same no-forward, no-copy, no-print, watermark, and screenshot controls.

I would also handle the request for a list of the ten individuals who handle the most personal and HR content differently. The scan does not reliably show individual behaviour. Some owners are team mailboxes or shared accounts, and high content volume may simply reflect a person’s role. A named list for a “quiet word” could create an employee-surveillance concern and may be unfair without context. I would first report risk by site, business area, data owner, and control gap. If named follow-up is still needed, it should have a clear purpose, approval, and involvement from Privacy, Legal, HR, and the responsible executive owner.

I would not confirm FOIPPA compliance based only on this scan. The scan can show risk areas and control gaps, but compliance also depends on collection, use, disclosure, retention, access controls, safeguards, and breach-response processes. A safer statement is that this scan supports a privacy review and remediation plan before go-live; it does not confirm compliance by itself.

My recommended next steps are to remove anonymous links from non-Public sites, correct blank and retired labels, validate Copilot eligibility from authoritative Microsoft 365 data, exclude Restricted content from Copilot, review high-risk sites with data owners, and launch with monitoring, audit logging, and staff guidance.
