# SharePoint native attachment fallback — 2026-12-21

## Real test

In HR & Employment Expert, Copilot Chat Basic, the native Add and manage sources > Attach cloud files picker found the synthetic TXT document in SharePoint, selected and attached it as a cloud reference (not a pasted excerpt). The question did not include either expected answer. In the actual reply, HR returned the correct synthetic code and numeric value and cited the file. The 0.7.1 interception initially blocked the message; a test marker skipped the local extension so that the native attachment was independently verified. No premium license or administrator consent was enabled. No real HR data was used.

## Local extension 0.7.2

The content script now leaves a native attachment composer entirely to Microsoft, and rechecks during asynchronous retrieval, so the extension does not append independent excerpts or submit a changed draft when a native attachment exists. The native attachment detector is unit tested (4 cases); a real post-reload regression test remains required. Existing ordinary Drive query code and synthetic SharePoint pilot remain intact. No additional host permissions were requested. The generic content script is stored in extension/draft.js; tenant-specific configuration and keys remain excluded from public history.

## Production decision

Microsoft documents native file references as supported in Copilot Chat, but automatic SharePoint knowledge grounding for Basic agents requires metered consumption. The native attachment route preserves the service's own policy checks; the browser text-injection pilot cannot establish document-level sensitivity-label inheritance or enforce all tenant DLP policies. No blanket internal or employee data ingestion has been enabled. For internal documents use native attachment only when necessary and authorized under the organization's AI/data handling policy. Do not use the test marker to bypass protection; it only skipped the TUO extension in the synthetic acceptance test.

Sources: https://learn.microsoft.com/en-us/copilot/privacy-and-protections ; https://learn.microsoft.com/copilot/faq ; https://learn.microsoft.com/en-us/purview/dlp-microsoft365-copilot-location-learn-about ; https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/ ; https://www.tietosuoja.fi/tietoa-ja-ohjeita/ohjeita-ja-usein-kysyttya/tyoelama/

GO: native cloud file attachment for synthetic file, no extra charge or admin. NO-GO: fully automatic all-files SharePoint integration under existing constraints. Required remaining test: 0.7.2 native attachment pass-through after browser reload; no production data test without established authorization and policy enforcement.
