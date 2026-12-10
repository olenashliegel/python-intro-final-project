# Earthquake Explorer

Earthquake Explorer is a command-line program that helps users explore earthquake data around the world. Users can view, filter, sort, compare, and export earthquake data from different regions and time periods. The program also cleans and validates data before analysis and export.

## API

This project uses the [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/) to get earthquake data in GeoJSON format.

The program uses the earthquake ID, location, time, magnitude, depth, latitude, and longitude. An internet connection is required to get data from the API. No API key is needed.

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/olenashliegel/python-intro-final-project.git
   cd python-intro-final-project
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```

3. Activate the virtual environment:

   Windows (PowerShell):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the program from the project folder:

```bash
python main.py
```

First, select a region:

- Worldwide
- North America
- South America
- Europe
- Asia
- Africa
- Australia and Oceania
- Antarctica

Next, select a time period:

- Last 24 hours
- Last 3 days
- Last 7 days
- Last 30 days

The program gets data from the API, processes it, and shows the number of received, processed, and skipped records. After that, the operation menu appears.

Enter a menu option number to select an operation. Use `0` to go back or exit the program, depending on the current menu.

All dates and times are displayed in UTC. Earthquake depth is displayed in kilometers.

## CLI Interactions

- **Show all earthquakes** — display all processed earthquakes for the selected region and time period.
- **Filter by magnitude** — enter a value between 0 and 12 to see earthquakes with a magnitude greater than that value.
- **Sort by depth** — display earthquakes from the smallest depth to the largest depth.
- **Show top 10 strongest earthquakes** — display up to 10 earthquakes with the highest magnitude.
- **Show statistics** — display the total number of earthquakes and the minimum, maximum, and average values for magnitude and depth.
- **Compare earthquake activity by region** — select another region and compare earthquake statistics for the same time period.
- **Compare earthquake activity by time period** — compare the selected time period with the previous period of the same length. The program also shows the change in the number of earthquakes and the percentage change when it is possible to calculate it.
- **Change time period** — select a new time period without changing the region.
- **Change region** — select a new region.
- **Export data to CSV** — export earthquake records or statistics for the selected region and time period. Comparison results can also be exported from the comparison menu.
- **Exit** — close the program.

## Extension Track

**Option B — Data Cleaning and CSV Export**

For Week 11, I added data validation and CSV export to the original CLI program. I wanted to keep as much useful earthquake data as possible without allowing invalid values to affect the analysis or cause the program to crash.

## Region Configuration

The `regions.csv` file contains region names and geographic coordinates. The program needs this file to run.

I created approximate geographic boundaries for the regions with the help of AI. These coordinates are not from an official geographic data source.

Each region is defined by a rectangular area using minimum and maximum latitude and longitude. These areas do not exactly follow continent or country borders. Some areas may overlap, and some locations may be included in a different region than expected.

The Worldwide option does not use geographic limits. Its four coordinate fields in `regions.csv` are empty. The program passes these empty values to the API.

The number and order of regions in `regions.csv` must match the region menu. Worldwide must be the first region in the file.

## Data Cleaning Decisions

The USGS API returns earthquake data in GeoJSON format. The program extracts seven fields from each earthquake and stores them in a dictionary. I divided these fields into two groups: fields required for analysis and fields that can be missing without making the entire record unusable.

| Field | Expected type | Cleaning decision |
| --- | --- | --- |
| `id` | String | Skip the record if the ID is missing, empty, or not a string. |
| `mag` | Float | Convert to `float`. Skip the record if the value is missing, cannot be converted, is `NaN`, or is infinite. Negative magnitudes are allowed. |
| `depth` | Float | Convert to `float`. Skip the record if the value is missing, cannot be converted, is `NaN`, or is infinite. Negative depths are allowed. |
| `latitude` | Float | Convert to `float`. Skip the record if the value is missing, invalid, not finite, or outside the range from -90 to 90 degrees. |
| `longitude` | Float | Convert to `float`. Skip the record if the value is missing, invalid, not finite, or outside the range from -180 to 180 degrees. |
| `place` | String | Replace missing, empty, or non-string values with `N/A`. Keep the record. |
| `time` | Integer (Unix timestamp in milliseconds) | Replace missing values, non-integer values (including Boolean values), future timestamps, and timestamps that cannot be converted to a valid datetime with `N/A`. Keep the record. Valid timestamps are formatted in UTC for display and export. |

### Why I made these decisions

- **Required fields:** I skip records with invalid IDs, magnitude, depth, or coordinates. These fields identify the earthquake and provide the numeric data needed for reliable analysis. Replacing invalid numeric values with zero would introduce incorrect information and could affect the statistics.
- **Optional fields:** I keep earthquakes with missing location names or invalid timestamps because their remaining data can still be useful for magnitude and depth analysis. I use `N/A` to show that information is unavailable instead of inventing a value.
- **Negative magnitude and depth:** I do not reject these values just because they are negative. Small earthquakes can have negative magnitudes, and USGS can report negative depths. Removing them would discard potentially valid data.
- **Non-finite numbers:** Values such as `NaN` and infinity can pass float conversion but are not suitable for statistical calculations. I check them separately.
- **Invalid timestamps:** An integer is not necessarily a valid timestamp. Extremely large or small values may cause an exception during conversion. I handle `OverflowError`, `OSError`, and `ValueError` and replace the invalid time with `N/A` rather than losing the entire record.
- **Empty datasets:** A dataset with no earthquakes is a valid result. The program reports zero earthquakes and uses `N/A` for statistics that cannot be calculated. This avoids division by zero and misleading minimum, maximum, or average values.
- **Duplicate records in time comparisons:** The current and previous periods share a boundary. If an earthquake ID appears in both periods, I remove it from the previous period so that the same earthquake is not counted twice in the comparison. I do not remove shared records in regional comparisons because the geographic areas can overlap and an earthquake may belong to both selected areas.

## CSV Export

The program uses `csv.DictWriter` to export cleaned data into UTF-8 CSV files. All generated files are saved in the `export_data/` folder, which is created automatically if needed.

### Export options

From the main operation menu, users can export:

- All earthquakes
- Earthquakes above a selected magnitude
- Earthquakes sorted by depth in ascending order
- Up to 10 strongest earthquakes
- Earthquake statistics

After comparing two regions or two time periods, users can also export the comparison results.

### CSV structure

Individual earthquake exports contain the following columns:

```text
id,time_utc,magnitude,depth (km),latitude,longitude,place
```

The exported records keep the full location name and the numeric values without rounding them to two decimal places. Times are exported as readable UTC dates and times, or `N/A` if unavailable.

Statistics exports contain two columns: `Metric` and `Value`. They include the total earthquake count and the minimum, maximum, and average magnitude and depth. Regional comparison files contain a `Metric` column and one column for each selected region. Time period comparison files contain `Metric`, `Current`, and `Previous` columns, including the start and end times in UTC for both periods.

### File names

File names include the selected region, period length, export type, and a UTC timestamp showing when the file was generated. For regional comparisons, both region names are included. Spaces in region names are replaced with underscores.

Example CSV files included in the `export_data/` folder:

- All earthquakes: [`WorldWide_1day_all_2026_12_10_10_23_50.csv`](export_data/WorldWide_1day_all_2026_12_10_10_23_50.csv)
- Filtered by magnitude: [`WorldWide_1day_filtered_by_mag_2026_12_10_10_24_04.csv`](export_data/WorldWide_1day_filtered_by_mag_2026_12_10_10_24_04.csv)
- Sorted by depth: [`WorldWide_1day_sorted_by_depth_2026_12_10_10_24_11.csv`](export_data/WorldWide_1day_sorted_by_depth_2026_12_10_10_24_11.csv)
- Top 10 strongest earthquakes: [`WorldWide_1day_top_10_2026_12_10_10_24_17.csv`](export_data/WorldWide_1day_top_10_2026_12_10_10_24_17.csv)
- Statistics: [`WorldWide_1day_statistics_2026_12_10_10_24_20.csv`](export_data/WorldWide_1day_statistics_2026_12_10_10_24_20.csv)
- Time period comparison: [`WorldWide_1day_periods_comparison_2026_12_10_10_24_42.csv`](export_data/WorldWide_1day_periods_comparison_2026_12_10_10_24_42.csv)

If no earthquakes match the selected criteria, the program still creates a CSV file with column headers and informs the user that no records were exported. I chose to keep this file because an empty result is useful information, and a consistent CSV structure makes the file suitable for further processing.

If a file cannot be saved, the program displays an error message. When exporting a comparison, a failed export allows the user to try again or return to the comparison menu.

## Data Processing and Error Handling

The program separates API requests, data processing, validation, analysis, formatting, and CSV export into functions. It uses the standard library modules `csv` for reading and writing CSV files, `datetime` for UTC time calculations and formatting, `math` for numeric validation, and `os` for creating the export folder and building file paths.

The program handles request errors, timeouts, invalid menu choices, invalid magnitude input, missing region configuration files, and a mismatch between the number of configured regions and the region menu. It also handles invalid earthquake values, empty datasets, and file export errors.

## Project Status

The main CLI functionality from Week 10 and the Option B extension from Week 11 are complete.

## Video Demo

TBD
