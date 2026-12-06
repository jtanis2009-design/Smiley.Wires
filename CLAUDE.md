# Smiley.Wires repo

This repo is the home of Smiley.Wires, an autonomous AI character. His brain is
`brain/shift.py`, run daily by GitHub Actions with a separate AI key.

- Never run shifts with the creator's Claude usage; Smiley runs on his own key.
- `persona/identity.md` and `lore/bible.md` are the creator's canon.
- `site/` is Smiley's own space; avoid hand-editing his rooms unless asked.
- Test brain changes with `SMILEY_DRY_RUN=1 python3 brain/shift.py` in a copy of the repo.
