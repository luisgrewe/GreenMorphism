# GreenMorphism

GreenMorphism is a smart garden platform designed to make growing food and plants easier, more efficient, and more sustainable.

The project combines connected sensing, automation, and analytics to help gardeners and small farms make better day-to-day decisions on irrigation, soil care, and plant health.

## Overview

GreenMorphism focuses on practical garden automation:

- Monitor environmental conditions in real time.
- Trigger watering and care workflows automatically.
- Track trends and detect issues early.
- Reduce water waste and improve plant outcomes.

## Getting Started


### Clone

```bash
git clone https://github.com/luisgrewe/GreenMorphism.git
cd GreenMorphism
```

### Use uv (Python workflow)

`uv` is a fast Python package and environment manager. Use it to create a virtual environment and manage dependencies.

1. Install uv (choose one):

- macOS (Homebrew):

```bash
brew install uv
```

- macOS/Linux (official installer):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

- Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

- pipx (cross-platform):

```bash
pipx install uv
```

2. Create and activate a virtual environment:

```bash
uv venv
source .venv/bin/activate
```

3. Add dependencies (example):

```bash
uv add fastapi pydantic
```

4. Install project dependencies from lock/config files (when available):

```bash
uv sync
```

5. Run Python commands inside the managed environment:

```bash
uv run python -m app.main
```

If you only need to run a one-off script, you can skip activation and use `uv run <command>` directly.