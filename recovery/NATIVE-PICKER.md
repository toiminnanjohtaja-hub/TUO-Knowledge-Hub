# Native picker search assistance (candidate, not production accepted)
 
This is a local Chrome-only optional change; it prepares the exact filename in the Microsoft native file picker after a trusted click on a search candidate. It never clicks a result, attaches a file, submits a prompt, reads document content or changes Microsoft permissions. File names alone are not verified identities. Live validation is required before calling this automatic attachment.

Update the existing unpacked extension, preserving local-key.js, agent-routes-local.js, sharepoint-local.js and the existing manifest's route and host restrictions. Copy the three changed scripts source.js, draft.js, picker-assist.js. In the existing manifest's content_scripts array, append an entry below, replacing the placeholder with the locally configured tenant's matching native picker host. Do not add a host_permissions entry, wildcard tenant, match_origin_as_fallback or match_about_blank.

```json
{
  "matches": ["https://REPLACE_WITH_TENANT-my.sharepoint.com/_layouts/15/FilePicker.aspx*"],
  "js": ["picker-assist.js"],
  "all_frames": true,
  "run_at": "document_idle"
}
```

Set version to 0.7.10 if updating 0.7.9. Reload the extension manually in Chrome, then reload the four approved agent pages. Verify on a synthetic test file: choose a candidate, confirm native picker opens and exact filename is prefilled; run search, confirm file identity, select and attach in Microsoft's UI, verify attachment chip before sending. If the name is not prefilled, search manually using the copied filename. Never send real test data or auto-pick a duplicate. Repeat all four routes, plus a non-approved route and a different SharePoint site (should not activate). No new paid service or admin role.
