---
name: pdf2qa
description: Generates a question-answer CSV dataset from a PDF using the Claude API, and merges several PDF files into one. Use when the user asks to turn a PDF into Q&A pairs, study material or fine-tuning data, or to combine PDF files before processing them.
summary: Turn a PDF into a question-answer CSV with Claude, and merge PDFs first if needed.
version: 1.0.0
tags: [pdf, qa, dataset, claude, fine-tuning]
keywords: [pdf to qa, question answer dataset, pdf merge, csv export, claude api]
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
- The document is confidential and the user has not confirmed that its text may be sent to the Anthropic API.

## Prerequisites

1. Python 3.10 or newer.
2. Dependencies, installed once:
   ```bash
   pip install anthropic==0.102.0 pdfplumber==0.11.10 pypdf==6.13.1
   ```
3. The environment variable `ANTHROPIC_API_KEY` set in the user's own environment.
   - Never ask the user to paste the API key into the chat.
   - Never print, log, or write the key to a file.
   - Never read or create a `.env` file to get the key.
   - If the key is missing, the script stops with an error. Tell the user to set it and try again.
4. `ANTHROPIC_MODEL` is optional. If it is not set, the script uses `claude-haiku-5-5`.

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
   This reads the PDF and makes no API calls. It shows the number of chunks, the questions per chunk, and approximate token counts.
4. **Confirm before spending credit.** Show the user the dry-run summary: number of questions, chunks, approximate tokens, and the model. Wait for explicit approval before the real run.
5. **Run.** After approval:
   ```bash
   python scripts/pdf2qa.py <file.pdf> <num_questions> -o <output.csv>
   ```
   Add `--overwrite` only if the user agrees to replace an existing output file.
6. **Check the result.**
   - Compare the number of rows in the CSV with the number requested. A small surplus is normal because of rounding per chunk.
   - Check for `[WARN]` lines. A chunk that was skipped is reported with its number and reason. Skipped chunks mean fewer rows, not a broken file.
   - Open three random rows and confirm each answer is supported by the document.
7. **Report.** Tell the user the output path, the row count, any skipped chunks, and the spot-check result.

## Parameters

### pdf2qa.py

| Argument | Default | Meaning |
|---|---|---|
| `pdf_file` | required | Input PDF |
| `num_questions` | `100` | Target number of Q&A pairs |
| `-o`, `--output` | `dataset.csv` | Output CSV path |
| `--model` | `ANTHROPIC_MODEL` or `claude-haiku-5-5` | Claude model ID |
| `--chunk-size` | `10000` | Characters per chunk (minimum 500) |
| `--max-tokens` | `16000` | Maximum output tokens per API call |
| `--dry-run` | off | Show the plan without calling the API |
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

- The text of the PDF is sent to the Anthropic API, one chunk per request. This is the only network access. The scripts make no other connections.
- The scripts read only the PDF and folder paths given to them, and the `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` environment variables.
- The scripts write only the output file given to them.
- Before running on a document the user has not confirmed as shareable, ask for confirmation.

## Boundaries

- Do not run the generator without a successful dry run and the user's approval of the cost estimate.
- Do not overwrite an existing file unless the user asks.
- Do not modify the input PDF.
- Do not install packages other than the three listed under Prerequisites.
- If a run fails, report the exact error message. Do not change the scripts without the user's agreement.

## Troubleshooting

See `references/troubleshooting.md` for error messages and fixes.
