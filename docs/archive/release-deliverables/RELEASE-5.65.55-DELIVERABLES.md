# Release 5.65.55 deliverables

Date: 13 December 2026

A learner who arrives while every RangeBox is busy now gets a **place in line**
instead of a countdown that may end in refusal.

## The queue

- **Service** (`services/rangebox_queue.py`): FIFO by join time, one ticket per
  learner, only the head may launch, a 60-second reservation so an admitted
  learner cannot lose the slot, a bound of ten with a truthful refusal, and a
  15-minute ticket TTL so an abandoned page cannot stall the line. Valkey/Redis
  by default (same URI as the login throttle); in-process store for development.
- **Endpoints**: `GET`, `POST`, `DELETE /rangebox/standalone/queue`.
- **Launch gate**: a queued learner who is not the head receives `409` with their
  position and estimate instead of racing for a freed slot; a successful launch
  leaves the line and hands the slot on. The 20-second bounded hold still covers
  the case where nobody is queued.

## The page

On `409` with `queued: true`: *"You are 3rd in line — about 4 minutes"*, a poll
every three seconds, *"You are next in line. Launching now…"* when admitted,
automatic launch, and a **Leave the line** action. Leaving the page withdraws the
ticket.

## Tests

Twelve: order, one ticket per learner, head-only admission, hand-off, reservation
clearing, the bound, age-out, the route's 409-with-position, and the earlier
hold tests (freed mid-wait succeeds, exhausted wait refuses with `Retry-After`,
missing image fails immediately).

**Not covered**: the visual line state in a browser, and any live pool squeeze —
both require filling the RangeBox pool on a shared host.

## Deployment

No migration (Alembic stays at `0081_webauthn`); no lab images.
