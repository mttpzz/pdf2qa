# PDF 2 Q&A

Automatically generate question-answer datasets from PDF documents using Claude AI. Useful for creating training data, study materials, or fine-tuning datasets.

## Features

- **Extract text from PDFs** — handles multi-page documents with intelligent paragraph-aware chunking
- **Generate Q&A pairs** — uses Claude API to create contextually relevant questions and answers
- **Distributed question generation** — evenly distributes questions across PDF chunks for balanced coverage
- **Merge multiple PDFs** — combine several PDF files into a single document before processing
- **CSV export** — outputs a clean dataset with question and answer columns

## Agensi skill

This project is also published as a Claude skill on Agensi: **[agensi.io/skills/pdf2qa](https://www.agensi.io/skills/pdf2qa)**.

The skill packaging lives in [`skill/pdf2qa/`](skill/pdf2qa/) (SKILL.md, standalone scripts, references). It is a separate copy of the scripts, so changes made here must be copied there by hand.

### Project vs skill

Both versions produce the same CSV and use the same Q&A logic and fixes. They differ in how they are configured and run:

| | Project (this repo) | Skill (`skill/pdf2qa/`) |
|---|---|---|
| Entry points | `pdf2qa.py`, `onepdf.py` | `scripts/pdf2qa.py`, `scripts/merge_pdfs.py` |
| Configuration | `.env` file and environment variables (`PDF_PATH`, `NUM_QUESTIONS`, `OUTPUT_PATH`, `ANTHROPIC_MODEL`) | Command-line flags only. Reads `ANTHROPIC_API_KEY` and optionally `ANTHROPIC_MODEL` from the environment. Never reads `.env`. |
| Model | `ANTHROPIC_MODEL` is required. No default: if unset, the first API call fails. | Defaults to `claude-haiku-5-5` if neither `--model` nor `ANTHROPIC_MODEL` is set. |
| `MAX_TOKENS` / `CHUNK_SIZE` | Constants in `pdf2qa.py` | Flags: `--max-tokens`, `--chunk-size` |
| Dry run | Not available | `--dry-run` shows chunks, question distribution and approximate token counts, with no API calls |
| Existing output file | Overwritten without warning | Refused unless `--overwrite` is given |
| Merge tool | `onepdf.py`: constants at the top of the file, depends on `pypdf` and `tqdm` | `merge_pdfs.py`: flags (`--input-dir`, `-o`, `--sort`, `--overwrite`), depends on `pypdf` only |
| Console output | Unicode symbols and arrows | Plain ASCII |
| Dependencies | `requirements.txt` (also `python-dotenv`, `tqdm`) | `anthropic`, `pdfplumber`, and `pypdf` for merging |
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
# Edit .env and add your Anthropic API key
```

## Configuration

Create a `.env` file (see `.env.example`):

```
ANTHROPIC_API_KEY=your-api-key-here
ANTHROPIC_MODEL=claude-haiku-5-5
PDF_PATH=dataset.pdf
NUM_QUESTIONS=5000
OUTPUT_PATH=dataset.csv
```

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | yes | — | Your Anthropic API key ([Console](https://console.anthropic.com)) |
| `ANTHROPIC_MODEL` | yes | — | Claude model ID, e.g. `claude-haiku-5-5` |
| `PDF_PATH` | no | `dataset.pdf` | Input PDF |
| `NUM_QUESTIONS` | no | `5000` | Target number of Q&A pairs |
| `OUTPUT_PATH` | no | `dataset.csv` | Output CSV |

Environment variables are overridden by command-line arguments (see [Usage](#usage)).

### Customization

`MAX_TOKENS` and `CHUNK_SIZE` are constants at the top of `pdf2qa.py`:

```python
MAX_TOKENS = 16000              # Max Claude response length per chunk
CHUNK_SIZE = 10_000             # Text chars per chunk (smaller = more focused, slower)
```

**Note on CHUNK_SIZE:** Smaller chunks (5000) = more focused Q&A, more API calls. Larger chunks (20000) = broader context, fewer calls.

**Note on MAX_TOKENS:** Each chunk asks for a JSON array of Q&A pairs in a single response. If the response is cut off by `MAX_TOKENS`, the chunk is skipped. Keep roughly 10–40 pairs per chunk.

### Pricing

**This tool incurs Claude API costs.** Each PDF chunk generates an API call. Costs depend on the model you choose; Haiku is the cheapest option.
- Monitor usage at [Anthropic Console](https://console.anthropic.com/account/usage)

Use `CHUNK_SIZE` and `NUM_QUESTIONS` to control costs.

## Usage

### Generate Q&A from a PDF

```bash
python pdf2qa.py [pdf-file] [num-questions] [-o output.csv]
```

Example:
```bash
python pdf2qa.py document.pdf 100
python pdf2qa.py document.pdf 100 -o results.csv
```

All arguments are optional. Omitted arguments fall back to `PDF_PATH`, `NUM_QUESTIONS` and `OUTPUT_PATH` from the environment (or their defaults).

This will:
1. Extract all text from `document.pdf`
2. Split text into chunks
3. Generate 100 question-answer pairs using Claude
4. Save results to the output CSV with columns: `question`, `answer`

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

### Multi-Language Support

Claude may generate Q&A in languages other than English. The script accepts these field names:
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
| `[ERROR] Environment variable ANTHROPIC_API_KEY not set.` | Missing `.env` or key | Create `.env` and add `ANTHROPIC_API_KEY=...` |
| `400 ... model: Input should be a valid string` | `ANTHROPIC_MODEL` not set | Add `ANTHROPIC_MODEL=claude-haiku-5-5` to `.env` |
| `[WARN] ... response not parseable` | Claude returned invalid JSON | Chunk skipped; the rest is still saved. Increase `MAX_TOKENS` if frequent. |
| `[WARN] ... no text in response` | Response had only thinking (e.g. hit `MAX_TOKENS`) | Chunk skipped. Increase `MAX_TOKENS`. |
| `[ERROR] No text extractable from PDF` | PDF is image-only (scanned) | Use OCR first (e.g., Tesseract, Pytesseract) |
| `[ERROR] No Q&A pairs generated` | All chunks failed | No CSV is written. Check the PDF, API key and model; try a smaller `CHUNK_SIZE` |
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
- Anthropic API key (paid account)
- Dependencies listed in `requirements.txt` (pinned versions)

## License

MIT — see [LICENSE](LICENSE).
