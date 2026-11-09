# Prune Early-Release Duplicates

## Objective

Provide a local, opt-in maintenance script that removes incomplete duplicate
Calibre records from a library folder.

## Requirements

- The script MUST accept a Calibre library directory containing `metadata.db`.
- It MUST select only duplicate records with the same normalized title and ISBN.
- It MUST read the EPUB spine, normalize visible XHTML text, and remove a
  record only when its chapter and paragraph fingerprints are a strict subset
  of its paired duplicate's set; ambiguous comparisons stay untouched.
- `--apply` MUST back up `metadata.db`, move selected book folders into a
  library-local quarantine directory, then delete their Calibre records.
- It MUST refuse to modify the database if a selected folder is missing or
  escapes the specified library directory.
- Incomplete-text candidates MUST have a known, matching publication date by
  default; `--allow-different-publication-dates` explicitly relaxes this rule.
- Policy cleanup MUST keep the newest-added copy when every copy is tagged
  `early release`.
- When a final-release copy exists, policy cleanup MUST select early-release
  copies for removal. It MAY remove duplicate final-release copies only when
  their known publication dates match and one copy has a unique smallest EPUB
  file size; that smallest copy is kept.
- Applying report decisions MUST revalidate the live candidate data, including
  publication dates and early-release tags, against the discovery report.

## Validation

- Unit tests cover selection, exclusion of a different ISBN, spine-aware text
  comparison, quarantining the incomplete folder, and deletion of only that
  record.
- Unit tests cover publication-date gating and policy cleanup for early-release
  and final-release copies.
- The script's `--help` command runs successfully.
