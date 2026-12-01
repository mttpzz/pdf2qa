---
name: pdf2qa
description: Generates a question-answer CSV dataset from a PDF using an LLM API (Claude, OpenAI, Gemini or a compatible server), and merges several PDF files into one. Use when the user asks to turn a PDF into Q&A pairs, study material or fine-tuning data, or to combine PDF files before processing them.
summary: Turn a PDF into a question-answer CSV with Claude, OpenAI or Gemini, and merge PDFs first if needed.
version: 1.1.0
tags: [pdf, qa, dataset, claude, openai, gemini, fine-tuning]
keywords: [pdf to qa, question answer dataset, pdf merge, csv export, claude api, openai api, gemini api]
use_cases: ["Create study questions from a textbook", "Build a fine-tuning dataset from documentation", "Merge scanned chapters into one PDF before generating Q&A"]
---

# pdf2qa

Generates question-answer pairs from the text of a PDF and writes them to a CSV file with the columns `question` and `answer`. It can also merge a folder of PDFs into one file before processing.

Two scripts are included:

- `scripts/pdf2qa.py`: generates the Q&A CSV.
- `scripts/merge_pdfs.py`: merges all PDFs in a folder into one PDF.

## When to use

- The user wants Q&A pairs, study questions, or a training dataset built from a PDF.
- The user has several PDFs and wants them combined before generating Q&A.

## When not to use

- The PDF is scanned images with no text layer. Run OCR first; this skill does not perform OCR.
- The user wants answers from outside the document. The script only uses the text of the PDF.
- The document is confidential and the user has not confirmed that its text may be sent to the chosen provider.

## Prerequisites

1. Python 3.10 or newer.
2. Dependencies, installed once. Install the SDK of the provider the user will use:
   ```bash
   pip install pdfplumber==0.11.10 pypdf==6.13.1
   pip install anthropic==0.102.0        # for Anthropic (Claude)
   pip install openai==2.36.0            # for OpenAI, and for OpenAI-compatible servers
   pip install google-genai==2.3.0       # for Google Gemini
   ```
3. An API key for at least one provider, set in the user's own environment:
   - `ANTHROPIC_API_KEY` for Anthropic
   - `OPENAI_API_KEY` for OpenAI
   - `GEMINI_API_KEY` or `GOOGLE_API_KEY` for Gemini
   - `LLM_API_KEY` for an OpenAI-compatible server, only if that server needs one
   - Never ask the user to paste a key into the chat.
   - Never print, log, or write a key to a file.
   - Never read or create a `.env` file to get a key. The script does not read `.env`.
   - If no key is found, the script stops with an error that names the variables it checked. Tell the user to set one and try again.
4. Optional settings, from the environment or flags: `LLM_PROVIDER`, `LLM_MODEL`, `LLM_BASE_URL`.

## How the provider is chosen

The script chooses in this order:
1. `--provider`, if given.
2. `LLM_PROVIDER`, if set.
3. Otherwise the first provider whose key is set: Anthropic, then OpenAI, then Gemini.

`openai-compatible` is never chosen automatically; it needs `--provider openai-compatible` (or `LLM_PROVIDER`) and `--base-url` (or `LLM_BASE_URL`).

If more than one key is set, the script prints a notice listing the other keys. Treat this as important: the document text goes to the chosen provider. Before a real run, show the user which provider and model were chosen and ask them to confirm, or ask them to choose with `--provider`.

## Workflow

Follow these steps in order.

1. **Locate the input.** Confirm the path of the PDF, or of the folder if the user wants to merge first.
2. **Merge if needed.** For several PDFs, run:
   ```bash
   python scripts/merge_pdfs.py --input-dir <folder> -o <merged.pdf>
   ```
   The merge refuses to overwrite an existing file unless `--overwrite` is given.
3. **Dry run first.** Always run the generator with `--dry-run` before a real run:
   ```bash
   python scripts/pdf2qa.py <file.pdf> <num_questions> --dry-run
   ```
   This reads the PDF and makes no API calls. It shows the provider, the model, the key variable used, the number of chunks, the questions per chunk, and approximate token counts.
