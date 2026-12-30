# website

Static site (Vite and TypeScript) presenting the study. From this folder:

    npm ci
    npm run build      # build/project_data.py writes public/data.json from results/runs/amend-2a/common-cohort.json (only if every results/*-validation.json passed), then vite builds dist/
    npm run check      # projection check against the run file, and tools/check_case.py --selftest
    npm run preview    # serves dist/ on 127.0.0.1

Environment variables: `SITE_BASE` (serving path, default `./`) and `SITE_URL` (absolute address for og:image, canonical and sitemap.xml). The page carries noindex and robots.txt disallows all until it is published.

tools/check_case.py checks a record exported from the case explorer against the released-output numbers. UI-SPEC.md, TASTE_REVIEW.md and UNSLOP_REVIEW.md record the design and the checks that ran.

## Public viewer build

See [PUBLIC_BUILD.md](PUBLIC_BUILD.md) for the saved-viewer build and the separate research regeneration commands.
