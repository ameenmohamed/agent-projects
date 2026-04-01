# Strands Agents Demo

A simple demo using the [Strands Agents](https://github.com/strands-agents/sdk-python) framework with built-in and custom tools.

## What it does

The agent in `strands/agent.py` accepts a question from the user and responds using three tools:

1. `current_time` — returns the current time
2. `calculator` — performs arithmetic
3. `letter_counter` — a custom tool that counts occurrences of a letter in a word

## How it works

### Input

The agent reads the user's question in two ways depending on how it's run:

- **Local terminal** — prompts interactively: `You:`
- **Agent Core / piped** — reads from stdin: `echo "your question" | python agent.py`

This is handled by `sys.stdin.isatty()` — if there's no interactive terminal attached, it reads from stdin automatically.

### Async streaming

The agent uses `stream_async()` instead of a plain call. This means the response is processed as a stream of events as they arrive, rather than waiting for the full response. This gives you real-time output and visibility into tool calls as they happen.

### Callback handler

Instead of letting Strands print output automatically, a custom `callback_handler` function controls all output:

```python
def callback_handler(**kwargs):
    if "data" in kwargs:
        print(kwargs["data"], end="", flush=True)   # print each text token as it arrives
    elif "current_tool_use" in kwargs:
        tool = kwargs["current_tool_use"]
        if tool["toolUseId"] not in tool_use_ids:
            print(f"\n[Using tool: {tool.get('name')}]")  # show tool calls once
            tool_use_ids.append(tool["toolUseId"])
```

- **`data`** events carry individual text tokens from the model — printed with `end=""` so they flow together on one line instead of each on its own line
- **`current_tool_use`** events fire every time the model calls a tool — `tool_use_ids` tracks which tools have already been announced so each tool only prints once even though the event fires multiple times during a single tool call
- Without a custom handler, Strands has a default one that prints everything — setting `callback_handler=callback_handler` replaces it with yours

## Setup

```bash
cd strands
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
.venv/bin/python -u agent.py
```

## Requirements

- Python 3.10+
- An OpenRouter API key set as `OPENAPI_KEY` in your environment

## Environment Variables & Venv

> **Common misconception:** `.venv` does NOT isolate environment variables — it only isolates Python packages. Your shell exports (`~/.zshrc`) are fully available inside a venv.

If you get a `KeyError: OPENAPI_KEY` error, the variable isn't set in the shell Python is running from.

**Verify:**

```bash
echo $SHELL        # what shell VS Code is using
echo $OPENAPI_KEY  # is it actually set here?
```

**Fix option 1** — Add to `~/.zprofile` (loaded for all zsh login shells, including VS Code terminals):

```bash
echo 'export OPENAPI_KEY="your-key"' >> ~/.zprofile
```

Then restart VS Code.

**Fix option 2** — Set VS Code's integrated terminal to use zsh:

1. Open Settings (`Cmd+,`)
2. Search for `terminal.integrated.defaultProfile.osx`
3. Set it to `zsh`

Then open a new terminal — it will source `~/.zshrc` and your exports will be available.
