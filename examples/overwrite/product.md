# tally rules

## §1 Reports are plain files

`tally export` writes CSV or Markdown. No database, no server.

## §2 Export never loses data

`tally export` never overwrites an existing file unless the user passed `--overwrite` and confirmed it (or passed `--yes` in a script). Without the flag, an existing target makes export stop with exit code 3 and say which file is in the way.

> 2026-11-20: amended by RFC-0004 and recorded in D-003 (was: "export never overwrites an existing file").

## §3 Scripts can rely on exit codes

0 ok, 2 bad arguments, 3 target exists, 4 write failed.
