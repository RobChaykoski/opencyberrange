# Release 5.61.3 deliverables

Release date: **2026-11-29**  
Tag: `v5.61.3`  
Base: `v5.61.2`

## Delivered

| Item | Evidence |
|---|---|
| EICAR flag source fixed | The lab declared a flag-render plan that wrote a session flag to `/tmp/samples/flag.txt` on the evidence server, while `samples.zip` was built at image build time with the static flag. The archive and the grader disagreed. The render plan is removed; the static archive flag is what the grader expects. |
| EICAR hint corrected | Replaced `<target-ip>` with an uppercase placeholder and a "replace this" instruction; pasting the angle brackets made bash redirect stdin and curl report "no URL specified". Stopped promising `clamscan` where the image does not ship it. |
| Review guide | EICAR added to the post-sign-off drift list (18 labs). |

## Verification

- 223 lab definitions validate; manifests, contracts, outcomes, and queue current.
- Flag exposure: 0 leaked answers.
- Counts unchanged; topology contract clean.
- Backend and frontend unchanged from 5.61.1/5.61.2.
- Alembic unchanged: `0070_lab_submissions`.
- Supply chain: 146 files, 223 lab hashes; signed lock verified.

## Residual

- The EICAR lab contract joins the stale list; re-attest it with the other 17.
- Other guided labs still use `<target_ip>`-style placeholders. Replace them in
  the content pass; each change marks that lab stale.
