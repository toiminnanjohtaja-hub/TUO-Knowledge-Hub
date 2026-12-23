# SharePoint source suggestions 0.7.7 – pilot

Scope: existing four Copilot agents and locally configured TUO SharePoint site. User explicitly invokes a query by mentioning SharePoint (except existing synthetic probe). Native attachments remain under Microsoft's control. No document text, access token or internal metadata is published to GitHub. Results are transient local UI metadata (name and original URL). Only the user's click opens the native source menu; no programmatic auto-attachment, no automatic sending of private documents. This is not a full production integration or tenant-wide discovery.

Tests locally passed: metadata-only query, origin/site scope, deduplication, malicious URLs, 403/429/login failure, input limits, native attachment guards. Browser end-to-end of this new extension is not yet verified (unpacked local extension must be reloaded).

Microsoft official references:
- https://learn.microsoft.com/en-us/copilot/privacy-and-protections
- https://learn.microsoft.com/en-us/copilot/plan/architecture-data-protection-auditing
- https://learn.microsoft.com/en-us/sharepoint/dev/general-development/sharepoint-search-rest-api-overview
- https://developer.chrome.com/docs/extensions/reference/manifest/content-scripts

GO: no. Full SharePoint automatic private-file selection/attachment is not implemented. Do not circumvent cross-origin, user-selection, sensitivity label or DLP restrictions. 0.7.6 remains recoverable from the parent commit; no new permissions. Drive sync remains independent.