# Release 5.61.4 deliverables

Release date: **2026-11-29**  
Tag: `v5.61.4`  
Base: `v5.61.3`

## Delivered

| Item | Evidence |
|---|---|
| SWOCTS RangeBox wallpaper | `RangeBox/ocr-wallpaper.png` regenerated at 1920x1080: SWOCTS mark centred on a dark navy glow with a hairline anchor. |
| Fast image refresh | `RangeBox/branding.Dockerfile` and `scripts/build-rangebox-branding.sh` replace the wallpaper in an existing `opencyberrange/rangebox:lite` image without rebuilding the Kali tool layer. |
| Canonical build | `RangeBox/Dockerfile` still bakes the same asset for clean installs. |
| Supply chain | Lock extended to **150 files**, including the RangeBox Dockerfiles, wallpaper, and build script; signed. |

## Deployment step

After the platform deploy, run on each host:

```bash
cd /path/to/opencyberrange
bash scripts/build-rangebox-branding.sh
```

Running RangeBox containers keep the old wallpaper until relaunched.

## Verification

- 223 labs and all generated artifacts unchanged.
- Backend/frontend unchanged from 5.61.3.
- Alembic unchanged: `0070_lab_submissions`.
- Supply chain: 150 files, 223 lab hashes; signed lock verified.

## Residual

- 18 labs still need re-attestation after content changes; list in
  `docs/COMPETENCY-REVIEW-GUIDE.md`.
- The Ubuntu and REMnux boxes keep their own wallpapers; only the Kali
  RangeBox is branded.
