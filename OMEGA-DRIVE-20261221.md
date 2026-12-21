# OMEGA – Drive reliability, 21 December 2026

Keeping the existing 0.7.2 Chrome extension and four existing agents unchanged.

## Changes
- Distinguish documented transient throttling from permission/not-found failures; defer persistent denial by seven days (new version is immediately eligible). A hard quota shuts the run down; never request higher limits, rotate credentials or evade traffic blocks.
- Fill unused media slots across documents and images; preserve the 48-download, 800-request, 512 MiB limits and normal runner.
- One timestamp for bank, topics and health. Deferred counts now exclude already-cached/not-due groups; report eligible inventory, pending content and coverage percentage.
- Recover larger recent encrypted caches within the existing validated payload size; no new persistent data store.
- Support UTF-16 BOM text and Finnish semicolon/tab CSV; extend PDF OCR to 24 pages subject to the 90-second deadline, reporting partial coverage.
- Keep existing screening, encryption, exact-version revalidation, access gates and fixed local extension. Do not copy SharePoint HR data into this repo.

## Test evidence
[Isolated GitHub Actions run 50872463791](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50872463791): SUCCESS. 16 sync tests, 12 extraction tests (actual raster-only PDF OCR), 100 synthetic question-specific passage selections and encrypted end-to-end search/privacy/revision/deletion checks passed. The synthetic tests are not real Copilot acceptance.

Before deployment, live health (2026-12-21 09:55:35 UTC) reported 1,668 inventory, 695 indexed, 303 content documents, 49 reviewed excerpts, 7 reviewed sources. A current successful cloud sync and a new browser query are needed to verify the production change. Never report whole-bank coverage until measured. Some files remain partial, unsupported, denied or deferred.

## SharePoint
Microsoft's documented Basic license does not include automatic shared tenant data grounding; metered billing requires administrator setup. Current native cloud attachment works for a selected allowed document, and the synthetic pilot proved content transfer. Do not broaden the extension to copy protected data or bypass Microsoft labels/DLP. No automated whole-bank SharePoint access was established. See https://learn.microsoft.com/en-us/copilot/manage-agents-copilot-chat and https://learn.microsoft.com/copilot/edpfaq.

## Recovery
Existing 0.7.2 is unchanged. For regressions, revert the OMEGA merge; observe the next successful Actions deployment and verify health fresh and source query. Keep existing secure credentials untouched. Full production: NO-GO until coverage, live synchronization and SharePoint requirements pass.

## Live verification after merge
- [Merge commit fd1a500](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/commit/fd1a500929da31dfde013e4abb4cdd293d52c4e9). [Production run 50872772660](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50872772660) started; independent main-branch sync regression and synthetic acceptance succeeded.
- Local Chrome: Apps Script execution history showed ten completed time-driven checks on 21 December, every two hours from 02:18 through 20:18 Finnish time. The updated script was saved in the actual existing project and ran successfully manually at 20:48. No new authorization scope. Seven deterministic health decision tests passed (healthy, expected permission exclusion, throttled, stale, coverage loss, reduced inventory and blocked). Alert delivery and the first scheduled run of the updated logic remain to be verified.
- Local Chrome: Copilot agent management showed exactly four custom agents (Knowledge Test, HR, IT, Legal). No other custom agents found. Existing agent configuration was not changed.
- Recovery template and native attachment guard updated to 0.7.2. No extension reload required for these server-side and recovery changes.

## Production run result – 20:53 Finnish time
[50872772660](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50872772660): all jobs SUCCESS. Local Chrome loaded actual health with timestamp 18:53:03 UTC. Inventory 1,668; eligible 1,665; indexed 694; content 340 (+37 over 303); encrypted pages 1,031 (+215); encrypted chunks 1,496; pending content 1,325 (includes empty, screened, partial/missing and deferred). 48 media + 442 metadata requests, 32,964,492 bytes, no current traffic circuit opening. Historical per-file diagnostics retain prior 403/traffic holds; current run had no 403. Legacy topic page count 2,239 is not the encrypted page count. Content coverage 20.38% of inventory. This is progress, not full coverage.
- HR normal question in real Copilot got the new 18:53:03 UTC feed, answered correctly with Strategy 2024–2028 page 3 and original Drive URL.
- IT normal question was automatically sent with the new feed but did not find the relevant technology/teaching-method passage. It honestly reported missing content; content relevance FAIL. New 0.7.3 local ranking candidate weights question focus and downweights years/document qualifiers, handles a common Finnish consonant gradation. 100 synthetic selection tests, encrypted lifecycle and a focused passage test passed locally; [live feed CI 50875098859](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50875098859) succeeded. Candidate written to the local extension, manifest preserves permissions/agent IDs; manual Chrome reload and real browser retest required. SharePoint synthetic pilot test remains PASS; draft/native attachment code unchanged.
- [Monitor regression run 50874038574](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50874038574): SUCCESS, including repeated alert suppression and recovery tests.

Full production remains **NO-GO**, with SharePoint automatic whole-library access, coverage, real permission-change and full acceptance still outstanding. 

## 0.7.3 real browser retest – 22 December 2026
- User confirmed local Chrome reload of 0.7.3. Tested two normal questions in the real IT agent, including a fresh conversation; no prefix or manual copying. Both automatically inserted the current feed. Longer query (~9.4k characters) returned relevant political-program page 6 (digital examinations, hybrid teaching) with the original PDF link. The exact page 2 technology/teaching-method statement was absent; shorter query returned program title/approval data and honestly declined to infer substantive content. Retrieval relevance remains PARTIAL/FAIL for the specific target; automatic transfer and citation format PASS. Synthetic relevance tests are not sufficient acceptance.
- Actual live health remained at 1,668 inventory, 694 indexed, 340 content, 1,031 encrypted pages, 1,496 chunks and 1,325 pending eligible items; 20.38% inventory content coverage. Last verified sync timestamp 18:53:03 UTC on 21 December; no current 403. No new admin permission, paid services or changes to existing agent settings.
- Remaining: determine why page 2 is not selected (possible source-chunk screening, document/title weighting or one-passage-per-source selection; cause not verified). Do not relax privacy controls. Re-test full coverage and each agent; SharePoint automatic whole-library grounding remains unverified/blocked under Basic licensing. Overall NO-GO.
