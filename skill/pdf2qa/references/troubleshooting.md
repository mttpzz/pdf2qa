# Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `[ERROR] Missing dependency: anthropic` (or `pdfplumber`, `pypdf`) | Package not installed | `pip install anthropic==0.102.0 pdfplumber==0.11.10 pypdf==6.13.1` |
| `[ERROR] File not found: ...` | Wrong PDF path | Check the path and the working directory |
| `[ERROR] Output file already exists` | Output CSV or PDF already present | Choose another name with `-o`, or add `--overwrite` if the user agrees |
| `[ERROR] Environment variable ANTHROPIC_API_KEY is not set.` | Key not set in the environment | Set `ANTHROPIC_API_KEY` in the user's environment and retry. Do not ask for the key in chat. |
| `[ERROR] No text extractable from PDF (it may be scanned)` | Image-only PDF | Run OCR (for example Tesseract) first |
| `400 ... model: Input should be a valid string` | Model ID empty | Pass `--model claude-haiku-5-5` or set `ANTHROPIC_MODEL` |
| `[WARN] Chunk N: no text in response (stop_reason=max_tokens)` | Output limit reached before any text was written | Raise `--max-tokens`, or lower the number of pairs per chunk |
| `[WARN] Chunk N: response not parseable` | The model returned text that is not valid JSON | Usually harmless: the other chunks are kept. If frequent, raise `--max-tokens` or lower pairs per chunk. |
| `[WARN] Chunk N: response is not a JSON list` | The model returned a JSON object or other value | Harmless for one chunk. If frequent, rerun with a smaller chunk size. |
| `[WARN] N pairs per chunk is above 60` | Truncation risk | Lower `num_questions` or raise `--chunk-size` |
| `[ERROR] No Q&A pairs generated` | Every chunk failed | No file is written. Check the PDF, the key, the model ID, and the `[WARN]` lines above it. |
| `UnicodeEncodeError` on Windows | Console not using UTF-8 | Set `PYTHONIOENCODING=utf-8` before running |
| Fewer rows than requested | Skipped chunks | Check the `[WARN]` lines and rerun with a smaller chunk size if needed |
| `rate_limit` or timeout errors from the SDK | Too many requests | The SDK retries automatically. Wait and rerun, or lower the request volume. |
