"""Make the report's figures as PNG files.

Usage (one command per figure):
    uv run python scripts/make_figures.py population --input data/processed/otter_population.csv --output results/figures/population_over_time.png
    uv run python scripts/make_figures.py temperature --input data/processed/annual_temperature.csv --output results/figures/temperature_over_time.png
    uv run python scripts/make_figures.py growth --input data/processed/analysis_data.csv --output results/figures/growth_vs_temperature.png
"""

import os

import altair as alt
import click
import pandas as pd

DATA_COLOR = "#257de0"   # one data series, so one colour and no legend
TREND_COLOR = "#666666"  # fitted lines in grey, so they don't compete with the data
WIDTH, HEIGHT = 560, 300


def _style(chart):
    """Quiet axes and grid, so the data stands out."""
    return (
        chart.properties(width=WIDTH, height=HEIGHT)
        .configure_axis(gridColor="#e7e7e7", domainColor="#c2c2c2", tickColor="#c2c2c2",
                        labelColor="#666666", titleColor="#666666",
                        labelFontSize=12, titleFontSize=12, titleFontWeight="normal")
        .configure_view(stroke=None)
        .configure_title(color="#191919", subtitleColor="#666666", fontSize=15,
                         anchor="start")
    )


def _fill_missing_years(data):
    """Add empty rows for years with no data, so the line breaks there
    instead of drawing a straight line across the gap."""
    years = pd.DataFrame({"year": range(data["year"].min(), data["year"].max() + 1)})
    return years.merge(data, on="year", how="left")


def _year_axis(data, title):
    """An x axis that starts and ends at the first and last year of data."""
    return alt.X("year:Q", title=title, axis=alt.Axis(format="d"),
                 scale=alt.Scale(domain=[int(data["year"].min()), int(data["year"].max())],
                                 nice=False))


def _save(chart, output):
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    chart.save(output, scale_factor=2)
    click.echo(f"Saved {output}")


@click.group()
def cli():
    """Make one of the report's figures."""


@cli.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True))
@click.option("--output", required=True, type=click.Path(dir_okay=False))
def population(input_path, output):
    """Line chart of the estimated sea otter population by year."""
    data = _fill_missing_years(pd.read_csv(input_path))
    base = alt.Chart(data).encode(
        x=_year_axis(data, "Census year"),
        y=alt.Y("population:Q", title="Estimated sea otters", scale=alt.Scale(zero=True)),
    )
    chart = (base.mark_line(color=DATA_COLOR, strokeWidth=2, strokeJoin="round")
             + base.mark_circle(color=DATA_COLOR, size=40, opacity=1)).properties(
        title=alt.Title("California sea otters, 1985–2014",
                        subtitle="Sum of density x area over census polygons (no census in 2011)"))
    _save(_style(chart), output)


@cli.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True))
@click.option("--output", required=True, type=click.Path(dir_okay=False))
def temperature(input_path, output):
    """Yearly mean sea surface temperature at Pacific Grove, with a linear trend."""
    data = _fill_missing_years(pd.read_csv(input_path))
    base = alt.Chart(data).encode(
        x=_year_axis(data, "Year"),
        y=alt.Y("mean_temp_c:Q", title="Mean sea surface temperature (°C)",
                scale=alt.Scale(zero=False)),
    )
    # points too, so a year between two gaps still shows
    line = base.mark_line(color=DATA_COLOR, strokeWidth=2, strokeJoin="round") + base.mark_circle(
        color=DATA_COLOR, size=16, opacity=1)
    trend = base.transform_regression("year", "mean_temp_c").mark_line(
        color=TREND_COLOR, strokeDash=[6, 4], strokeWidth=2)
    chart = (line + trend).properties(
        title=alt.Title("Sea surface temperature at Pacific Grove, California",
                        subtitle="Yearly mean of good daily readings; gaps: years with too few readings; dashed line: linear trend"))
    _save(_style(chart), output)


@cli.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True))
@click.option("--output", required=True, type=click.Path(dir_okay=False))
def growth(input_path, output):
    """Scatter plot of population growth rate against the previous year's temperature."""
    data = pd.read_csv(input_path)
    base = alt.Chart(data).encode(
        x=alt.X("temperature_c:Q", title="Mean sea surface temperature the year before (°C)",
                scale=alt.Scale(zero=False)),
        y=alt.Y("growth_rate:Q", title="Growth rate, ln(this year / last year)"),
    )
    zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#c2c2c2").encode(y="y:Q")
    points = base.mark_circle(color=DATA_COLOR, size=70, opacity=1,
                              stroke="white", strokeWidth=1)
    trend = base.transform_regression("temperature_c", "growth_rate").mark_line(
        color=TREND_COLOR, strokeDash=[6, 4], strokeWidth=2)
    chart = (zero + points + trend).properties(
        title=alt.Title("Otter population growth vs. the previous year's temperature",
                        subtitle="Each point is one census year; dashed line: least-squares fit"))
    _save(_style(chart), output)


if __name__ == "__main__":
    cli()
