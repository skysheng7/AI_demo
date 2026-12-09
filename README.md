# Otters in a Warming World: How Rising Temperatures Change Otter Populations

**Authors:** Sky (Kehan) Sheng

## Summary

This project asks how rising temperatures change otter populations.
We combine otter population counts with temperature records for the same
places and years, explore how the two change together, and fit a model of
population change against temperature. The analysis runs from start to end
with one command, inside a Docker container, so anyone can reproduce it.

*(The data sources and results will be added as the analysis is built.)*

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
Makefile. A team member reviewed, ran and tested all AI-assisted work
before merging it. The research question, analysis choices and
interpretation of the results are our own. See the AI policy in
[CONTRIBUTING.md](CONTRIBUTING.md).
