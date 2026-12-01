# PDF 2 Q&A

Automatically generate question-answer datasets from PDF documents using an LLM API: Anthropic (Claude), OpenAI, Google Gemini, or any OpenAI-compatible server. Useful for creating training data, study materials, or fine-tuning datasets.

## Features

- **Extract text from PDFs** — handles multi-page documents with intelligent paragraph-aware chunking
- **Generate Q&A pairs** — asks the model for contextually relevant questions and answers
- **Several providers** — Anthropic, OpenAI, Gemini, and OpenAI-compatible servers (Ollama, LM Studio, OpenRouter, Groq, ...)
- **Distributed question generation** — evenly distributes questions across PDF chunks for balanced coverage
- **Merge multiple PDFs** — combine several PDF files into a single document before processing
- **CSV export** — outputs a clean dataset with question and answer columns

## Agensi skill

This project is also published as a Claude skill on Agensi: **[agensi.io/skills/pdf2qa](https://www.agensi.io/skills/pdf2qa)**.

The skill packaging lives in [`skill/pdf2qa/`](skill/pdf2qa/) (SKILL.md, standalone scripts, references). It is a separate copy of the scripts, so changes made here must be copied there by hand.

### Project vs skill

Both versions produce the same CSV, support the same providers and use the same Q&A logic and fixes. They differ in how they are configured and run:

| | Project (this repo) | Skill (`skill/pdf2qa/`) |
|---|---|---|
| Entry points | `pdf2qa.py`, `onepdf.py` | `scripts/pdf2qa.py`, `scripts/merge_pdfs.py` |
| Configuration | `.env` file and environment variables (`PDF_PATH`, `NUM_QUESTIONS`, `OUTPUT_PATH`, provider variables) | Command-line flags and environment variables only. Never reads `.env`. |
| Provider and model | Same resolution rules (see [Providers](#providers)). `LLM_MODEL` or `ANTHROPIC_MODEL` optional; per-provider defaults. | Same resolution rules and defaults. |
| `MAX_TOKENS` / `CHUNK_SIZE` | `--max-tokens` / `LLM_MAX_TOKENS`; `CHUNK_SIZE` constant in `pdf2qa.py` | Flags: `--max-tokens`, `--chunk-size` |
| Dry run | Not available | `--dry-run` shows provider, chunks, question distribution and approximate token counts, with no API calls |
| Existing output file | Overwritten without warning | Refused unless `--overwrite` is given |
| Merge tool | `onepdf.py`: constants at the top of the file, depends on `pypdf` and `tqdm` | `merge_pdfs.py`: flags (`--input-dir`, `-o`, `--sort`, `--overwrite`), depends on `pypdf` only |
| Console output | Unicode symbols and arrows | Plain ASCII |
| Dependencies | `requirements.txt` (all SDKs, plus `python-dotenv`, `tqdm`) | Only the SDK of the provider you use, plus `pdfplumber`, and `pypdf` for merging |
| Packaging | Plain repository | Self-contained folder with `SKILL.md`, references and template, shared through Agensi |

Use the project if you run it yourself with a `.env` file. Use the skill if you want to run it through Claude with the steps and checks in `SKILL.md`.

## Installation

1. Clone the repository:
```bash
git clone https://github.com/mttpzz/pdf2qa.git
cd pdf2qa
```

2. Install dependencies (Python 3.10+):
```bash
pip install -r requirements.txt
```

3. Set up your environment variables:
```bash
cp .env.example .env
# Edit .env: uncomment the key you use and paste your real key
```

## Configuration

Create a `.env` file (see `.env.example`). Set only the keys you use, and do not leave placeholder values in `.env`: a placeholder counts as a real key. If several keys are set, the first one in the order below is used.

```
ANTHROPIC_API_KEY=your-anthropic-key-here
PDF_PATH=dataset.pdf
NUM_QUESTIONS=5000
OUTPUT_PATH=dataset.csv
```

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | one key is required | — | Anthropic key ([Console](https://console.anthropic.com)) |
| `OPENAI_API_KEY` | one key is required | — | OpenAI key ([Platform](https://platform.openai.com)) |
| `GEMINI_API_KEY` or `GOOGLE_API_KEY` | one key is required | — | Google Gemini key ([AI Studio](https://aistudio.google.com)) |
| `LLM_PROVIDER` | no | auto-detected | `anthropic`, `openai`, `gemini` or `openai-compatible` |
| `LLM_MODEL` | no | per-provider default | Model ID (see [Providers](#providers)) |
| `LLM_BASE_URL` | for `openai-compatible` | — | Server URL, e.g. `http://localhost:11434/v1` |
| `LLM_API_KEY` | no | — | Key for an `openai-compatible` server that needs one |
| `LLM_MAX_TOKENS` | no | `16000` | Max output tokens per API call |
| `ANTHROPIC_MODEL` | no | — | Legacy: used only when the provider is Anthropic and `LLM_MODEL` is empty |
| `PDF_PATH` | no | `dataset.pdf` | Input PDF |
| `NUM_QUESTIONS` | no | `5000` | Target number of Q&A pairs |
| `OUTPUT_PATH` | no | `dataset.csv` | Output CSV |

Environment variables are overridden by command-line arguments (see [Usage](#usage)).

### Providers

The program picks the provider in this order:

1. `--provider` on the command line, if given.
2. `LLM_PROVIDER`, if set.
3. Otherwise the first provider whose key is set: **Anthropic > OpenAI > Gemini**.

`openai-compatible` is never chosen automatically: it needs `LLM_PROVIDER=openai-compatible` (or `--provider`) and `LLM_BASE_URL`.

Before any API call, the program prints the provider it chose, the model, and the other key variables it found. Key values are never printed. Because the choice decides which company receives your document text, check this line on every run.

| Provider | Key variable | Default model | Notes |
|----------|--------------|---------------|-------|
| `anthropic` | `ANTHROPIC_API_KEY` | `claude-haiku-5-5` | |
| `openai` | `OPENAI_API_KEY` | `gpt-6-luna` | Uses `max_completion_tokens` |
| `gemini` | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | `gemini-3.5-flash-lite` | |
| `openai-compatible` | `LLM_API_KEY` (optional) | none: set `LLM_MODEL` | Uses `max_tokens`, which most local servers expect |

Default model IDs are a snapshot. Override them with `LLM_MODEL` or `--model` when they change.

### Customization

`CHUNK_SIZE` is a constant at the top of `pdf2qa.py`:

```python
CHUNK_SIZE = 10_000             # Text chars per chunk (smaller = more focused, slower)
```

**Note on CHUNK_SIZE:** Smaller chunks (5000) = more focused Q&A, more API calls. Larger chunks (20000) = broader context, fewer calls.

**Note on MAX_TOKENS:** Each chunk asks for a JSON array of Q&A pairs in a single response. If the response is cut off by the output limit (`LLM_MAX_TOKENS` or `--max-tokens`), the chunk is skipped. Keep roughly 10–40 pairs per chunk. Some models have a lower output cap than the default: lower the limit if the provider rejects the request.

### Pricing

**This tool incurs API costs.** Each PDF chunk generates an API call. Costs depend on the provider and the model you choose; check the pricing page of your provider.
- Anthropic: [Console usage](https://console.anthropic.com/account/usage)

Use `CHUNK_SIZE` and `NUM_QUESTIONS` to control costs.

## Usage

### Generate Q&A from a PDF

```bash
python pdf2qa.py [pdf-file] [num-questions] [-o output.csv] [--provider NAME] [--model ID] [--base-url URL] [--max-tokens N]
```

Example:
```bash
python pdf2qa.py document.pdf 100
python pdf2qa.py document.pdf 100 -o results.csv
python pdf2qa.py document.pdf 100 --provider openai --model gpt-6-luna
```

All arguments are optional. Omitted arguments fall back to `PDF_PATH`, `NUM_QUESTIONS` and `OUTPUT_PATH` from the environment (or their defaults).

This will:
1. Choose the provider (see [Providers](#providers))
2. Extract all text from `document.pdf`
3. Split text into chunks
4. Generate 100 question-answer pairs using the chosen model
5. Save results to the output CSV with columns: `question`, `answer`

**Note:** If the output CSV already exists, it will be overwritten.

### Merge multiple PDFs

```bash
python onepdf.py
```

This script:
1. Finds all PDF files in the `pdf/` directory
2. Merges them by name (or by modification date)
3. Saves the combined result as `dataset.pdf`

You can customize the sort order and output path by editing the variables at the top of `onepdf.py`:
- `FOLDER` — directory to scan for PDFs
- `OUTPUT` — output file path
- `SORT_BY` — sort by `"name"` (alphabetic) or `"mtime"` (modification date)

## Output

The output CSV contains two columns:

| question | answer |
|----------|--------|
| What is the main topic of this document? | The document discusses... |
| How does the system work? | The system operates by... |

Cells that start with `=`, `+`, `-` or `@` are prefixed with `'` so spreadsheet apps do not run them as formulas.

### Source Language

The prompt asks for pairs in JSON format. The script accepts these field names:
- English: `question`, `answer`
- Italian: `domanda`, `risposta`

Example (Italian response):
```json
[
  {"domanda": "What is the main topic?", "risposta": "The document discusses..."},
  {"question": "What is the main topic?", "answer": "The document discusses..."}
]
```

Both are exported to the CSV with the field names normalized to `question`/`answer`.

## Performance & Time Estimates

Processing time depends on PDF size and API latency:
- **10-page PDF, 100 questions:** ~1–2 minutes
- **50-page PDF, 500 questions:** ~5–10 minutes
- **100+ pages:** 15+ minutes (chunks are processed sequentially)

Each chunk = one API call. Reduce `NUM_QUESTIONS` or increase `CHUNK_SIZE` to speed up processing.

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `[ERROR] File not found: ...` | PDF path wrong or file missing | Check `PDF_PATH` or pass the PDF as the first argument |
| `[ERROR] No API key found. Set one of: ...` | No provider key in the environment | Add the key of your provider to `.env` |
| `[ERROR] Provider 'x' selected, but none of these are set: ...` | `LLM_PROVIDER` or `--provider` names a provider without its key | Add that provider's key, or change the provider |
| `Other API keys are also set: ...` (notice, not an error) | More than one key is set | Check the chosen provider is the one you want; set `LLM_PROVIDER` to choose |
| `[WARN] The base URL is not HTTPS` | `LLM_BASE_URL` starts with `http://` and the host is not local | Use `https://`, or a local address. Otherwise the document text and the key travel unencrypted. |
| `[ERROR] SDK for 'x' is not installed` | Provider SDK missing | Run the `pip install` command shown in the message (or `pip install -r requirements.txt`) |
| `[ERROR] No model set` / `needs a base URL` | `openai-compatible` without model or URL | Set `LLM_MODEL` and `LLM_BASE_URL` |
| `[ERROR] First API call failed` | Wrong model name, wrong key, or output limit rejected | Check the model ID and key; lower `LLM_MAX_TOKENS` if the provider rejects the limit |
| `[WARN] Chunk N: API error` | One request failed | Chunk skipped; the rest is still saved |
| `[WARN] ... response not parseable` | Model returned invalid JSON | Chunk skipped; the rest is still saved. Use a stronger model, or raise `LLM_MAX_TOKENS` if frequent. |
| `[WARN] ... no text in response` | Response had no text (e.g. hit the output limit while thinking) | Chunk skipped. Raise `LLM_MAX_TOKENS`. |
| `[ERROR] No text extractable from PDF` | PDF is image-only (scanned) | Use OCR first (e.g., Tesseract, Pytesseract) |
| `[ERROR] No Q&A pairs generated` | All chunks failed | No CSV is written. Check the PDF, the key and the model; try a smaller `CHUNK_SIZE` |
| `UnicodeEncodeError` on Windows when output is redirected | Console encoding is not UTF-8 | Run with `PYTHONIOENCODING=utf-8` |
| API timeout / rate limits | Too many simultaneous requests | Retry later, or lower `NUM_QUESTIONS` |

## Notes

- Questions generated based solely on PDF content — no external information invented
- Answers limited to 3-4 sentences for conciseness
- Skipped chunks logged as warnings; partial dataset still exported
- Processing time scales linearly with questions requested
- Verify generated dataset quality before fine-tuning — sample a few Q&A pairs manually

## Requirements

- Python 3.10+
- An API key for at least one provider: Anthropic, OpenAI, Google Gemini, or an OpenAI-compatible server
- Dependencies listed in `requirements.txt` (pinned versions)

## License

MIT — see [LICENSE](LICENSE).
