# Humanizer release scope

This update clarifies eight static headings/instructions and one runtime loading message. Numerical claims and the saved data.json bytes remain unchanged. It adds no model inference, bootstrap, simulation or new research execution.

The full npm run build data-generation step currently fails because the historical PROTOCOL.md digest in extension-validation.json does not match the public PROTOCOL.md. That failure is retained. No hash guard, validation record, protocol, historical MANIFEST.sha256 or saved result was rewritten to make it pass.

For this copy-only frontend release, dependencies were installed from the unchanged lockfile. From website/, the frontend was built with SITE_BASE=/ and SITE_URL=https://harsh-monitor-comparison-study.dhruv249983.chatgpt.site using ./node_modules/.bin/vite build, retaining the existing public/data.json. npm run check passed its every-field comparison against the saved result files and the case checker self-test. This does not establish fresh historical-input or scientific validation. Unrelated generated404/sitemap changes were removed to preserve their baseline bytes.

Current publication bytes are listed in RELEASE_FILES.sha256. The older MANIFEST.sha256 remains a historical package record. Targeted local and hosted browser/download checks are recorded separately; full manual accessibility and performance reviews remain open. Scientific and third-party attributions are retained. No outreach was sent.

A separate saved-projection check used the exact original archive read-only: all 22 recorded input-hash occurrences matched. The unchanged projector ran with its original hash guards, its package root set to the original package and its output redirected to a separate validation file. That output matches public/data.json and dist/data.json byte for byte. This verifies saved projection and input integrity; it does not rerun the scientific experiment or make the standalone public build pass.
