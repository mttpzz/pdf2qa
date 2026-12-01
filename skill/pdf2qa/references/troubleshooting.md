# Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `[ERROR] Missing dependency: ...` | Package not installed | Install the package named in the message, with the pinned version from SKILL.md |
| `[ERROR] SDK for 'openai' is not installed` (or `anthropic`, `gemini`) | SDK of the chosen provider missing | Run the `pip install` line shown in the message |
| `[ERROR] File not found: ...` | Wrong PDF path | Check the path and the working directory |
| `[ERROR] Output file already exists` | Output CSV or PDF already present | Choose another name with `-o`, or add `--overwrite` if the user agrees |
| `[ERROR] No API key found. Set one of: ...` | No provider key in the environment | Set the key of the provider in the user's environment and retry. Do not ask for the key in chat. |
| `[ERROR] Provider 'x' selected, but none of these are set: ...` | `--provider` or `LLM_PROVIDER` names a provider without its key | Set that key, or choose another provider |
| `Other API keys are also set: ...` (notice) | More than one key is set | Tell the user which provider will be used. Use `--provider` to choose another one. |
| `[WARN] The base URL is not HTTPS` | The base URL starts with `http://` and the host is not local | Use `https://` or a local address. Otherwise the document text and the key travel unencrypted. Tell the user before continuing. |
| `[ERROR] Unknown provider 'x'` | Typo in the provider name | Use `anthropic`, `openai`, `gemini` or `openai-compatible` |
| `[ERROR] Provider 'openai-compatible' needs a base URL` | No server URL | Pass `--base-url` or set `LLM_BASE_URL` |
| `[ERROR] No model set` | `openai-compatible` without a model name | Pass `--model` or set `LLM_MODEL` with the name the server expects |
| `[ERROR] First API call failed (...)` | Wrong model ID, wrong key, or output limit rejected by the provider | Check the model ID and the key. Lower `--max-tokens` if the provider rejects the limit. |
| `[WARN] Chunk N: API error (...)` | One request failed after the first chunk | Chunk skipped; the rest is still processed |
| `[WARN] Chunk N: no text in response (finish reason: ...)` | The model returned no text, often because the output limit was reached | Raise `--max-tokens`, or lower the number of pairs per chunk |
| `[WARN] Chunk N: response not parseable` | The model returned text that is not valid JSON | Usually harmless: the other chunks are kept. If frequent, use a stronger model or raise `--max-tokens`. |
| `[WARN] Chunk N: response is not a JSON list` | The model returned a JSON object or other value | Harmless for one chunk. If frequent, rerun with a stronger model. |
| `[WARN] N pairs per chunk is above 60` | Truncation risk | Lower `num_questions` or raise `--chunk-size` |
| `[ERROR] No Q&A pairs generated` | Every chunk failed | No file is written. Check the PDF, the key, the model ID, and the `[WARN]` lines above it. |
| `[ERROR] No text extractable from PDF (it may be scanned)` | Image-only PDF | Run OCR (for example Tesseract) first |
| `UnicodeEncodeError` on Windows | Console not using UTF-8 | Set `PYTHONIOENCODING=utf-8` before running |
| Fewer rows than requested | Skipped chunks | Check the `[WARN]` lines and rerun with a smaller chunk size if needed |
| Rate-limit or timeout errors | Too many requests | The SDK retries automatically. Wait and rerun, or lower the request volume. |
