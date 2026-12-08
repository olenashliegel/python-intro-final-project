# Earthquake Explorer

Earthquake Explorer is a command-line program that helps users explore earthquake data around the world. Users can view, filter, sort, and compare earthquake data from different regions and time periods.

## API

This project uses the [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/).

The program uses the earthquake ID, location, time, magnitude, depth, latitude, and longitude. An internet connection is required to get data from the API. No API key is needed.

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/olenashliegel/python-intro-final-project
   cd python-intro-final-project
   ```

2. Create and activate a virtual environment:
   Windows:
   ```bash
   python -m venv .venv
   .\.venv\scripts\activate
   ```
   macOS/Linux:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
Run the program from the project folder:
```bash
python main.py
```
### First, select a region:
- Worldwide
- North America
- South America
- Europe
- Asia
- Africa
- Australia and Oceania
- Antarctica

### Next, select a time period:
- Last 24 hours
- Last 3 days
- Last 7 days
- Last 30 days

The program gets data from the API, processes it, and shows the number of received, processed, and skipped records. After that, the operation menu appears.

Enter a menu option number to select an operation. Use 0 to go back or exit the program, depending on the current menu.

All dates and times are displayed in UTC. Earthquake depth is displayed in kilometers.

## CLI Interactions

**Show all earthquakes** — display all processed earthquakes for the selected region and time period.

**Filter by magnitude** — enter a value between 0 and 12 to see earthquakes with a magnitude greater than that value.

**Sort by depth** — display earthquakes from the smallest depth to the largest depth.

**Show top 10 strongest earthquakes** — display up to 10 earthquakes with the highest magnitude.

**Show statistics** — display the total number of earthquakes and the minimum, maximum, and average values for magnitude and depth.

**Compare earthquake activity by region** — select another region and compare earthquake statistics for the same time period.

**Compare earthquake activity by time period** — compare the selected time period with the previous period of the same length. The program also shows the change in the number of earthquakes and the percentage change when it is possible to calculate it.

**Change time period** — select a new time period without changing the region.

**Change region** — select a new region.

**Exit** — close the program.

## Extension Track — to be added

## Region Configuration
The regions.csv file contains region names and geographic coordinates. The program needs this file to run.

I created approximate geographic boundaries for the regions with the help of AI. These coordinates are not from an official geographic data source.

Each region is defined by a rectangular area using minimum and maximum latitude and longitude. These areas do not exactly follow continent or country borders. Some areas may overlap, and some locations may be included in a different region than expected.

The Worldwide option does not use geographic limits.

For the Worldwide option, all four coordinate fields in regions.csv are empty. The program passes these empty values to the API. I tested this option, and the API returned earthquake data successfully.

The number and order of regions in regions.csv must match the region menu. Worldwide must be the first region in the file.

## Data Processing and Error Handling

The program converts the API response into a list of dictionaries. It skips records with missing IDs or invalid magnitude or coordinate values. Missing location names and time values are displayed as N/A.

When comparing time periods, the program removes duplicate earthquakes by ID from the previous period if they also appear in the current period.

The program handles API connection errors, request timeouts, invalid user input, and a missing region configuration file. It can also work with empty earthquake data without crashing during analysis.