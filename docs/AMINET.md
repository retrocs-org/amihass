# Aminet release checklist

Review the official rules before every future submission:

- https://wiki.aminet.net/Uploading_instructions
- https://wiki.aminet.net/The_Readme_file

Reviewed on 2026-11-28. This checklist covers AmiHASS's LHA uploads; the live
instructions remain authoritative if Aminet changes them.

## Automated gates

Preparation and the upload preflight enforce:

- A stable, matching, case-sensitive AmiHASS.lha / AmiHASS.readme pair.
  Filenames use permitted characters and remain within 30 characters.
  Version numbers stay in metadata, rather than filenames.
- A first-line Short description of at most 40 characters, describing function
  without repeating the project name, version or target platform.
- A readable uploader email, valid package category and matching compiled
  architecture. AmiHASS uses util/wb and m68k-amigaos >= 3.0.0.
- Required headers, a blank separator and a description; ASCII text with
  LF-only endings and lines of at most 78 characters. Duplicate headers,
  malformed replacement paths and invalid Distribution values are rejected.
- Version and uploader consistency with the prepared release.
- A successful Unix LhA integrity test before an FTP connection is opened,
  in addition to existing payload, extraction and checksum verification.
- Different versions for updates and at least seven days between submissions
  recorded locally. Existing successful receipts remain idempotent. New
  receipts record UTC submission time and version; older receipts use their
  saved metadata and local receipt timestamp conservatively.
- Anonymous FTP to main.aminet.net/new with the uploader email as password;
  binary transfers preserve archive bytes and readme LF endings.

The unchanged archive name replaces the previous AmiHASS package. Replaces
is unnecessary for that normal update. If historical packages used other
names, inspect Aminet and supply their complete category/subdirectory/name
paths instead of leaving obsolete versions behind.

## Content and publication review

These requirements need review; a format validator cannot establish them:

1. Check the current Aminet package and publication date, including manual
   submissions or uploads from other machines not present in local receipts.
   Avoid frequent updates, choose a new version and clearly describe changes.
2. Inspect the actual archive inventory. Retain all required licenses and
   notices and confirm redistribution rights for code, artwork and documents.
   Do not include unlicensed commercial software, Workbench/OS/ROM material,
   copyrighted recordings, song covers or third-party images without rights.
3. Do not include sexual or insulting/obscene content, identifiable people
   without distribution consent, or software with incompatible distribution
   terms. GNU-licensed material needs the required source or written offer.
4. Keep disk images out of this application archive; never upload DMS files.
   Aminet's instructions list accepted formats for other kinds of packages.
5. Disclose shareware, restricted or demo status if applicable. AmiHASS is
   distributed with its license and notices, not as a restricted demo.
6. Check every upload has its matching readme, correct architecture and
   requirements. Review the full readme, changelog and release manifest.

Do not claim the content review was automated or that local history detects
uploads made elsewhere. Resolve unknown rights or publication history before
submitting. Do not alter accepted archives or old receipts for these changes.
