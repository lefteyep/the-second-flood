# Loading test part 2, Paulo's Chrome, 24 December 2026, about 18:00 UTC
Two runs, reported by the measuring thread (transcribed from the screen). Nothing asked for a permission.

| Step | Run 1 | Run 2 |
| --- | --- | --- |
| store page answers | 10,412 ms | 904 ms |
| same page, one file 2.8 MB | 613 ms | 605 ms |
| A one file in parts 3.1 MB | right, 838 ms, gap 70 ms | right, 246 ms, gap 82 ms |
| B one file whole | failed, no answer in 30 s | failed, no answer in 30 s |
| C 9 files one by one, 36.6 MB | right, 6,721 ms, gap 105 ms | right, 2,962 ms, gap 107 ms |
| D 7 files two at once, 26.1 MB | right, 3,365 ms, gap 113 ms | right, 2,061 ms, gap 115 ms |
| G 25 files four at once, 101.5 MB | right, 7,671 ms, gap 116 ms | right, 7,652 ms, gap 128 ms |
| H missing file | Error: status 404 | Error: status 404 |
| I page that does not exist | blocked locked, 274 ms | blocked locked, 241 ms |
| memory of the page | 28 MB | 11 MB |

- Load in parts only. Allow well over 10 s for the store page on a first visit.
- Gaps over 100 ms show as a hitch if figures load during a match.
- Once in run 1 the page area was grey for a moment, cause unknown.
