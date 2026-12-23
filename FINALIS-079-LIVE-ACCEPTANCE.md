# 0.7.9 actual acceptance update — 2026-12-23

## Verified in local Chrome

| Agent | SharePoint synthetic metadata search via SPA | Drive excerpt auto-injected and correct answer |
|---|---|---|
| TUO Knowledge Test | PASS | PASS: Turku |
| HR & Employment Expert | PASS | PASS: Turku, source |
| IT & Digitalization Expert | PASS | PASS: Turku, source |
| Legal, Governance & Audit | PASS | PASS: Turku, source |

Native cloud picker opened automatically after trusted suggestion click in actual UI (0.7.8). File selection still manual; previous 0.7.7 native attachment tests all four returned synthetic values. No private real documents attached. Chrome enabled 0.7.9 without user intervention. New content feed timestamp observed in IT and Legal tests after live sync.

## Production job 51337962658

Health checked 2026-12-23 13:05:27 UTC: 1668 inventory, 1665 eligible, 715 indexed, 629 with content (37.71%), 1036 pending content, 5147 encrypted chunks. Previous content 614, now 629; health new_content 17 (net +15 from previous public snapshot). 442 metadata calls, 18 media calls, media budget 32, metadata interval 1.5 s, media interval 9 s. One HTML 403 automatedQueries, circuit stopped further downloads. Pages health updated; workflow failure correctly signals the actual blocker. Do not retry aggressively. 

Offline and extension checks passed. Run IDs 51337813237, 51337813243, 51339284852. No costs or admin rights introduced. No TUO OS/TJ OS changes.

## Remaining NO-GO

No fully automatic native SharePoint grounding at zero cost under Basic license; Microsoft documents consumption billing. Native picker selection remains required. Google anti-automation is still active; pacing alone did not remove it. A possible next distinct authorized credential path is a narrowly scoped service account with keyless GitHub OIDC (Google docs https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines). Must first establish project rights, zero additional cost, and that the specific Drive files are actually readable without changing original permissions. It is not a verified solution and must not be used to circumvent access or quota restrictions. No credentials created in this update.
