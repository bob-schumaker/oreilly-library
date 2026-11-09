# Progress

## Working

- The CLI downloads and builds local EPUBs from O'Reilly book assets, and can
  rebuild from already downloaded source files with `--build`.
- `EpubDownloader` handles metadata, related documents, chapter aggregation,
  asset downloads, and cover fallback behavior.
- `EpubBuilder` assembles EPUBs, handles `.htm`, `.html`, and `.xhtml` documents,
  and supports Calibre cleanup and optional EPUB validation.
- Early-release books are stored in `~/.cache/oreilly-early-release.db` with
  their id, title, and last modified timestamp. Direct downloads synchronize
  tracker membership from the metadata `roughcut` value.
- `--check` first searches for released versions in grouped queries of up to 50
  tracked identifiers, then checks metadata for the remaining roughcuts. A
  plain check reports released books as complete but keeps them tracked; with
  `--fetch`, released books are downloaded before their tracker rows are
  removed. Changed roughcuts are fetched and their saved timestamp is updated
  only when requested.
- Check-mode grouped search reads returned `data.products` and matches tracked
  IDs whose `custom_attributes.roughcut` is `false`.
- In check mode, 404 tracker pruning is gated by `--clean`; result messages are
  printed after the progress loop. Plain checks show changed timestamps and
  roughcut-to-complete transitions without updating saved timestamps.
- In build/download mode, `--clean` invokes the bundled Calibre cleanup helper
  through `calibre-debug`, then runs `ebook-polish` when available.
- With `--verbose`, a TQDM image bar watches optipng child processes during
  `ebook-polish`. It samples every 15 seconds, maps worker arguments back to
  EPUB PNG names, counts newly observed workers, and completes the bar when
  polishing exits successfully. It is disabled under `--debug`.
- Package CLI helpers are vendored as `oreilly_library.cobblerslib`; public
  package exports include `EpubBuilder`, `EpubDownloader`, and `DownloadResult`.

## In Flight

- No implementation work is currently in progress.

## Remaining

- Keep this memory bank current after meaningful feature, bugfix, or workflow
  milestones.
- Include `memory-bank/notes/historical-user-prompts.txt` whenever memory-bank
  changes are committed.
- Use task-specific `cline-tasks/` handoffs for complex pause/resume state when
  branch status, validation commands, integration strategy, or commit boundaries
  matter.

## Risks or Follow-ups

- Active optipng processes run concurrently, and current observations do not
  establish their input order. The progress bar currently counts newly
  observed worker processes rather than estimating alphabetical list position.
- Some books include image assets in the OPF manifest that are not referenced
  by renderable content; these may be harmless source/package baggage.
- External cleanup and validation depend on local Calibre and `epubcheck`
  executables.
- Authenticated update checks depend on O'Reilly session behavior and browser
  compatibility.
- The initial early-release JSON import skipped rows without ISBNs and retained
  the newest metadata for duplicate ISBNs.