4. **Confirm before spending credit.** Show the user the dry-run summary: provider, model, number of questions, chunks, approximate tokens, and any other keys that were found. Wait for explicit approval before the real run.
5. **Run.** After approval:
   ```bash
   python scripts/pdf2qa.py <file.pdf> <num_questions> -o <output.csv>
   ```
   Add `--overwrite` only if the user agrees to replace an existing output file.
6. **Check the result.**
   - Compare the number of rows in the CSV with the number requested. A small surplus is normal because of rounding per chunk.
   - Check for `[WARN]` lines. A chunk that was skipped is reported with its number and reason. Skipped chunks mean fewer rows, not a broken file.
   - Open three random rows and confirm each answer is supported by the document.
7. **Report.** Tell the user the provider used, the output path, the row count, any skipped chunks, and the spot-check result.

## Parameters

### pdf2qa.py

| Argument | Default | Meaning |
|---|---|---|
| `pdf_file` | required | Input PDF |
| `num_questions` | `100` | Target number of Q&A pairs |
| `-o`, `--output` | `dataset.csv` | Output CSV path |
| `--provider` | `LLM_PROVIDER`, else first key found | `anthropic`, `openai`, `gemini` or `openai-compatible` |
| `--model` | `LLM_MODEL`, else a per-provider default | Model ID. Defaults: `claude-haiku-5-5`, `gpt-6-luna`, `gemini-3.5-flash-lite`. No default for `openai-compatible`. |
| `--base-url` | `LLM_BASE_URL` | Server URL for `openai-compatible` |
| `--chunk-size` | `10000` | Characters per chunk (minimum 500) |
| `--max-tokens` | `16000` | Maximum output tokens per API call (minimum 256) |
| `--dry-run` | off | Show the plan without calling any API |
| `--overwrite` | off | Replace an existing output file |

Keep roughly 10 to 40 pairs per chunk. The script warns above 60, because a long JSON answer can be cut off and the chunk is then skipped. See `references/tuning.md`.

### merge_pdfs.py

| Argument | Default | Meaning |
|---|---|---|
| `--input-dir` | `pdf` | Folder to scan for PDFs |
| `-o`, `--output` | `dataset.pdf` | Output PDF path |
| `--sort` | `name` | `name` or `mtime` |
| `--overwrite` | off | Replace an existing output file |

## Output format

The CSV has a header row and two columns:

```
question,answer
"What is the main topic of the document?","The document describes ..."
```

Cells that begin with `=`, `+`, `-` or `@` are prefixed with an apostrophe so spreadsheet programs do not run them as formulas. See `templates/example-output.md`.

## Data and network use

- The text of the PDF is sent, one chunk per request, to the API of the provider that was chosen:
  - Anthropic: the Anthropic API
  - OpenAI: `https://api.openai.com/v1` (default)
  - Gemini: `https://generativelanguage.googleapis.com` (default)
  - OpenAI-compatible: the URL the user sets in `LLM_BASE_URL` or `--base-url`
- These are the only network connections. The scripts make no other connections.
- The scripts read only the PDF and folder paths given to them, and these environment variables: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `LLM_API_KEY`, `LLM_PROVIDER`, `LLM_MODEL`, `LLM_BASE_URL`, and `ANTHROPIC_MODEL` (legacy). Key values are never printed.
- The provider SDKs can also read their own standard settings if the user has set them, for example a base URL override or proxy variables. The scripts do not set or read these themselves.
- If an `openai-compatible` base URL starts with `http://` and is not a local address, the script prints a warning: tell the user before continuing.
- The scripts write only the output file given to them.
- Before running on a document the user has not confirmed as shareable, ask for confirmation.

## Boundaries

- Do not run the generator without a successful dry run and the user's approval of the provider and cost estimate.
- Do not let the provider be chosen silently when more than one key is set and the document is confidential. Ask the user, or set `--provider`.
- Do not overwrite an existing file unless the user asks.
- Do not modify the input PDF.
- Do not install packages other than the ones listed under Prerequisites.
- If a run fails, report the exact error message. Do not change the scripts without the user's agreement.

## Troubleshooting

See `references/troubleshooting.md` for error messages and fixes.
