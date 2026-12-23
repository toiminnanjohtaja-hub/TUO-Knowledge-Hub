# SharePoint source suggestions 0.7.7 – pilot

Scope: existing four Copilot agents and locally configured TUO SharePoint site. User explicitly invokes a query by mentioning SharePoint (except existing synthetic probe). Native attachments remain under Microsoft's control. No document text, access token or internal metadata is published to GitHub. Results are transient local UI metadata (name and original URL). Only the user's click opens the native source menu; no programmatic auto-attachment, no automatic sending of private documents. This is not a full production integration or tenant-wide discovery.

Tests locally passed: metadata-only query, origin/site scope, deduplication, malicious URLs, 403/429/login failure, input limits, native attachment guards. Browser end-to-end of this new extension is not yet verified (unpacked local extension must be reloaded).

Microsoft official references:
- https://learn.microsoft.com/en-us/copilot/privacy-and-protections
- https://learn.microsoft.com/en-us/copilot/plan/architecture-data-protection-auditing
- https://learn.microsoft.com/en-us/sharepoint/dev/general-development/sharepoint-search-rest-api-overview
- https://developer.chrome.com/docs/extensions/reference/manifest/content-scripts

GO: no. Full SharePoint automatic private-file selection/attachment is not implemented. Do not circumvent cross-origin, user-selection, sensitivity label or DLP restrictions. 0.7.6 remains recoverable from the parent commit; no new permissions. Drive sync remains independent.

## Live acceptance – 23.12.2026 (0.7.7)
All four agents tested in local Chrome by directly loading their agent URLs. Metadata-only lookup of the existing synthetic file returned its exact name and original SharePoint URL in every agent, without submitting the question. Native Microsoft attachment and subsequent content question returned the exact synthetic marker KUPARI-68427 and value 31976 in all four agents. HR and TUO Knowledge Test also exercised the extension's attachment-menu button. IT and Legal native attachment were tested separately. No production private file was attached. No new permissions or paid subscription. Single-page navigation from Copilot home may leave the extension inactive; direct page load is the verified workaround. A suggestion panel may remain until navigation after an attachment is submitted. The browser test did not automate file selection inside the native picker. Whole-site content integration remains NO-GO.

Latest live Drive health: 1668 inventory, 715 indexed, 614 content, 1051 eligible pending, 5023 encrypted chunks, 36.81% content coverage. Last run still had one HTML automatedQueries rejection and stopped further media requests. Auto sync remains unchanged.

## Live Drive regression (0.7.7)
All four agents tested separately with the same public-rule question (TUO's domicile). Each outgoing message acquired a dated Drive excerpt automatically, without manual attachment or copy. All four responses correctly returned Turku. This is a one-question-per-agent smoke test, not the full 100-question acceptance suite. Native attachment workflow remains a separate explicit selection; no claim of fully automatic confidential file ingestion.
