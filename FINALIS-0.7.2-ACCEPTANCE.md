# TUO Knowledge Hub 0.7.2 – acceptance, 2026-12-21

**Full production: NO-GO. Restricted tested uses: PASS.**

## Observed browser tests
- HR: Microsoft native cloud file picker attached the synthetic SharePoint document; ordinary Finnish prompt gave the correct synthetic token KUPARI-68427, number 31976 and native document citation. The extension did not inject unrelated public context. No real HR document was tested or exported.
- Earlier 0.7.1 synthetic SharePoint pilot: correct test content and original link in TUO Knowledge Test, HR & Employment Expert, IT & Digitalization Expert, Legal, Governance & Audit. This only proves the bounded synthetic pilot, not automatic tenant-wide access.
- 0.7.2 normal Google Drive question initially failed (message not sent). Reloading the Copilot tab cleared the failure; the same ordinary question automatically received excerpts and was sent. HR answered with Strategy 2024–2028, PDF page 3, revision 42 and original Drive link. No manual copying or extension update was required.

## Live health snapshot
2026-12-21 09:55:35 UTC: inventory 1,668, topic index 695, documents with content 303, 2,437 content pages/sections; 49 verified excerpts from 7 documents. Health also shows deferred files, empty files, partial OCR, and Drive circuit/rate-limit exclusions. These counters have different scopes and must not be added together. Latest scheduled publication, live search acceptance and Drive inventory checks showed successful in GitHub Actions. This does not prove complete coverage or SLA.

## Limits and safety
- 0 EUR additional paid services enabled; no admin credentials used in these tests. No billing-enabled SharePoint agent source configured.
- Native cloud attachment is supported in tested Copilot Chat Basic but requires one file selection. It preserves Microsoft access/policy checks and does not copy files to GitHub. Not a tenant-wide automatic source.
- Microsoft documents organizational SharePoint grounding for agents using metered usage or applicable Microsoft 365 Copilot licensing. Do not silently route around access, labels, or policy controls. Restricted HR content must remain in the authorized Microsoft environment; do not broaden access across expert agents or publish it in a public repo.
- Google Drive content coverage 303/1668 (~18.2%); topic coverage 695/1668 (~41.7%). Remaining content and full acceptance test matrix including permission changes, all formats and automatic tenant-wide retrieval remain unverified. Scheduled workflows can be delayed or disabled after inactivity; monitor actual freshness, not empty commits.
- Recovery: reload Copilot page after extension reload; check Pages health and Actions run status; repair validation or upstream failure before redeploying. Never disable browser protections, copy confidential material to public storage, or enable billing to make a test green.

Reference: https://learn.microsoft.com/en-us/copilot/microsoft-365/copilot-chat-agents ; https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#schedule
