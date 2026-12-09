"""Turn the USGS sea otter census into one population estimate per year.

Usage:
    uv run python scripts/clean_census.py --input data/raw/otter_census.csv \
        --output data/processed/otter_population.csv
"""

import os
import sys

import click
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.otter_population import estimate_population  # noqa: E402


@click.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True),
              help="The raw census CSV.")
@click.option("--output", required=True, type=click.Path(dir_okay=False),
              help="Where to save the yearly population CSV.")
def main(input_path, output):
    """Estimate the sea otter population for each census year."""
    census = pd.read_csv(input_path, usecols=["Year", "dens_sm", "AREA"])
    population = estimate_population(census)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    population.to_csv(output, index=False)
    click.echo(f"Saved {output}: {len(population)} years")


if __name__ == "__main__":
    main()
