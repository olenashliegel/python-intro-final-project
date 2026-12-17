# Earthquake Explorer

Earthquake Explorer is a command-line program for working with earthquake data around the world. Users can view, filter, sort, compare, export data and create charts for different regions and time periods. The program also cleans and checks the data before using it.

## API

I use the [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/) in this project. I use two endpoints:

- `query` — to get earthquake records in GeoJSON format.
- `count` — to get the number of earthquakes for the regional activity chart.

The program uses earthquake ID, location, time, magnitude, depth, latitude, and longitude. I request only earthquake events. The program needs an internet connection, but it does not need an API key.

## Installation

Use Python 3.12 or newer. Your Python version should also work with the packages in `requirements.txt`.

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

The program gets data from the API and processes it. You can see how many records were received, processed, and skipped. Then you will see the operation menu.

Enter a number to select an operation. Use `0` to go back or exit, depending on the menu.

All dates and times are displayed in UTC. Earthquake depth is displayed in kilometers.

## CLI Interactions

- **Show all earthquakes** — show all processed earthquakes for the selected region and period.
- **Filter by magnitude** — enter a number from 0 to 12. The program shows earthquakes with a magnitude greater than this number.
- **Sort by depth** — show earthquakes from the smallest depth to the largest.
- **Show top 10 strongest earthquakes** — show up to 10 earthquakes with the highest magnitude.
- **Show statistics** — show the total number of earthquakes, minimum, maximum, and average magnitude and depth.
- **Compare earthquake activity by region** — select another region and compare statistics for the same period.
- **Compare earthquake activity by time period** — compare the selected period with the previous period of the same length. The program also shows the difference in counts and the percentage change if it can be calculated.
- **Change time period** — select another period and keep the same region.
- **Change region** — select another region.
- **Export data to CSV** — save earthquake records or statistics to CSV. You can also export results from the comparison menu.
- **Visualization** — create an earthquake activity chart or a magnitude vs. depth scatter plot. Both charts use the selected time period and are saved as PNG files.
- **Exit** — close the program.

## Extension Track

**Primary extension: Option B — Data Cleaning and CSV Export**

For Week 11, I added data cleaning, validation, and CSV export to my CLI program. I wanted to keep as much useful data as possible. At the same time, I did not want incorrect data to change the statistics or make the program crash.

**Additional extension: Option A — Visualization**

I also decided to make two charts with Matplotlib. It is easier to see some information on a chart than in a table with a lot of numbers. Users can open both charts from the CLI and save them as PNG files.

## Region Configuration

The `regions.csv` file contains region names and coordinates. The program needs this file to run.

I created approximate boundaries for the regions with the help of AI. I did not take these coordinates from an official geographic data source.

Each region is a rectangle with minimum and maximum latitude and longitude. These rectangles do not follow the exact borders of continents or countries. Some regions can overlap. Some locations can also be in a different region than expected.

We cannot add all regional counts together to get the worldwide count. Some earthquakes can be counted more than once, and some can be outside all these rectangles.

The Worldwide option has no geographic limits. All four coordinate fields for Worldwide in `regions.csv` are empty. The program sends these empty values to the API.

The number and order of regions in the CSV file must be the same as in the region menu. Worldwide must be first.

## Data Cleaning Decisions

The API returns data in GeoJSON format. I take seven fields from each earthquake and save them in a dictionary. I divided these fields into two groups. Some fields are necessary for analysis. Other fields can be missing, but I can still use the earthquake record.

| Field | Expected type | Cleaning decision |
| --- | --- | --- |
| `id` | String | Skip the record if the ID is missing, empty, or not a string. |
| `mag` | Float | Convert to `float`. Skip the record if the value is missing, cannot be converted, is `NaN`, or is infinite. Negative values are allowed. |
| `depth` | Float | Convert to `float`. Skip the record if the value is missing, cannot be converted, is `NaN`, or is infinite. Negative values are allowed. |
| `latitude` | Float | Convert to `float`. Skip the record if the value is missing, invalid, not finite, or outside -90 to 90 degrees. |
| `longitude` | Float | Convert to `float`. Skip the record if the value is missing, invalid, not finite, or outside -180 to 180 degrees. |
| `place` | String | Use `N/A` if the value is missing, empty, or not a string. Keep the record. |
| `time` | Integer (Unix timestamp in milliseconds) | Use `N/A` if the time is missing, not an integer (including Boolean values), in the future, or cannot be converted to a valid datetime. Keep the record. Valid times are shown and exported in UTC. |

### Why I made these decisions

