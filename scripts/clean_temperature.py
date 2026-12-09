"""Turn daily Pacific Grove sea surface temperatures into yearly means.

Usage:
    uv run python scripts/clean_temperature.py --input data/raw/pacific_grove_temperature.csv \
        --output data/processed/annual_temperature.csv [--min-days 250]
"""

import os
import sys

import click
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.temperature import annual_mean_temperature  # noqa: E402

# The file starts with 41 lines describing the data; line 42 holds the column names.
HEADER_LINES = 41


@click.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True),
              help="The raw daily temperature CSV.")
@click.option("--output", required=True, type=click.Path(dir_okay=False),
              help="Where to save the yearly temperature CSV.")
@click.option("--min-days", default=250, show_default=True,
              help="The fewest good daily readings a year needs to be kept.")
def main(input_path, output, min_days):
    """Calculate the mean sea surface temperature of each year."""
    daily = pd.read_csv(
        input_path,
        skiprows=HEADER_LINES,
        encoding="latin-1",  # the file has a degree sign in this encoding
        usecols=["YEAR", "MONTH", "DAY", "SURF_TEMP_C", "TEMP_FLAG"],
    )
    yearly = annual_mean_temperature(daily, min_days=min_days)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    yearly.to_csv(output, index=False)
    click.echo(f"Saved {output}: {len(yearly)} years "
               f"({yearly['year'].min()}-{yearly['year'].max()})")


if __name__ == "__main__":
    main()
