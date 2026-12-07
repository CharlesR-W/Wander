# Kit Books

Testbed for the library shelving kit (`core/kit/shelf_run.gd`, `core/kit/book_prop.gd`,
`assets/shared/props/bookshelf_bay*.tscn`, `book_*.tscn`) for `places/arctic-station/`'s library.
Not a place to walk; lighting, floor, ceiling, gallery slab and table are placeholders.

## Spaces
- One 75 m x 3.7 m hall: wall shelving both sides on two levels (lower 0-2.3 m, upper on a
  placeholder 1.3 m gallery slab at 2.7 m), 4 x 76 m `ShelfRun`s (~320 bays, ~55k books).
- North end: one default wood bay and one white-steel variant bay. A small table of loose books at z = 29.

## Shots
ShotAisle (down 75 m), ShotGallery (upper level), ShotBay (oblique, ~3 m), ShotClose (0.6 m),
ShotTable (loose books), ShotLookBack (mid-library), ShotEndBays (the two bay scenes).

## Status log
- 2026-12-05: spine atlas + ShelfRun (white steel + birch), loose books, testbed; perf A/B.
- 2026-12-06: review fixes (Codex bugs, fresh-eyes visual review); wood carcass default per user, white steel
  as variant; per-bay board heights; baked bay occlusion; cloth covers for loose books.
