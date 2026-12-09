"""Join yearly population growth rates with the temperature of the year before.

Checks the result with pandera before saving, so a problem in the data
stops the pipeline instead of quietly changing the results.

Usage:
    uv run python scripts/prepare_analysis_data.py \
        --population data/processed/otter_population.csv \
        --temperature data/processed/annual_temperature.csv \
        --output data/processed/analysis_data.csv [--lag 1]
"""

import os
import sys

import click
import pandas as pd
import pandera.pandas as pa

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.growth import population_growth_rate  # noqa: E402
from src.join_data import add_lagged_temperature  # noqa: E402

# What the analysis data must look like
SCHEMA = pa.DataFrameSchema(
    {
        "year": pa.Column(int, pa.Check.in_range(1900, 2100), unique=True),
        "population": pa.Column(float, pa.Check.gt(0)),
        "population_prev": pa.Column(float, pa.Check.gt(0)),
        # a change of more than e (2.7 times) in one year would be a data error
        "growth_rate": pa.Column(float, pa.Check.in_range(-1, 1)),
        "temperature_year": pa.Column(int),
        # sea surface temperatures in central California
        "temperature_c": pa.Column(float, pa.Check.in_range(5, 25)),
    },
    strict=True,
    checks=pa.Check(lambda df: len(df) >= 10, error="Fewer than 10 years to analyse"),
)


@click.command()
@click.option("--population", required=True, type=click.Path(exists=True),
              help="The yearly population CSV.")
@click.option("--temperature", required=True, type=click.Path(exists=True),
              help="The yearly temperature CSV.")
@click.option("--output", required=True, type=click.Path(dir_okay=False),
              help="Where to save the analysis data CSV.")
@click.option("--lag", default=1, show_default=True,
              help="Years between the temperature and the census.")
def main(population, temperature, output, lag):
    """Build the table used by the model."""
    growth = population_growth_rate(pd.read_csv(population))
    data = add_lagged_temperature(growth, pd.read_csv(temperature), lag=lag)
    data = SCHEMA.validate(data)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    data.to_csv(output, index=False)
    click.echo(f"Saved {output}: {len(data)} years")


if __name__ == "__main__":
    main()
