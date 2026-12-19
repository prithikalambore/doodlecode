---
title: Doodlecode
emoji: 📐
colorFrom: blue
colorTo: pink
sdk: gradio
sdk_version: 6.34.0
python_version: '3.12'
app_file: app.py
pinned: false
license: mit
short_description: Hand-drawn sketch to editable HTML/CSS
---

# doodlecode

Turn a hand-drawn UI sketch into real, editable frontend code — free, with zero paid APIs.

## Why

Existing sketch-to-code tools all have a specific, documented gap:

- [sketch2app](https://github.com/cameronking4/sketch2app) requires a paid OpenAI key and is unmaintained since May 2024.
- [sketch-code](https://github.com/ashnkumar/sketch-code) (2018) only reproduces its own synthetic training examples and doesn't generalize to real sketches.
- Stanford's [Sketch2Code benchmark](https://github.com/SALT-NLP/Sketch2Code) ([paper](https://arxiv.org/abs/2410.16232)) shows even GPT-4o/Claude 3.5 Sonnet only hit ~20-22% layout accuracy on real hand sketches — layout extraction, not code generation, is the actual hard part.
- [Wirerio](https://github.com/eeman1113/Wirerio) exposes its API key client-side and has no persistence or multi-file output.

doodlecode's approach:

1. **Vision extraction, not direct code-gen.** A free-tier vision model extracts a structured JSON layout (boxes, labels, component types) from the sketch — never jumps straight to code. This is where the Stanford paper says models actually fail, so it's the step worth getting right and showing to the user.
2. **Editable intermediate layout.** The user can correct the extracted JSON before code is generated, fixing exactly the failure mode the benchmark documents.
3. **Deterministic templating for code-gen**, not freeform LLM output — consistent, inspectable HTML/CSS from the corrected layout.
4. **A published accuracy score per generation**, using a layout-similarity metric, so results are measurable, not just "looks okay."
5. **Zero paid APIs.** Vision extraction runs on a free-tier model (Gemini free tier via Google AI Studio, no credit card required) with a free fallback if quota runs out. The API key stays server-side, never shipped to the browser.

## Status

Early build-in-public — see commit history for progress. Not yet usable end-to-end.

## Stack

- Python 3.11+
- Free-tier vision LLM for extraction (Gemini free tier primary, free OpenRouter vision model as fallback)
- Deterministic Python templating for HTML/CSS generation
- Gradio frontend, deployed free on Hugging Face Spaces

## License

MIT
