# Tuning pdf2qa

## Chunk size (`--chunk-size`)

The text is split into chunks of about this many characters, breaking at paragraph boundaries. One API call is made per chunk.

- Smaller chunks (for example 5000): more focused questions, more API calls.
- Larger chunks (for example 20000): broader context, fewer calls.
- Default: 10000.

## Output tokens (`--max-tokens`)

Each call asks for a JSON array with all the pairs for its chunk, in one response. If the response reaches the limit, the JSON is cut off and the whole chunk is skipped.

- Default: 16000.
- Models with adaptive thinking also spend output tokens on thinking, so leave headroom.
- Output limits differ between providers and models. If a provider rejects the value, lower it; the default is a safe starting point, not a guarantee.
- For `openai-compatible` servers the script sends `max_tokens`, which most local servers expect.

## Pairs per chunk

Pairs per chunk = `num_questions / number_of_chunks`. Rough guidance:

- Aim for about 10 to 40 pairs per chunk.
- Above about 60 pairs per chunk, the truncation risk returns. The script warns at 60.

Example: a document of 850,000 characters with `--chunk-size 10000` has about 85 chunks. 5000 questions would then mean about 59 pairs per chunk, which is at the limit. For that document, use fewer questions or a larger chunk size.

## Choosing a provider and model

- The default models are a starting point. Override with `--model` or `LLM_MODEL` when a newer model is available or when a cheaper one is enough.
- A smaller model may return invalid JSON more often. Check the `[WARN]` lines and the spot-check results after each run.
- Check the provider's pricing page before a large run. Costs differ a lot between providers and models.

## Cost

- Cost grows with the number of chunks and with the number of output tokens.
- Always run `--dry-run` first and check the approximate token counts it prints.
- The token estimates are approximate: input tokens are estimated as characters divided by 4, and output as about 100 tokens per pair.
