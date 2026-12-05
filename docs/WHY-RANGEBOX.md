# Why RangeBox exists

RangeBox is the learner's workspace: a browser-delivered Linux desktop with the
tools already installed. It is not the lab target; it is where the learner stands
while working on the target.

Most cyber ranges assume the learner brings a workstation: Kali installed, VPN
configured, browser extensions, Burp, a terminal, and the utilities the exercise
expects. Every one of those assumptions is a reason a learner cannot start, and a
support ticket before the first exercise.

## What it replaces

| Without RangeBox | With RangeBox |
|---|---|
| Install a VM or dual-boot Kali | Open a browser tab |
| Configure a VPN client | Click Launch; the platform handles access |
| Install and configure tooling | Tools are pre-installed and versioned |
| Different OS versions across the class | One image for everyone |
| "It works on my laptop" support threads | One environment to debug |
| Setup eats the first session | The first session is the first exercise |

## Pedagogical reasons

1. **Time on task.** The first 30 minutes go to the exercise, not to installation.
2. **A consistent environment.** The instructor can say "run this" and mean the
   same thing for every learner.
3. **Safe failure.** The desktop is disposable. A learner can break it, reload it,
   and try again without losing completed work.
4. **Equity.** A learner on a five-year-old laptop with 8 GB of RAM gets the same
   tools as one on a workstation.
5. **Privacy.** Work happens in the institution's environment; there is no
   requirement to install monitoring or agents on a personal device.

## Operational reasons

- **One image to patch and test**, not one per learner.
- **Capacity is measurable**: desktops are counted, limited, and expired.
- **No direct VNC exposure.** The backend proxies the connection; the desktop is
  never published to the network.
- **Isolation is explicit.** A standalone desktop cannot reach a lab network; an
  exercise desktop reaches only that session's network.

## What RangeBox is not

- **Not the target.** The target is the machine or service the exercise is about.
- **Not persistent storage.** Treat the desktop as ephemeral; save evidence into
  the platform, not onto the desktop.
- **Not a VDI product.** It exists to run exercises, not to replace a desktop
  fleet.

## When not to use it

- A lab that only needs a terminal can use the terminal panel.
- A lab that intentionally teaches workstation setup should not hide that work.
- Very large cohorts should be planned against capacity, not assumed: see
  [RangeBox capacity](RANGEBOX-CAPACITY.md).

## The one-sentence version

RangeBox removes the workstation requirement, so the first lesson is the
exercise instead of the setup.
