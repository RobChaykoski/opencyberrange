# Release 5.65.54 deliverables

Date: 13 December 2026

A learner who arrives while every RangeBox is in use now waits for a slot
instead of being told "Unavailable".

## What changed

- **Backend** (`routers/rangebox.py`): the standalone launch re-checks capacity
  inside `rangebox_spawn_lock` every second for up to **20 s**, then answers
  `503` with `Retry-After: 5` and `{message, in_use, max, retry_after}`. A
  missing desktop image still fails immediately with `409` rather than waiting.
- **Frontend** (`views/RangeBoxHome.vue`): a refused launch no longer disables
  the button. The page shows "All RangeBoxes are in use (8 of 8). Trying again
  in 5s.", counts down, retries up to three times, and offers **Try now**; the
  timer clears on success and on unmount.

## Tests

`tests/test_rangebox_launch_wait.py` drives the handler with a fake manager and a
fake clock: a slot freeing mid-wait succeeds after two one-second retries, an
exhausted wait returns the 503 payload and `Retry-After`, and a missing image
fails at once. The route's slowapi decorator requires a real `Request`, so the
tests call the wrapped handler; the limiter itself is not covered.

`MAX_CONCURRENT_RANGEBOXES` is derived from live free memory, so filling the pool
on a shared host is not a safe test — the fake-manager tests replace that.

## Known gap

The lab launch path still degrades silently when capacity is reached: the lab
starts without a RangeBox (`rangebox_disabled = True`). Whether it should wait
too is a separate decision, recorded in the bootstrap.

## Deployment

No migration (Alembic stays at `0081_webauthn`); no lab images.
