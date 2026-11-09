# Active Context

## Current Focus

- Maintain the early-release check and Calibre cleanup behavior documented in
  the current source.

## Current Status

- The early-release tracker stores `book_id`, `book_title`, and
  `last_modified_time` in `~/.cache/oreilly-early-release.db`.
- `--check` uses grouped O'Reilly search requests to identify released books
  before checking remaining roughcuts' metadata. The grouped query is batched
  in sets of 50 and parses `data.products` for `custom_attributes.roughcut`.
- With `--check --fetch`, released books are downloaded and removed from
  tracking. Without `--fetch`, they are reported as `roughcut -> complete` and
  remain tracked. Updated roughcuts are downloaded and their timestamps
  refreshed only when fetching is requested.
- Direct downloads add books marked `roughcut == True` to tracking and remove
  entries when metadata marks them complete.
- `--clean` runs the bundled Calibre cleanup helper, then `ebook-polish`.
  `--verbose` shows image progress while `ebook-polish` runs; `--debug` disables
  that bar.
- The image tracker polls optipng child processes every 15 seconds and matches
  each worker's source image filename to PNGs in the EPUB. It counts newly
  observed worker PIDs and fills the bar when polishing exits successfully.
- A live observation of *Time Series with PyTorch* (`9781805128182`) found
  source names such as `B20961_03_17.png`, `B20961_04_04.png`, and `B20961_04_4.png`.
  The EPUB had 878 PNGs and 8 other image files. Concurrent process snapshots
  did not establish alphabetical launch order, so alphabetical list position
  should not be used as progress without further evidence.
- No implementation work is currently in progress.

## Recent Context

- This is a Poetry-managed Python CLI for downloading authorized O'Reilly book
  assets and rebuilding local EPUB files.
- Main implementation lives under `src/oreilly_library/`.
- The branch is `develop`; consult `git status` for the current checkout state.

## Next Steps

- If revisiting image progress, first establish the optimizer's input order;
  active-worker snapshots are concurrent and do not prove processing order.
- For future development tasks, read this file and `progress.md` first.
