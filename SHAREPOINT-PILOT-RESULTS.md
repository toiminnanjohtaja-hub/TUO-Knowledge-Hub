# SharePoint pilot acceptance — 2026-12-21

Local Chrome extension 0.7.1, Microsoft Copilot Chat Basic. A synthetic text file in a SharePoint document library was created and read by the standard Power Automate SharePoint connector; no paid services or administrator credentials were used. A separate local extension GET retrieved the synthetic file directly via SharePoint REST using the signed-in user's existing access, without copying files to GitHub.

## Real browser end-to-end results

| Agent | Automatic retrieval and prompt insertion | Correct synthetic code and numeric value | Original source link |
|---|---|---|---|
| TUO Knowledge Test | PASS | PASS | PASS |
| HR & Employment Expert | PASS | PASS | PASS |
| IT & Digitalization Expert | PASS | PASS | PASS |
| Legal, Governance & Audit | PASS | PASS | PASS |

All responses appropriately distinguished the supplied source excerpt from a file independently opened by the model. The first attempt on an already-open SPA tab did not insert the excerpt; a full page reload activated the updated extension. All four subsequent tests passed. SharePoint's own search index also returned one matching synthetic file with the actual text excerpt. It had returned zero immediately after creation, so the index has an observable delay; exact REST retrieval did not depend on that index.

## Security and production gate

The pilot is restricted to the synthetic file; production SharePoint ingestion or copying of internal data into GitHub is not enabled. Existing Drive functionality and agent configurations were left unchanged. SharePoint user read access alone is insufficient to establish permission for automatic transfer into AI prompts, or to preserve document sensitivity labels and data loss prevention controls. The production integration remains NO-GO until an explicitly AI-approved scope and a mechanism to enforce it are verified. No premium Copilot knowledge connector, trial, billing profile, or new admin consent was enabled. Local-only configuration and credentials must remain outside source control. The synthetic test file and manual read-only test flow remain available for repeat testing.
