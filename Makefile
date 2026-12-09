# Run the whole analysis, from downloading the data to publishing the report.
#
#   make all      run everything that is out of date, including publish
#   make publish  render the report and copy it to docs/ for GitHub Pages
#   make clean    delete everything the pipeline made (keeps docs/)
#
# Run it inside the container:
#   docker compose run --rm analysis-env make all
#
# Each rule says: to make the file on the left, you need the files on the
# right; if any of them is newer than the file (or the file is missing),
# run the command. So `make all` only reruns the steps that changed.
# Every command starts with `uv run`, because the image does not put
# /opt/venv (where the Python packages are) on the PATH.

.PHONY: all clean publish

# ---- Data sources --------------------------------------------------------
# The SHA-256 checksums make the download stop if a file on the server changes.

# USGS Annual California Sea Otter Census, 1985-2014 (Tinker & Hatfield 2018)
CENSUS_URL = https://www.sciencebase.gov/catalog/file/get/5a32d390e4b08e6a89d88583?f=__disk__b8%2F8a%2F51%2Fb88a51ec16620a5da314f0112a8776d9138ee3a3
CENSUS_SHA256 = 046729419ac893a9a3910512368ace6310a20c0a10c5801597dd0e08e63021a7

# Scripps Shore Stations Program, Pacific Grove daily temperature, 1919-2020 (Carter et al. 2022)
TEMPERATURE_URL = https://library.ucsd.edu/dc/object/bb02145898/_15_1.zip/download
TEMPERATURE_SHA256 = 3d23e7b1d2611035a062e6f63a4020ee3009b9f6cb88c21600f04e3d9abbbd9b
TEMPERATURE_FILE_IN_ZIP = PacificGrove_TEMP_1919-202012.csv

REPORT = reports/otter_temperature_report

FIGURES = results/figures/population_over_time.png \
          results/figures/temperature_over_time.png \
          results/figures/growth_vs_temperature.png

TABLES = results/tables/model_coefficients.csv \
         results/tables/model_fit.csv

# ---- Groups --------------------------------------------------------------

all: publish

publish: docs/index.html docs/.nojekyll

clean:
	rm -f data/raw/otter_census_1985_2014.csv \
	      data/raw/pacific_grove_temperature.csv \
	      data/processed/otter_population.csv \
	      data/processed/annual_temperature.csv \
	      data/processed/analysis_data.csv \
	      $(FIGURES) $(TABLES) \
	      $(REPORT).html
	rm -rf reports/.quarto

# ---- 1. Download the raw data ---------------------------------------------

data/raw/otter_census_1985_2014.csv: scripts/download_data.py src/download_data.py
	uv run python scripts/download_data.py \
		--url "$(CENSUS_URL)" \
		--sha256 $(CENSUS_SHA256) \
		--output $@

data/raw/pacific_grove_temperature.csv: scripts/download_data.py src/download_data.py
	uv run python scripts/download_data.py \
		--url "$(TEMPERATURE_URL)" \
		--sha256 $(TEMPERATURE_SHA256) \
		--zip-member $(TEMPERATURE_FILE_IN_ZIP) \
		--output $@

# ---- 2. Clean the data ------------------------------------------------------

data/processed/otter_population.csv: data/raw/otter_census_1985_2014.csv \
		scripts/clean_census.py src/otter_population.py
	uv run python scripts/clean_census.py --input $< --output $@

data/processed/annual_temperature.csv: data/raw/pacific_grove_temperature.csv \
		scripts/clean_temperature.py src/temperature.py
	uv run python scripts/clean_temperature.py --input $< --output $@ --min-days 250

# ---- 3. Join growth rates with the previous year's temperature --------------

data/processed/analysis_data.csv: data/processed/otter_population.csv \
		data/processed/annual_temperature.csv \
		scripts/prepare_analysis_data.py src/growth.py src/join_data.py
	uv run python scripts/prepare_analysis_data.py \
		--population data/processed/otter_population.csv \
		--temperature data/processed/annual_temperature.csv \
		--lag 1 \
		--output $@

# ---- 4. Figures ---------------------------------------------------------------

results/figures/population_over_time.png: data/processed/otter_population.csv scripts/make_figures.py
	uv run python scripts/make_figures.py population --input $< --output $@

results/figures/temperature_over_time.png: data/processed/annual_temperature.csv scripts/make_figures.py
	uv run python scripts/make_figures.py temperature --input $< --output $@

results/figures/growth_vs_temperature.png: data/processed/analysis_data.csv scripts/make_figures.py
	uv run python scripts/make_figures.py growth --input $< --output $@

# ---- 5. Model -----------------------------------------------------------------

results/tables/model_coefficients.csv: data/processed/analysis_data.csv scripts/fit_model.py src/model.py
	uv run python scripts/fit_model.py --input $< --table coefficients --output $@

results/tables/model_fit.csv: data/processed/analysis_data.csv scripts/fit_model.py src/model.py
	uv run python scripts/fit_model.py --input $< --table fit --output $@

# ---- 6. Report ----------------------------------------------------------------

$(REPORT).html: $(REPORT).qmd reports/references.bib $(FIGURES) $(TABLES) \
		data/processed/otter_population.csv data/processed/analysis_data.csv
	uv run quarto render $<

# ---- 7. Publish for GitHub Pages ------------------------------------------------

docs/index.html: $(REPORT).html
	cp $< $@

docs/.nojekyll:
	touch $@
