# Keyless Drive + ContextIQ verification – 2026-12-23

## Successful bounded practical service-account probe
- Created a dedicated service identity without project roles, domain delegation, personal Drive permissions, service account keys or billing activation.
- Workload Identity Federation uses validated GitHub OIDC claims for repository numeric ID, owner ID, main branch and exact probe / approved production workflow paths.
- Probe run 51342164010: GitHub OIDC 200, Google STS 200, IAM 200, anonymous and authenticated public metadata 200, authenticated root list 200 (18 direct children; not total inventory), public PDF ranged bytes 206. No document text logged or published.
- The initial probe stopped safely when reader metadata omitted permission information; the successful probe validates the public file via independent anonymous same-version lookup.
- Production PR #7 merge 2c111c65cc39fdcb4092beb31649479b25543465 after explicit user approval; offline regression passed, including anonymous public version/parent and access header tests. Production run 51344183298 started; completion and actual coverage must be verified separately.
- Metadata inventory stays anonymous; only new/mutating media requests use fixed service identity, with public version checks before and after downloads. Never alternate credentials in response to denial. All existing quotas, circuit breaker, screening and encryption remain active.

## SharePoint
- Microsoft documents ContextIQ slash search as native user-chosen content in Copilot Chat Basic; https://learn.microsoft.com/en-us/copilot/privacy-and-protections
- Live Legal agent: slash search exact synthetic name, selected native file, submitted question, answer KUPARI-68427 and 31976. No production private file attached for testing.
- Local 0.8.0 pilot attempted programmatic slash query insertion, but native menu did not open. Rolled back to 0.7.9 and verified Chrome displays 0.7.9. No experimental draft published.
- The supported Microsoft Chat API requires Copilot add-on license; https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/api/ai-services/chat/overview
- Permanent tenant SharePoint grounding requires metered consumption with Basic. File selection remains explicit; no hidden endpoint, cross-origin or permission controls bypassed. Existing 0.7.9 native candidate picker works.

## Status
No new charge or admin credentials used. Full automatic SharePoint content grounding and 100% Google Drive availability not yet verified; NO-GO for strict full project acceptance. No TUO OS/TJ OS changes.