- **Required fields:** I skip earthquakes with incorrect IDs, magnitude, depth, or coordinates. I need these fields for identification and analysis. If I put zero instead of an incorrect number, it can change the statistics.
- **Optional fields:** I keep earthquakes without a valid location name or time. I can still use them to analyze magnitude and depth. I use `N/A` because I do not want to make up missing information.
- **Negative magnitude and depth:** I decided to keep negative values. Small earthquakes can have a negative magnitude, and USGS can also report negative depth. It does not always mean that the data is wrong.
- **Non-finite numbers:** `NaN` and infinity can pass the conversion to `float`. But I cannot use these values for normal statistical calculations, so I check them separately.
- **Invalid timestamps:** Even if the time is an integer, it can still be incorrect. Very large or small numbers can cause errors during conversion. I handle `OverflowError`, `OSError`, and `ValueError` and use `N/A` instead of removing the whole record.
- **Empty datasets:** Zero earthquakes is also a valid result. The program shows a count of zero and `N/A` for statistics that cannot be calculated. This way it does not divide by zero or show incorrect statistics.
- **Duplicate records in time comparisons:** The current and previous periods have a common time boundary. If the same earthquake ID is in both periods, I remove it from the previous period. I do not remove duplicates in regional comparisons because one earthquake can be in both regional rectangles.

## CSV Export

I use `csv.DictWriter` to save cleaned data to CSV files with UTF-8 encoding. The program saves all CSV files in the `export_data/` folder and creates this folder if it does not exist.

### Export options

From the main operation menu, users can export:

- All earthquakes
- Earthquakes above a selected magnitude
- Earthquakes sorted by depth in ascending order
- Up to 10 strongest earthquakes
- Earthquake statistics

Users can also export the results after comparing two regions or two time periods.

### CSV structure

CSV files with individual earthquakes have these columns:

```text
id,time_utc,magnitude,depth (km),latitude,longitude,place
```

I keep the full location name and do not round numeric values to two decimal places in these files. Time is saved as a readable UTC date and time, or `N/A` if there is no valid time.

Statistics files have two columns: `Metric` and `Value`. They contain the total count and the minimum, maximum, and average magnitude and depth.

Regional comparison files have a `Metric` column and a column for each of the two regions. Time comparison files have `Metric`, `Current`, and `Previous` columns. They also contain the start and end times in UTC for both periods.

### File names

The file name contains the region, period length, export type, and UTC time when the file was created. For regional comparisons, the name contains both regions. I replace spaces in region names with underscores.

Example CSV files included in the `export_data/` folder:

- All earthquakes: [`Australia_and_Oceania_30days_all_2026_12_14_07_45_56.csv`](export_data/Australia_and_Oceania_30days_all_2026_12_14_07_45_56.csv)
- Filtered by magnitude: [`Australia_and_Oceania_30days_filtered_by_mag_2026_12_14_07_46_04.csv`](export_data/Australia_and_Oceania_30days_filtered_by_mag_2026_12_14_07_46_04.csv)
- Sorted by depth: [`Australia_and_Oceania_30days_sorted_by_depth_2026_12_14_07_46_07.csv`](export_data/Australia_and_Oceania_30days_sorted_by_depth_2026_12_14_07_46_07.csv)
- Top 10 strongest earthquakes: [`Australia_and_Oceania_30days_top_10_2026_12_14_07_46_11.csv`](export_data/Australia_and_Oceania_30days_top_10_2026_12_14_07_46_11.csv)
- Statistics: [`Australia_and_Oceania_30days_statistics_2026_12_14_07_46_16.csv`](export_data/Australia_and_Oceania_30days_statistics_2026_12_14_07_46_16.csv)
- Regional comparison: [`Australia_and_Oceania_North_America_30days_regions_comparison_2026_12_14_07_46_35.csv`](export_data/Australia_and_Oceania_North_America_30days_regions_comparison_2026_12_14_07_46_35.csv)
- Time period comparison: [`Australia_and_Oceania_30days_periods_comparison_2026_12_14_07_46_42.csv`](export_data/Australia_and_Oceania_30days_periods_comparison_2026_12_14_07_46_42.csv)

If no earthquakes match the selected criteria, the program still saves a CSV file with column headers and tells the user that there are no records. I decided to keep the empty file because it is also a result. It has the same structure as other CSV files.

If the program cannot save a file, it shows an error message. For comparison exports, the user can try again or go back to the comparison menu.

## Visualization

I use `matplotlib` to create two charts. In `main.py` I get, validate, and analyze the data. In `visualization.py` I create charts, set their style, display them, and save PNG files.

Select **10. Visualization** in the operation menu. Then select one of the two charts.

### 1. Earthquake Activity by Region

**Question:** Which regions have more earthquakes? Are these also the regions with more strong earthquakes (magnitude 5.0 or higher)?

This visualization has two horizontal bar charts. The first chart shows all earthquakes by region. The second chart shows only earthquakes with a magnitude of 5.0 or higher. Both charts use the same regions and time period. Each bar has a number showing the count.

I sort the regions by the total number of earthquakes, with the highest count at the top. Both charts have the same order of regions. It is easier to compare counts for one region this way.

