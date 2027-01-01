# Contributing to `token-meter`

Thank you for considering contributing to `token-meter`!

## Local Development Setup

1. Fork and clone the repository:
   ```bash
   git clone https://github.com
   cd token-meter
   ```

2. Install in editable mode:
   ```bash
   pip install -e .
   ```

3. Run unit tests and linter before opening a PR:
   ```bash
   python -m unittest discover -s tests -v
   ruff check .
   ```

## Pull Request Guidelines

- Keep PRs focused on a single improvement or pricing update.
- Add unit tests in `tests/` for any new CLI flags or parsing logic.
