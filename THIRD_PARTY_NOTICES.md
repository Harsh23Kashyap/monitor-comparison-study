# Third-party notices

## Bundled in the website (website/dist)

- Petrona, by Ringo R. Seeber, SIL Open Font License 1.1, through the npm package @fontsource-variable/petrona 5.3.1 (https://github.com/google/fonts/tree/main/ofl/petrona).
- Atkinson Hyperlegible Next, by the Braille Institute, Applied Design Works, Elliott Scott, Megan Eiswerth and Letters From Sweden, SIL Open Font License 1.1, through @fontsource-variable/atkinson-hyperlegible-next 5.3.1 (https://github.com/google/fonts/tree/main/ofl/atkinsonhyperlegiblenext).
- Lucide icons (download, play, pause, rotate-ccw, sun, moon, shield-check, refresh-cw, file-check-corner), lucide-static 1.68.0, ISC licence (https://lucide.dev). The SVG paths are inlined in website/index.html.

## Used to build, not bundled

- Vite 7 and TypeScript 5 (MIT and Apache-2.0), dev dependencies in website/package.json.
- Python environment, installed from PyPI by uv (environment/uv.lock), not bundled: numpy and scipy (BSD-3-Clause), pytest (MIT). The upstream repository's own pins, present only so its scorer imports unchanged: litellm (MIT), fire (Apache-2.0), rich (MIT), PyYAML (MIT), python-dotenv (BSD-3-Clause), termcolor (MIT), tqdm (MPL-2.0 and MIT), plus their transitive dependencies (62 packages in all).

## Used as design guidance, not copied

- Local rerun environment, installed from PyPI by uv (environment/mlx/uv.lock), not bundled: mlx 0.32.5 and mlx-lm 0.32.2 (MIT, Apple), numpy and scipy (BSD-3-Clause). The CoT-Guard weights (Hugging Face CoT-Guard/cot-guard-4b-rl, no licence stated) are read from the local cache and not redistributed.
- The unslop sign list and token guide used for the design review in website/UNSLOP_REVIEW.md: Damir Sokolovsky, CC BY 4.0. Credited here; no text or code from it is included in the site.
- The tasteskill kit (MIT) ran its checker and gate over the built page; none of its files are bundled.

## Research artifacts

- CoT-Guard repository, https://github.com/nirav0999/CoT-Guard at commit 94127592407a5d7f70c075d2c85639ffd69a2430: MIT LICENSE file (source files carry Apache-2.0 SPDX headers). Its scorer functions were called during re-scoring; no file is copied into this package's public files.
- Released monitor outputs (the results archive linked from that README): no licence stated, so only derived counts and statistics are published.
