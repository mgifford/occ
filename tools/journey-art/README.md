# Journey illustration authoring

Source package: the supplied OCC patient-journey artwork.

- `journeys.json` — authoring metadata for the 14 scenes.
- `generate.py` — regenerates the system-theme SVGs, explicit light/dark variants and
  `data/journey-illustrations.json`; writes a standalone QA gallery to this directory.
- Output is **not** a site build. Rebuild the site separately with `python3 tools/build.py`.

Run only when intentionally changing the artwork:

```sh
python3 tools/journey-art/generate.py
```

Do not treat generated artwork as evidence or patient testimony. The single pilot page
`journeys/multiple-conditions.html` must be reviewed before generating the remaining pages.
