# pandapower-explain

Plain-English explanations for pandapower runtime errors, powered by a local LLM.
Zero cloud calls. Zero data leaves your machine.

When your simulation crashes with `LoadflowNotConverged` or a NumPy stacktrace,
this layer hands the error, your code, and the network's actual values to a
local model and prints **what went wrong, the evidence, and a minimal fix**.

---

## Quick start

```python
import pandapower as pp
import pandapower.explain

pandapower.explain.enable()      # turn on the diagnostic hook

net = pp.create_empty_network()
# ... build your network ...
pp.runpp(net)                    # if this raises, you get a plain-English explanation
```

That's it. The original pandapower error is never hidden — the explanation is
printed *after* it.

### Notebook / scoped use

```python
with pandapower.explain.explain():
    pp.runpp(net)
```

---

## Install

```bash
pip install "pandapower[explain]"
```

The `[explain]` extra adds **no Python dependencies** — everything talks to
Ollama over `urllib`. You only need to install Ollama itself (below).

---

## Install Ollama (one-time)

Ollama runs the LLM locally at `http://localhost:11434`.

### macOS
```bash
brew install ollama
ollama serve &           # start the server in the background
ollama pull llama3.1:8b  # download the default model (~5 GB)
```
Or download the installer from [ollama.com/download](https://ollama.com/download).

### Linux
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve &
ollama pull llama3.1:8b
```

### Windows
1. Download the installer from [ollama.com/download](https://ollama.com/download)
2. Run it — Ollama starts automatically as a background service
3. In a terminal: `ollama pull llama3.1:8b`

### Verify
```bash
curl http://localhost:11434/api/tags
```
Should return JSON listing your installed models.

---

## Picking a model

The default is **`llama3.1:8b`** — a good balance of accuracy and speed for
diagnosing pandapower errors. You can switch to any model Ollama supports:

```python
pandapower.explain.enable(model="qwen2.5:14b")
```

Pull the model first with `ollama pull <name>`.

### Recommended models

| Model | Size | Good for |
|---|---|---|
| `llama3.2:3b` | ~2 GB | Low-RAM laptops, fastest responses |
| **`llama3.1:8b`** *(default)* | ~5 GB | Best general balance — recommended |
| `qwen2.5:7b` | ~4 GB | Strong reasoning, multilingual |
| `mistral:7b` | ~4 GB | Fast, solid baseline |
| `gemma3:12b` | ~8 GB | High-quality answers if you have the RAM |
| `phi4:14b` | ~9 GB | Strong on structured reasoning |
| `llama3.3:70b` | ~40 GB | Best quality — needs a workstation / GPU |
| `deepseek-r1:8b` | ~5 GB | Reasoning-focused (slower, more thorough) |

Browse the full catalogue at [ollama.com/library](https://ollama.com/library).
Anything in the library works — pull it, pass the name to `enable(model=...)`.

---

## Custom prompt (tell the LLM your preferences)

Want answers in a specific language, shorter fixes, or a custom focus?
Edit one variable.

**File:** `pandapower/explain/llm/prompt.py`

```python
CUSTOM_PROMPT = ""   # ← put your instructions here
```

Anything you put here is appended to the system prompt under a `CUSTOM PROMPT:`
header on every request, and **overrides** the built-in rules when they conflict.

**Examples:**
```python
CUSTOM_PROMPT = "Answer in German."
CUSTOM_PROMPT = "Keep the Fix snippet under 5 lines."
CUSTOM_PROMPT = "Assume the user is a power-systems student — explain physical concepts in plain language."
```

Leave it as `""` to use the defaults.

---

## What it shows you

When a pandapower call raises, you'll see:

1. The normal pandapower traceback (untouched)
2. Below it, a block like:

```
(a) Cause — load 'L2' has p_mw = NaN, which makes the Jacobian singular.
(b) Evidence — line 14: `net.load.loc[1, 'p_mw'] = float('nan')`
(c) Fix — set a numeric value:
        net.load.loc[1, 'p_mw'] = 0.5
```

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| No explanation appears | Check `ollama serve` is running: `curl localhost:11434` |
| "model not found" | `ollama pull llama3.1:8b` |
| Explanation is slow (>30 s) | Use a smaller model, or run on a machine with more RAM |
| Want to turn it off | `pandapower.explain.disable()` |

If the LLM is unreachable or returns junk, **your program is unaffected** —
you only see the original pandapower error. The explainer is a silent passenger.

---

## Privacy

- No internet calls. Ollama runs at `localhost:11434`.
- No telemetry, no API keys, no accounts.
- Your code and network data never leave the machine.
