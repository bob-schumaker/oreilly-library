---
name: calibre-progress-check
description: Check which EPUB Calibre is polishing and estimate image optimization progress from active optipng workers. Use when asked which book is processing, how far Calibre image optimization has progressed, or how much time may remain.
---

# Calibre Progress Check

Use the bundled script to inspect active Calibre `ebook-polish` and child
`optipng` processes. It is read-only and uses macOS `ps` plus Python's standard
library.

From the repository root, check all active jobs:

```sh
python3 .agents/skills/calibre-progress-check/scripts/check_calibre_progress.py
```

To focus on an ISBN, pass it as an argument:

```sh
python3 .agents/skills/calibre-progress-check/scripts/check_calibre_progress.py 9781836647850
```

The report identifies the EPUB from the `ebook-polish` command line, lists
active image filenames and elapsed time, and counts PNG entries in the EPUB.
When active filenames map to archive images, it reports an approximate progress
range from their positions in the image list. An ETA is a rough extrapolation
from the parent process elapsed time and that range; image optimization costs
vary widely, and Calibre may still have polishing work after the last
`optipng` process exits. Do not present the heuristic as an exact completion
percentage or promise an exact finish time.

If no matching job is active, the script reports that and searches
`working/Books` for a matching EPUB. A missing `optipng` process while
`ebook-polish` remains active means the job may be in another polishing stage.
