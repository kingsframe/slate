# Slate

**Did the change solve the problem?** Slate turns a GitHub issue into a proposed plan, checks for the owner's approval and compares a post-release measurement with the original target.

## Try it in a minute

From this directory with Python 3.11+ run

```sh
python3 -m slate demo
python3 -m unittest -v
```

No installation, credentials or model required. The demo uses a scripted proposal and synthetic data. Follow-ups fall from 120 to 92 per 1,000 tasks. The target was 80, so Slate recommends investigating the gap.

## Try a real model

Choose one command. Each writes a local plan and leaves GitHub untouched.

```sh
# With the Slate overlay installed in Centaur
python3 -m slate plan examples/project.json --centaur --out .slate/centaur.json

# With Ollama running locally and a downloaded model
python3 -m slate plan examples/project.json --ollama MODEL_NAME --out .slate/local.json
```

Centaur coordinates agent execution and the review timer. Ollama is a shortcut for trying a draft. Both use the same approval and measurement rules.

## What works in this MVP

One issue, one proposed intervention, one owner, one merged PR and one numeric metric. People verify the premise, ship the change and supply deployment evidence. An operator or analytics job submits the observation. Slate does not merge code, collect telemetry or claim the change caused the result.

[Centaur setup](CENTAUR.md) · [GitHub walkthrough](GITHUB.md) · [Design and test notes](LEARNING.md)
