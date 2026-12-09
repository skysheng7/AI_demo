# Changelog

All notable changes to this project are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Python 3.14 environment with uv; exact package versions in `pyproject.toml` and `uv.lock`.
- Project structure: `data/`, `scripts/`, `src/`, `tests/`, `results/`, `reports/` and `docs/`.
- README, Code of Conduct, contributing guide with an AI policy, licenses (MIT for code, CC BY-NC-ND 4.0 for the report) and this changelog.
- Report skeleton in `reports/otter_temperature_report.qmd`.
- Dockerfile and GitHub Actions workflow that publishes the image `skysheng7/ai_demo` for amd64 and arm64.
- `docker-compose.yml` to run the analysis and connect with Positron over ssh.
- Analysis pipeline: download (with checksums), clean, join, figures, model and report, run by `make all`.
- Functions in `src/` with docstrings and pytest tests in `tests/`.
- Report rendered to `docs/index.html` for GitHub Pages.
