# Font Awesome Free 7.3.1

The shell loads the local, verified `@fortawesome/fontawesome-free@7.3.1`
`css/all.min.css` bundle from `front/lib/font-awesome-7.3.1/`. The bundle
includes the solid, regular, brands and v4 compatibility WOFF2 fonts. Package
provenance and the registry integrity hash are recorded in `SOURCE.md` beside
the assets; `SHA256SUMS` verifies the installed files.

`install/generate_action_icons.py` now reads the version 7 CSS and font glyph
coverage. The regenerated picker contains 2,163 Font Awesome Free icons and
12,322 icons overall.

Existing saved actions may refer to 54 Font Awesome 6 IDs absent from Free 7:
48 regular character or symbol IDs and six solid IDs. `entity-actions.php`
maps these IDs to available solid or Material Design Icons when actions are
read. An edited action is saved with the replacement ID. No database rewrite
is required.

The former active 6.5.2 copy is outside the webroot at
`_archive/font-awesome-6.5.2-2026-09-26/`. Exact pre-migration application
files and restore instructions are in
`_workspace/rollback/fontawesome-6.5.2-pre-7.3.1/`.
The separate `front/lib/AdminLTE/bower_components/font-awesome/` snapshot is
part of the dormant AdminLTE reference tree and is not loaded by the app.

## Verification

- Official npm tarball integrity and installed file SHA-256 checks passed.
- The icon generator was idempotent, and every old picker ID resolves to a
  current ID; 54 required a replacement.
- PHP syntax and the action renderer test passed. Reading, mapping and saving
  a legacy action were checked against a synthetic SQLite fixture.
- Chromium rendered devices, network, dashboard and device details at 1440 px
  and 390 px. The version 7 stylesheet and solid font loaded on all eight page
  and viewport combinations; all four WOFF2 URLs returned HTTP 200.
