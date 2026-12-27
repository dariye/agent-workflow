# tally rules

## Reports

- `tally export` writes CSV or Markdown as plain files, with no database and no server (§1).
- `tally export` never overwrites an existing file unless the user passed `--overwrite` and confirmed it (or passed `--yes` in a script). Without the flag, an existing target makes export stop with exit code 3 and say which file is in the way (§2).

## Scripts

- Scripts can rely on exit codes: 0 ok, 2 bad arguments, 3 target exists, 4 write failed.
