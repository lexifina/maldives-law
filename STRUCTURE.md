# Structure

The law of the Maldives, in Dhivehi as mvlaw.gov.mv publishes it: the Constitution in `constitution/`, every statute
(ޤާނޫނު, Law No. <n>/<year>) in `laws/`, and a few shared folders and files.

## Top-level folders

- `constitution/`: the Constitution of the Republic of Maldives, one file per article (`constitution/art-109.md`),
  with its schedules (`schedule-1.md` to `schedule-3.md`), chapter headings named by the article they precede
  (`chapter-001.md`) and `notes.json`.
- `laws/`: one folder per statute (174), named by its act id:
  - `laws/penal-code/`, `laws/contract-act/`, `laws/companies-act/` and `laws/family-act/`: one file per article
    (`laws/penal-code/art-0010.md`), with chapter headings (`chapter-0010.md`) and the items the site prints without an
    article number as numbered extras of the article before them (`art-0010-x01.md`);
  - `laws/law-<id>/text.md`: the other 170 statutes, one file each, by the act's number on mvlaw.gov.mv
    (`laws/law-109/text.md` is the Employment Act, Law No. 2/2008, at mvlaw.gov.mv/en/legislations/109).
- `data/`: tables the tools read and write (`versions.json`, `laws.csv`, `commits.csv`, `parts.json`, `repo.json`,
  `paths.json`) and the README charts.
- `tools/`: the build, append and check scripts; `tools/on.py` reads an act on a given day.
- `vulnerabilities/` and `visualisations/`: placeholders, each with a `README.md`.

Each folder's `README.md` lists its provisions, their files and how often each changed.

Until 2026-12-17 every statute folder was at the top of the repository (`penal-code/`, `law-109/`). The commit
`Layout: every statute in laws/ (data/paths.json)` moved them, file for file, with no change to any text, and added
`data/paths.json`, which maps every act id to its folder. Commits before it hold the old paths:
`git log --follow laws/law-109/text.md` follows a file across the move, and `tools/on.py` takes an act id or folder
and reads either layout.

## Top-level files

- `README.md` (Dhivehi) and `README.en.md` (English): what the repository holds and the commands.
- `REPRODUCE.md`: how the history was built, every act with its versions.
- `corpus.json` and `jurisdiction.json`: describe the corpus for tools that read several Lexifina law repositories.
- `LICENSE`: the terms.

## Reading an act

    python tools/on.py 2016-01-01 constitution art-109
    python tools/on.py 2026-01-01 law-109
    python tools/on.py 2026-01-01 laws/penal-code art-0010
