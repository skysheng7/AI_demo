# Otters in a Warming World: How Rising Temperatures Change Otter Populations

**Authors:** Sky (Kehan) Sheng

## Summary

This project asks whether warmer ocean temperatures change how fast the
California sea otter population grows. We estimate the population in each
year from the USGS Annual California Sea Otter Census (1985–2014), and join
its yearly growth rate with the mean sea surface temperature of the year
before, measured daily at Pacific Grove, California, since 1919. The water
there has warmed by about 0.11 °C per decade over the last century, but a
linear regression over 26 census years found no clear relationship between
the previous year's temperature and population growth (slope +0.015 per °C,
95% CI −0.011 to 0.041). The analysis runs from start to end with one
command, inside a Docker container, so anyone can reproduce it.

## Data

Both datasets are downloaded by the pipeline (`make all`), and checked
against a SHA-256 checksum so a changed file is noticed:

- Tinker, M. T. & Hatfield, B. B. (2018). *Annual California Sea Otter
  Census – 1985-2014 Spring Census Summary.* U.S. Geological Survey data
  release. <https://doi.org/10.5066/F7445JQ5>
- Carter, M. L. et al. (2022). *Shore Stations Program, Pacific Grove.*
  UC San Diego Library Digital Collections. <https://doi.org/10.6075/J0V69JF4>

## Project structure

| Folder | What's in it |
|---|---|
| `data/raw/` | the data exactly as downloaded (never edit by hand) |
| `data/processed/` | cleaned and joined data |
| `scripts/` | one script per pipeline step, each with command line arguments |
| `src/` | the functions the scripts use |
| `tests/` | pytest tests for every function in `src/` |
| `results/` | figures and tables |
| `reports/` | the Quarto report |
| `docs/` | the rendered report, published with GitHub Pages |

## Report

The rendered report: <https://skysheng7.github.io/AI_demo/>

## How to run the analysis

You need [Git](https://git-scm.com/) and [Docker](https://www.docker.com/) installed.

1. Clone this repository and move into it:

   ```bash
   git clone https://github.com/skysheng7/AI_demo.git
   cd AI_demo
   ```

2. Download the project's Docker image:

   ```bash
   docker compose pull
   ```

3. Run the whole analysis, from downloading the data to rendering the report:

   ```bash
   docker compose run --rm analysis-env make all
   ```

4. Run the tests:

   ```bash
   docker compose run --rm analysis-env uv run python -m pytest
   ```

5. To delete everything the analysis made and start fresh:

   ```bash
   docker compose run --rm analysis-env make clean
   ```

### Working in the container with Positron

1. Start the container: `docker compose up -d`
2. In Positron, connect with Remote SSH to `root@localhost:2222` and open `/workspace`.
3. Choose the Python interpreter at `/opt/venv/bin/python`.
4. When you are done: `docker compose down`

## Dependencies

- [Docker](https://www.docker.com/): the image `skysheng7/ai_demo` on Docker Hub holds everything below.
- Python 3.14, with packages managed by [uv](https://docs.astral.sh/uv/).
  Exact versions are in `pyproject.toml` and `uv.lock`.
- [Quarto](https://quarto.org/) 1.11.9, to render the report.
- GNU Make, to run the analysis pipeline.

## Licenses

The code is licensed under the MIT License, and the report under
CC BY-NC-ND 4.0. See [LICENSE.md](LICENSE.md).

## AI use statement

We used Claude Code (Anthropic) to help set up the project structure,
the uv environment, the Dockerfile, the GitHub Actions workflow and the
Makefile. See the AI policy in
[CONTRIBUTING.md](CONTRIBUTING.md).

Disclaimer: Sky did not check those results or files commited and pushed to this repository, all Sky did was steering the conversation a bit and allow Claude Opus 5.5 do everything folloiwng the [CLAUDE.md](CLAUDE.md) system prompts. This is just to demo how system prompts works with agentic workflow. The work here is not verified by a human.
