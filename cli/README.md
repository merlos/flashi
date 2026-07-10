# Flashi

A gamified mobile app for learning languages using flashcards. Flashi helps you generate vocabulary, translations, pictograms, and audio pronunciations using AI.

## Installation

```bash
# Install with pip
pip install flashi

# Or install with uv
uv pip install flashi
```

## Quick Start

```bash
# Initialize a new project
flashi init ~/my-languages

# Enter the project directory
cd ~/my-languages

# Generate 50 new vocabulary words using AI
flashi new 50

# Translate all words to Spanish
flashi translate --lang es

# Generate pictogram images
flashi paint

# Generate audio pronunciations for Spanish
flashi speak --lang es

# Run everything in one command
flashi update

# Start the HTTP server to preview content
flashi serve
```

## Global Options

All commands support `--verbose` / `-v` for debug logging:

```bash
flashi --verbose doctor
flashi translate --verbose
flashi -v new 10
```

## Commands

### `flashi init <folder>`

Creates a new flashi project with default templates.

Initializes the folder structure:
```
<folder>/
├── config.yaml          # LLM configuration
├── words.csv            # Vocabulary words (1,600 pre-populated)
└── dist/
    ├── langs.csv        # Target languages (en, es, fr, de)
    ├── categories.csv   # 20 categories (vehicles, food, home, ...)
    └── levels.csv       # 4 difficulty levels
```

**Examples:**
```bash
flashi init ~/projects/my-cards
flashi init ./spanish-vocab
```

### `flashi new <count>`

Generates new vocabulary words using the configured LLM.

Reads existing categories, levels, and words for context. The LLM generates unique words, which are deduplicated and appended to `words.csv`.

**Examples:**
```bash
flashi new 50
flashi new 100
```

### `flashi translate [--force] [--lang <lang>]`

Translates words into target languages.

Loads `words.csv` and generates translations for each language in `dist/langs.csv`. Outputs to `dist/<lang>/dictionary.jsonl` in JSONL format with fields: `word`, `category_code`, `level_code`, `genre`, `translation`, `translation_with_article`.

**Options:**
- `--lang <lang>` — Only translate for this language (e.g. `es`, `fr`, `de`)
- `--force` — Regenerate all translations, ignoring existing ones

**Examples:**
```bash
flashi translate
flashi translate --lang es
flashi translate --force --lang fr
```

### `flashi paint [--force]`

Generates pictogram images for words.

For each word without an existing image (or all with `--force`), generates an image using the `pictogram_prompt` from `words.csv` combined with the `base_prompt` from `config.yaml`. Saves as `dist/images/<word>.webp`.

**Options:**
- `--force` — Regenerate all images

**Examples:**
```bash
flashi paint
flashi paint --force
```

### `flashi speak [--force] [--lang <lang>]`

Generates audio pronunciations for translated words.

Uses translations from `dist/<lang>/dictionary.jsonl` to generate audio files at `dist/<lang>/audio/<word>.mp3`.

**Options:**
- `--lang <lang>` — Only generate audio for this language
- `--force` — Regenerate all audio files

**Examples:**
```bash
flashi speak
flashi speak --lang es
flashi speak --force --lang fr
```

### `flashi update [--force] [--lang]`

Runs `translate`, `speak`, and `paint` in sequence.

A convenience command that performs all generation steps. Translations are generated first (needed for audio), followed by audio and images.

**Examples:**
```bash
flashi update
flashi update --force
flashi update --lang es
```

### `flashi doctor`

Tests LLM connectivity and configuration.

Loads `config.yaml`, then makes a simple request to each configured LLM endpoint (text, pictures, audio) to verify they are reachable and responding correctly. Displays the provider/model and base URL for each service.

**Examples:**
```bash
flashi doctor
flashi doctor --verbose   # Show debug logs
```

### `flashi serve`

Starts a local HTTP server serving the `dist/` directory.

Access generated content at `http://localhost:8000`. Images are at `/images/<word>.webp`, audio at `/es/audio/<word>.mp3`, and dictionaries at `/es/dictionary.jsonl`.

**Examples:**
```bash
flashi serve
```

## Configuration

`config.yaml` is created during `flashi init` and has three sections:

```yaml
text:
  model: qwen3.6:35b
  base_url: http://localhost:11434
  api_key: null

pictures:
  model: sdnext
  base_url: http://localhost:7860
  api_key: null
  base_prompt: "A simple flat vector illustration suitable for a flashcard app, white background, no text: "
  provider: openai

audio:
  model: tts-1
  base_url: https://api.openai.com/v1
  api_key: null
  voice: alloy

  # Per-language audio overrides (optional)
  languages:
    es:
      voice: af_heart
    fr:
      model: tts-1-hd
      voice: alloy
```

Each section configures an OpenAI-compatible API endpoint. The `provider` field (used by pictures) tells litellm which provider API format to use for image generation. Set `api_key` if required by your provider.

**Per-language audio overrides:** The `audio.languages` section lets you customize voice, model, base_url, api_key, and provider per language. When running `flashi speak --lang es`, the language-specific settings merge on top of the base audio config. Any field not specified in the language override falls through to the base config.

## File Formats

### `words.csv`

| Column | Description |
|--------|-------------|
| `word` | English slug (e.g. `car`) |
| `category_code` | Category from `dist/categories.csv` |
| `level_code` | Level from `dist/levels.csv` |
| `pictogram_prompt` | Short description for image generation |

### `dist/<lang>/dictionary.jsonl`

JSONL format (one JSON object per line):

```json
{"word": "car", "category_code": "vehicles", "level_code": "beginner", "genre": "masculine", "translation": "coche", "translation_with_article": "el coche"}
```

## Architecture

Flashi uses `litellm` to communicate with OpenAI-compatible LLM endpoints for:

- **Text generation** — Word generation, translations
- **Image generation** — Pictogram creation (via OpenAI-compatible image APIs)
- **Audio generation** — Text-to-speech (via OpenAI-compatible TTS APIs)

Prompt templates are stored in `src/flashi/templates/prompts/` and can be customized.

## Development

```bash
# Clone and install
git clone <repo>
cd flashi/cli

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in editable mode with dev dependencies
pip install -e .
pip install pytest pytest-cov

# Run tests
python3 -m pytest tests/ --cov=flashi

# Run a specific test file
python3 -m pytest tests/test_translate.py -v
```