The chart uses all seven geographic regions, no matter which region the user selected before. I do not include Worldwide because it contains the whole world.

**Why I chose this chart type:** Horizontal bars are easy to compare and there is enough space for long region names. I made two separate charts because the number of strong earthquakes can be much smaller than the total number. It would be harder to see the small bars on one common scale.

For this chart, I use the `count` endpoint. I do not need to download all earthquake records because I only need the numbers. I check that the counts are integers and not negative. The strong earthquake count also cannot be greater than the total count. I skip regions with incorrect or missing counts, but keep regions with zero counts. If there are no valid regional counts, the program does not create the chart.

**Main takeaway:** A region with a lot of earthquakes does not always have the most strong earthquakes. With these two charts, we can compare both types of activity. The result depends on the selected period and magnitude threshold. The numbers are based on the USGS catalog and our approximate regions. They are not an exact geographic distribution of all earthquakes in the world.

Example PNG: [Earthquake Activity by Region — Last 3 days](visualization/Earthquake_Activity_by_Region_period_last_3days_2026_12_14_07_44_07.png).

### 2. Magnitude vs. Depth (Scatter Plot)

**Question:** Is there a linear relationship between earthquake depth and magnitude? Is it different in the selected region and worldwide?

Each point on the chart is one earthquake. The X axis shows depth in kilometers, and the Y axis shows magnitude. I show earthquakes from the selected region in orange and worldwide earthquakes in blue-gray in the background. Both datasets have the same start and end times.

If the user selects Worldwide, I use only the data that is already loaded. For another region, I use the already processed regional data and make one more API request for worldwide data for the same period.

I do not remove the selected region's earthquakes from the worldwide data. I want to compare this region with the whole world, not with the rest of the world.

**Why I chose this chart type:** A scatter plot is useful when we want to compare two numeric values. We can see individual points, groups of points, unusual values, and possible relationships. I use different colors and transparency, and draw the regional points in front of the worldwide points. This makes the selected region easier to see.

I use `statistics.correlation()` to calculate Pearson's correlation coefficient for each dataset separately. In the legend I show `r` (the correlation coefficient) with two decimal places and `n` (the number of earthquakes).

The coefficient can be from -1 to 1. A positive value means a positive linear relationship, and a negative value means a negative linear relationship. A value close to zero means a weak or no linear relationship.

If there are fewer than two earthquakes, or if all depth or all magnitude values are the same, I cannot calculate the coefficient. I show `N/A` instead of zero. The program can still create the chart, even if a dataset is empty. If the extra API request for worldwide data fails, I do not create the chart. The user can try again or go back to the operation menu.

**Main takeaway:** We can use this chart to see if there is a linear relationship between depth and magnitude. We can also compare the strength and direction of this relationship in the selected region and in the world. The number of earthquakes helps us understand the result. A coefficient close to zero does not mean there is no other type of relationship. Correlation also does not mean that one value causes the other. The result depends on the region and period.

Example PNG files:

- [Australia and Oceania vs. Worldwide — Last 30 days](visualization/Magnitude_vs_Depth_Australia_and_Oceania_vs_WorldWide_period_last_30days_2026_12_14_07_45_02.png)
- [Worldwide — Last 3 days](visualization/Magnitude_vs_Depth_WorldWide_period_last_3days_2026_12_14_07_44_22.png)

### PNG export

Both charts are saved as PNG files with 300 DPI in the `visualization/` folder. The program creates this folder if it does not exist. The chart also opens in a Matplotlib window. Close this window to continue working with the CLI.

PNG file names contain the chart type, period length, and UTC time when the file was created. For the scatter plot, the name also contains the selected region and, if used, the worldwide comparison region.

If the program cannot save the PNG file, it shows an error message but still displays the chart.

## Data Processing and Error Handling

I divided the program into functions for API requests, data processing, validation, analysis, formatting, CSV export, and visualization. The main program is in `main.py`, and the chart functions are in `visualization.py`.

I use these modules from the Python standard library:

- `csv` — to read region configuration and save CSV files.
- `datetime` — to work with UTC time, convert timestamps, and create file names.
- `math` — to check numeric values.
- `os` — to create folders and file paths.
- `statistics` — to calculate Pearson's correlation coefficient.

I also use two external libraries: `requests` for API requests and `matplotlib` for charts.

The program handles API errors, timeouts, incorrect menu choices and magnitude input, a missing region configuration file, and an incorrect number of regions in the CSV file. It also handles invalid earthquake data and regional counts, empty datasets, correlation that cannot be calculated, and errors when saving CSV or PNG files.

## Project Status

The main CLI functionality from Week 10 and both extensions from Week 11 are implemented: data cleaning with CSV export and visualization.

## Video Demo

[Demo](https://youtu.be/8eMYlRO5fAg)
