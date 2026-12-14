# FPDF 1.9 migration

The report download at `front/download/report.php` loads the versioned
`front/lib/fpdf-1.9/fpdf.php`. FPDF finds its adjacent `font/` directory
automatically. All 14 standard font definitions from the official FPDF 1.9 ZIP
are included as JSON; no custom fonts or `FPDF_FONTPATH` override are used.

Source: https://www.fpdf.org/en/dl.php?v=19&f=zip. The downloaded ZIP passed
`unzip -t` and had SHA-256
`7d1ff963a434e05796db4bdbab7f542908fe20c57b225a55173191aea6444f16`.
The installed files and their hashes are listed in
`front/lib/fpdf-1.9/SHA256SUMS`. Only runtime files, license and changelog are
served; upstream tutorials and MakeFont tools are not needed by Pi.Alert.

FPDF standard fonts use Windows-1252. The report download now converts valid
UTF-8 report content and headings before passing them to FPDF. Invalid UTF-8
input is left unchanged so old Windows-1252 reports remain readable. The PDF
title metadata is marked as UTF-8 when applicable. Characters outside the
standard font repertoire are transliterated where `iconv` can do so; full
Unicode font support would require a separate font integration.

The previous 1.86 library is archived at `_archive/fpdf-1.86-2026-09-26/`.
Exact pre-migration files and restore instructions are under
`_workspace/rollback/fpdf-1.86-pre-1.9/`.

## Verification

- PHP syntax, FPDF 1.9 version and installed file checksums passed.
- The real report script generated valid PDFs with isolated normal and
  archived report files, including a multi-page report.
- UTF-8 umlauts, `ß`, euro sign and en dash were found as Windows-1252 bytes
  in the PDF page streams. Raw UTF-8 bytes were absent.
- An older Windows-1252 report retained its bytes in the PDF.
- Before the encoding fix, FPDF 1.86 and 1.9 produced byte-identical decoded
  page streams from the same reports, so the library upgrade itself did not
  change report layout or text.
