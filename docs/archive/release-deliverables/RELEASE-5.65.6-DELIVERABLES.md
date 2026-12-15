# Release 5.65.6 deliverables

Date: 2026-12-05

A RangeBox terminal fix. No platform API, schema, or backend change.

## What ships

| Change | File |
|---|---|
| `clear` erases the scrollback as well as the screen, so a cleared terminal stays cleared in xfce4-terminal | `RangeBox/Dockerfile` |
| The login banner prints once per container instead of once per terminal | `RangeBox/Dockerfile` |

### Why the stock behaviour failed

`clear` from ncurses emits `ED2` (erase display), which clears the visible screen
but leaves the saved lines. xfce4-terminal keeps that scrollback, so a learner
scrolls up and the previous output — including the banner — is still there.

The replacement in `/usr/local/bin/clear` emits `ESC[H ESC[2J ESC[3J`: home,
erase display, erase saved lines. It wins on `PATH` for bash and zsh without an
alias, and it affects only interactive terminals.

The banner previously keyed off `_RANGEBOX_BANNER_SHOWN`, an environment
variable per shell, so every new terminal repainted it. It now keys off
`/tmp/.rangebox_banner_seen`, which lives for the container.

## Verification

| Check | Result |
|---|---|
| `supply_chain.py --check` | OK, 894 files / 223 labs |
| Image build | `opencyberrange/rangebox:full` rebuilt on development and a shell checked inside the container |
| Platform | `/api/version` 5.65.6, health unchanged |

## Not included

- No platform schema or API change. Alembic remains `0080_beginning_level_names`.
- Production RangeBox rebuild is held until the image cache is pruned; the host
  has 43 GB free and a full build is 9.75 GB plus intermediates.

## Deployment

Production runs 5.65.5 when this patch is cut. Rollback is `pre-v5.65.6` for the
platform images; RangeBox rolls back by rebuilding from the previous tag.
