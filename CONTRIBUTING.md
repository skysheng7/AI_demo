# Contributing

Thank you for helping with this project! Please follow these steps.

## How to contribute

1. Open an issue (or comment on one) describing what you want to change.
2. Create a branch from `main`: `git switch -c short-description`.
3. Make your change inside the Docker container (see the README), so you
   use the same software as everyone else.
4. Run the analysis and tests before you push:

   ```bash
   docker compose run --rm analysis-env make all
   docker compose run --rm analysis-env uv run python -m pytest
   ```

5. Push your branch and open a pull request. At least one teammate reviews
   and approves it before it is merged into `main`. Do not push to `main` directly.

## Code style

- One script per analysis step in `scripts/`, with command line arguments (`click`).
- Reusable functions go in `src/`, each with a docstring and tests in `tests/`
  (2 normal cases, 1 edge case and 1 error case).
- Never edit files in `data/raw/`: they hold the data exactly as downloaded.

## Adding a Python package

```bash
uv add package-name
```

This writes an exact version (`==`) to `pyproject.toml` and updates `uv.lock`.
Commit both files. The GitHub Actions workflow then builds a new Docker image.

## AI policy

You may use AI tools (for example Claude, ChatGPT or GitHub Copilot) to
help write code, tests and documentation, with these rules:

1. **You are responsible for everything you commit.** Read and understand
   AI-generated code before you commit it. If you can't explain it, don't commit it.
2. **Test it.** AI-generated code must pass the tests and run in the
   Docker container before it goes in a pull request.
3. **Say so.** Mention in your pull request description which parts you
   wrote with AI help, so the reviewer knows what to check closely.
4. **No secrets.** Never paste passwords, tokens or private data into an AI tool.
5. **The science is ours.** AI can help with code and wording, but the
   research question, analysis decisions and interpretation are made by
   the team. Check any facts or references an AI gives you against the original source.

## Code of conduct

Everyone taking part in this project must follow our
[Code of Conduct](CODE_OF_CONDUCT.md).
