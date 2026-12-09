"""Download a raw data file and save it to data/raw/.

Usage:
    uv run python scripts/download_data.py --url URL --output data/raw/file.csv \
        [--sha256 CHECKSUM] [--zip-member NAME_IN_ZIP]
"""

import os
import sys

import click

# let this script import the functions in src/
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.download_data import download_file  # noqa: E402


@click.command()
@click.option("--url", required=True, help="Address of the file to download.")
@click.option("--output", required=True, type=click.Path(dir_okay=False),
              help="Where to save the file.")
@click.option("--sha256", default=None,
              help="Expected SHA-256 checksum of the download (stops if it differs).")
@click.option("--zip-member", default=None,
              help="If the download is a zip archive, the file inside it to save.")
def main(url, output, sha256, zip_member):
    """Download a raw data file."""
    path = download_file(url, output, sha256=sha256, zip_member=zip_member)
    click.echo(f"Saved {path}")


if __name__ == "__main__":
    main()
