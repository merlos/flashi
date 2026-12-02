# Flashi

Flashi is a language-learning flashcard project with AI-generated vocabulary, translations, pictograms, and audio pronunciations.

## Repository overview

| Directory | Purpose | Documentation |
| --- | --- | --- |
| [`cli/`](cli/) | Python CLI for generating and serving learning content. | [CLI README](cli/README.md) |
| [`webapp/`](webapp/) | Static React app for browsing and playing flashcards. | [Web app README](webapp/README.md) |
| [`data/`](data/) | Learning content project; generated assets live in `data/dist/`. | [CLI file formats](cli/README.md#file-formats) and [web app data configuration](webapp/README.md#configure-data) |

## Getting started

- **Generate content:** follow the [CLI installation](cli/README.md#installation), [quick start](cli/README.md#quick-start), and [configuration](cli/README.md#configuration) guides.
- **Run the flashcard app:** see [requirements](webapp/README.md#requirements), [local setup](webapp/README.md#run-locally), and the [CLI workflow](webapp/README.md#cli-workflow).
- **Deploy the app:** see [build and preview](webapp/README.md#build-and-preview) and [GitHub Pages deployment](webapp/README.md#github-pages).

## Development

See [CLI development](cli/README.md#development) for Python setup and tests, and [web app quality checks](webapp/README.md#quality-checks) for linting, tests, and builds.
