# ===== Imports =====

import requests
import csv
import math
import os
import statistics
from visualization import (
    create_earthquake_activity_by_region_barh,
    create_scatter_plot_magnitude_depth_dependency,
)
from datetime import datetime, timezone, timedelta

# ===== Constants =====

API_QUERY_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
API_COUNT_URL = "https://earthquake.usgs.gov/fdsnws/event/1/count"
CSV_PATH = "regions.csv"
MIN_MAGNITUDE = 5
REGIONS_OPTIONS = ["1", "2", "3", "4", "5", "6", "7", "8"]
OPERATION_OPTIONS = [
    "1",
    "2",
    "3",
    "4",
    "5",
    "6",
    "9",
    "10",
]
TIME_OPTIONS = {
    "1": 1,
    "2": 3,
    "3": 7,
    "4": 30,
}
MAX_PLACE_COLUMN_LENGTH = 60
STRONGEST_RECORDS_COUNT = 10
MENU_REGION_TEXT = """
Select a region:
1. Worldwide
2. North America
3. South America
4. Europe
5. Asia
6. Africa
7. Australia and Oceania
8. Antarctica

0. """
MENU_TIME_PERIOD_TEXT = """
Select a time period:
1. Last 24 hours
2. Last 3 days
3. Last 7 days
4. Last 30 days

0. """
MENU_OPERATION_TEXT = """
Select an operation:
1. Show all earthquakes
2. Filter by magnitude (above specified value)
3. Sort by depth (ascending)
4. Show top 10 strongest earthquakes
5. Show statistics
6. Compare earthquake activity

7. Change time period
8. Change region

9. Export data to CSV
10. Visualization

0. """

MENU_EXPORT_TEXT = """
Select data to export to CSV:
1. Export all earthquakes
2. Export filtered by magnitude (above specified value)
3. Export sorted by depth (ascending)
4. Export top 10 strongest earthquakes
5. Export statistics

0. """

MENU_EXPORT_COMPARISON_TEXT = """
Would you like to export to CSV?

1. Yes
0. """

MENU_ACTIVITY_TEXT = """
Compare earthquake activity:
1. Compare regions
2. Compare time periods

0. """

MENU_VISUALIZATION_TEXT = """
Select a visualization:
1. Earthquake activity by region
2. Magnitude vs. Depth (Scatter Plot)

0. """


MENU_RANGE_0_1 = "0 - 1"
MENU_RANGE_0_9 = "0 - 9"
MENU_RANGE_0_8 = "0 - 8"
MENU_RANGE_0_4 = "0 - 4"
MENU_RANGE_0_2 = "0 - 2"
MENU_RANGE_0_5 = "0 - 5"
MENU_EXIT_TEXT = "Exit"
MENU_BACK_TEXT = "Back"
MENU_RANGE_0_10 = "0 - 10"
MENU_BACK_TO_COMPARISON_TEXT = "Back to the comparison menu"
MENU_BACK_TO_OPERATION_TEXT = "Back to the operation menu"
EXPORT_DICTIONARY = {
    "1": "all",
    "2": "filtered_by_mag",
    "3": "sorted_by_depth",
    "4": "top_10",
    "5": "statistics",
    "6": "regions_comparison",
    "7": "periods_comparison",
}
EXPORT_FOLDER_NAME = "export_data"
TIME_PERIOD_RETRY_MESSAGE = (
    "Please select a time period to try again or choose 0 to return to the region menu."
)
VISUALIZATION_RETRY_MESSAGE = (
    "An error occurred. Please try again or choose 0 to return to the operation menu."
)
REGION_FOR_COMPARISON = "WorldWide"

# ===== CSV Operations =====


def load_regions_coordinates(csv_path):
    file_data = []
    try:
        with open(csv_path, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                file_data.append(row)
    except FileNotFoundError:
        print(f"{csv_path} is not found. Please make sure that file exists")
        return None
    return file_data


def prepare_choice_regions_dictionary(file_data, user_choice_options):
    choice_regions = {}
    for i in range(len(user_choice_options)):
        key = user_choice_options[i]
        value = file_data[i]
        choice_regions[key] = value
    return choice_regions


def prepare_export_filepath(time_period, region, operation, new_region=""):
    suffix = "" if time_period == 1 else "s"
    if not os.path.exists(EXPORT_FOLDER_NAME):
        os.makedirs(EXPORT_FOLDER_NAME)
    if new_region != "":
        new_region_addition = new_region.replace(" ", "_") + "_"
    else:
        new_region_addition = ""
    file_name = f"{region.replace(' ', '_')}_{new_region_addition}{time_period}day{suffix}_{operation}_{datetime.now(tz=timezone.utc).strftime('%Y_%m_%d_%H_%M_%S')}.csv"
    return os.path.join(EXPORT_FOLDER_NAME, file_name)


def export_earthquakes_to_csv(earthquakes, region, time_period, operation):
    original_earthquakes_fields = [
        "id",
        "time",
        "mag",
        "depth",
        "latitude",
        "longitude",
        "place",
    ]
    earthquakes_csv_headers = {
        "id": "id",
        "time": "time_utc",
        "mag": "magnitude",
        "depth": "depth (km)",
        "latitude": "latitude",
        "longitude": "longitude",
        "place": "place",
    }
    try:
        file_path = prepare_export_filepath(
            time_period,
            region,
            operation,
        )
        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=original_earthquakes_fields,
            )
            writer.writerow(earthquakes_csv_headers)
            for earthquake in earthquakes:
                if earthquake["time"] != "N/A":
                    time_string = format_timestamp_to_utc(earthquake["time"])
                else:
                    time_string = earthquake["time"]
                formatted_earthquake = {
                    "id": earthquake["id"],
                    "time": time_string,
                    "mag": earthquake["mag"],
                    "depth": earthquake["depth"],
                    "latitude": earthquake["latitude"],
                    "longitude": earthquake["longitude"],
                    "place": earthquake["place"],
                }
                writer.writerow(formatted_earthquake)
    except OSError as e:
        print(f"""Unable to export data to a CSV file. Error: {e}
Please try again later.""")
    else:
        if len(earthquakes) == 0:
            print(
                f"No earthquakes matched the selected criteria. {file_path} exported with headers only"
            )
        else:
            print(f"{file_path} successfully exported")


def export_earthquakes_statistics_to_csv(
    earthquakes_statistics_dictionaries,
    region,
    time_period,
    operation,
    statistics_fields,
    new_region="",
):
    try:
        file_path = prepare_export_filepath(time_period, region, operation, new_region)
        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=statistics_fields,
            )
            writer.writeheader()
            writer.writerows(earthquakes_statistics_dictionaries)
    except OSError as e:
        print(f"""Unable to export data to a CSV file. Error: {e}
Please try again later.""")
        return False
    else:
        print(f"{file_path} successfully exported")
        return True


# ===== Date and Time Operations =====
def calculate_start_end_days(initial_end_date, time_period, delta=0):
    end_day = initial_end_date - timedelta(days=delta)
    start_day = end_day - timedelta(days=time_period)
    return end_day, start_day


def convert_timestamp_to_utc(timestamp):
    return datetime.fromtimestamp(timestamp / 1000, tz=timezone.utc)


# ===== API Operations =====


def prepare_parameters(
    initial_end_date, time_period, region, delta=0, minmagnitude=None
):
    end_date, start_date = calculate_start_end_days(
        initial_end_date, time_period, delta
    )
    end_date_string = convert_date_to_string(end_date)
    start_date_string = convert_date_to_string(start_date)
    min_latitude = region["minlatitude"]
    max_latitude = region["maxlatitude"]
    min_longitude = region["minlongitude"]
    max_longitude = region["maxlongitude"]
    params = {
        "format": "geojson",
        "eventtype": "earthquake",
        "starttime": start_date_string,
        "endtime": end_date_string,
        "minlatitude": min_latitude,
        "maxlatitude": max_latitude,
        "minlongitude": min_longitude,
        "maxlongitude": max_longitude,
        "minmagnitude": minmagnitude,
    }
    return params


def fetch_data(params, url):
    """Fetch data from the API. Returns the raw JSON response, or None."""
    try:
        response = requests.get(url, params=params, timeout=(3, 30))
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        print("Read timeout! Server took too long to respond.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error: could not fetch data. {e}")
        return None


def fetch_activity_by_region_data(initial_end_date, time_period, regions_dictionary):
    raw_region_counts = []
    raw_region_count = {}
    keys_list = []
    for key, value in regions_dictionary.items():
        if value["region"].lower() != REGION_FOR_COMPARISON.lower():
            keys_list.append(key)
    for key in keys_list:
        params = prepare_parameters(
            initial_end_date,
            time_period,
            regions_dictionary[key],
        )
        data = fetch_data(params, API_COUNT_URL)
        new_params = prepare_parameters(
            initial_end_date,
            time_period,
            regions_dictionary[key],
            minmagnitude=MIN_MAGNITUDE,
        )
        new_data = fetch_data(new_params, API_COUNT_URL)
        raw_region_count = {
            "region": regions_dictionary[key]["region"],
            "count": data,
            "strong_count": new_data,
        }
        raw_region_counts.append(raw_region_count)
    return raw_region_counts


def load_earthquake_data_with_feedback(
    region_choice, time_choice, regions_dictionary, initial_end_date, retry_message
):
    print("Fetching earthquake data from USGS API...")
    load_result = handle_earthquake_data(
        region_choice, time_choice, regions_dictionary, initial_end_date
    )
    if load_result is None:
        print("Unable to load earthquake data.")
        print(retry_message)
        return None
    else:
        print("Data successfully received.")
        (
            earthquakes,
            received_records,
            skipped_records,
            url_params,
        ) = load_result
        print("Data processing completed.")
    display_processing_summary(received_records, skipped_records)
    return earthquakes, url_params


def handle_earthquake_data(
    region_choice, time_choice, regions_dictionary, initial_end_date, delta=0
):
    region = regions_dictionary[region_choice]
    params = prepare_parameters(
        initial_end_date, TIME_OPTIONS[time_choice], region, delta
    )
    data = fetch_data(params, API_QUERY_URL)
    if data is None:
        return None
    else:
        earthquakes, received_records, skipped_records = process_data(data)
        earthquakes, skipped_records = validate_earthquake_fields(
            earthquakes, skipped_records
        )
        return (
            earthquakes,
            received_records,
            skipped_records,
            params,
        )


# ===== Data Processing =====


def process_activity_by_region_data(raw_region_counts):
    skipped_regions = 0
    region_counts = []
    for raw_region_count in raw_region_counts:
        try:
            if (
                raw_region_count["count"] is None
                or raw_region_count["strong_count"] is None
                or raw_region_count["count"].get("count") is None
                or raw_region_count["strong_count"].get("count") is None
                or type(raw_region_count["count"]["count"]) is not int
                or type(raw_region_count["strong_count"]["count"]) is not int
            ):
                skipped_regions += 1
            else:
                region_counts.append(
                    {
                        "region": raw_region_count["region"],
                        "count": raw_region_count["count"]["count"],
                        "strong_count": raw_region_count["strong_count"]["count"],
                    }
                )
        except (KeyError, TypeError, AttributeError):
            skipped_regions += 1
    return region_counts, skipped_regions


def process_data(data):
    """Extract and transform the fields you need. Returns a list of dictionaries, total received records count, skipped records count."""
    earthquakes = []
    skipped_records = 0
    received_records = 0
    if data is not None and data.get("features"):
        received_records = len(data["features"])
        for event in data["features"]:
            if event.get("id") and isinstance(event["id"], str):
                try:
                    mag = float(event["properties"]["mag"])
                    longitude = float(event["geometry"]["coordinates"][0])
                    latitude = float(event["geometry"]["coordinates"][1])
                    depth = float(event["geometry"]["coordinates"][2])
                except (ValueError, TypeError, KeyError, IndexError):
                    skipped_records += 1
                else:
                    try:
                        if event["properties"]["time"] is None:
                            time = "N/A"
                        elif not type(event["properties"]["time"]) is int:
                            time = "N/A"
                        else:
                            time = event["properties"]["time"]
                    except KeyError:
                        time = "N/A"
                    earthquakes.append(
                        {
                            "id": event["id"],
                            "mag": mag,
                            "longitude": longitude,
                            "latitude": latitude,
                            "depth": depth,
                            "place": (
                                event["properties"]["place"]
                                if event["properties"].get("place")
                                and isinstance(event["properties"]["place"], str)
                                else "N/A"
                            ),
                            "time": time,
                        }
                    )
            else:
                skipped_records += 1

    return earthquakes, received_records, skipped_records


def validate_activity_by_region_data(region_counts, skipped_regions):
    validated_region_counts = []
    for region_count in region_counts:
        if (
            region_count["count"] >= 0
            and region_count["strong_count"] >= 0
            and region_count["count"] >= region_count["strong_count"]
        ):
            validated_region_counts.append(region_count)
        else:
            skipped_regions += 1
    return validated_region_counts, skipped_regions


def validate_earthquake_fields(earthquakes, skipped_records):
    validated_earthquakes = []
    now_time = datetime.now(timezone.utc)
    for earthquake in earthquakes:
        if math.isnan(earthquake["mag"]) or math.isinf(earthquake["mag"]):
            skipped_records += 1
        elif math.isnan(earthquake["depth"]) or math.isinf(earthquake["depth"]):
            skipped_records += 1
        elif (
            math.isnan(earthquake["latitude"])
            or math.isinf(earthquake["latitude"])
            or earthquake["latitude"] < -90
            or earthquake["latitude"] > 90
        ):
            skipped_records += 1
        elif (
            math.isnan(earthquake["longitude"])
            or math.isinf(earthquake["longitude"])
            or earthquake["longitude"] < -180
            or earthquake["longitude"] > 180
        ):
            skipped_records += 1
        else:
            validate_time_field(earthquake, now_time)
            validated_earthquakes.append(earthquake)
    return (validated_earthquakes, skipped_records)


def validate_time_field(earthquake, now_time):
    try:
        if earthquake["time"] != "N/A":
            time = convert_timestamp_to_utc(earthquake["time"])
            if time > now_time:
                earthquake["time"] = "N/A"
    except (OverflowError, OSError, ValueError):
        earthquake["time"] = "N/A"
    return earthquake


# ===== Data Analysis =====


def calculate_correlation(region_scatter_data):
    try:
        r = statistics.correlation(
            region_scatter_data["depth_list_x"],
            region_scatter_data["magnitudes_list_y"],
        )
    except statistics.StatisticsError:
        print("Correlation cannot be calculated.")
        return None
    else:
        return r


def filter_by_magnitude(earthquakes, min_magnitude):
    filtered_earthquakes = []
    for earthquake in earthquakes:
        if earthquake["mag"] > min_magnitude:
            filtered_earthquakes.append(earthquake)
    return filtered_earthquakes


def get_depth(earthquake):
    return earthquake["depth"]


def get_magnitude(earthquake):
    return earthquake["mag"]


def get_count(region_counts):
    return region_counts["count"]


def sort_by_depth(earthquakes):
    sorted_earthquakes = sorted(earthquakes, key=get_depth)
    return sorted_earthquakes


def sort_by_count(region_counts):
    sorted_regions = sorted(region_counts, key=get_count)
    return sorted_regions


def calculate_statistic_parameters(earthquakes, key, function):
    length = len(earthquakes)
    parameter_sum = sum(earthquake[key] for earthquake in earthquakes)
    min_parameter_earthquake = min(earthquakes, key=function)
    max_parameter_earthquake = max(earthquakes, key=function)
    average = parameter_sum / length
    statistic_params = {
        "min": min_parameter_earthquake[key],
        "max": max_parameter_earthquake[key],
        "average": average,
    }
    return statistic_params


def get_top_earthquakes_by_magnitude(earthquakes, count_to_display):
    sorted_earthquakes = sorted(earthquakes, key=get_magnitude, reverse=True)
    length_sorted_earthquakes = len(sorted_earthquakes)
    top_earthquakes = []
    if length_sorted_earthquakes < count_to_display:
        count_to_display = length_sorted_earthquakes
    for i in range(count_to_display):
        top_earthquakes.append(sorted_earthquakes[i])
    return top_earthquakes


def calculate_activity_change(total_current, total_previous):
    delta_count = total_current - total_previous
    if total_previous != 0:
        delta_percentage = (total_current - total_previous) * 100 / total_previous
    else:
        delta_percentage = None
    delta_dictionary = {
        "delta_count": delta_count,
        "delta_percentage": delta_percentage,
    }
    return delta_dictionary


def remove_duplicate_earthquakes(earthquakes, new_earthquakes):
    ids_list = []
    updated_new_earthquakes = []
    for earthquake in earthquakes:
        ids_list.append(earthquake["id"])
    for new_earthquake in new_earthquakes:
        if new_earthquake["id"] not in ids_list:
            updated_new_earthquakes.append(new_earthquake)
    return updated_new_earthquakes


# ===== Data Formatting =====


def format_timestamp_to_utc(timestamp):
    return convert_timestamp_to_utc(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def prepare_data_for_scatter_plot(earthquakes, region):
    magnitudes_list_y = []
    depth_list_x = []
    for earthquake in earthquakes:
        depth_list_x.append(earthquake["depth"])
        magnitudes_list_y.append(earthquake["mag"])
    return {
        "region": region,
        "depth_list_x": depth_list_x,
        "magnitudes_list_y": magnitudes_list_y,
    }


def prepare_comparison_statistics(earthquakes, new_earthquakes, is_delete_duplicates):
    if new_earthquakes is not None:
        if is_delete_duplicates:
            new_earthquakes = remove_duplicate_earthquakes(earthquakes, new_earthquakes)
        earthquakes_params_dictionary = (
            prepare_statistics(earthquakes)
            if len(earthquakes)
            else prepare_empty_statistics()
        )
        earthquakes_new_params_dictionary = (
            prepare_statistics(new_earthquakes)
            if len(new_earthquakes)
            else prepare_empty_statistics()
        )
        return earthquakes_params_dictionary, earthquakes_new_params_dictionary


def prepare_statistics(earthquakes):
    length = len(earthquakes)
    mag_params = calculate_statistic_parameters(earthquakes, "mag", get_magnitude)
    depth_params = calculate_statistic_parameters(earthquakes, "depth", get_depth)
    mag_params_string_dictionary = format_params_dictionary(mag_params)
    depth_params_string_dictionary = format_params_dictionary(depth_params)
    earthquakes_params_dictionary = {
        "total": length,
        "mag": mag_params_string_dictionary,
        "depth": depth_params_string_dictionary,
    }
    return earthquakes_params_dictionary


def prepare_empty_statistics():
    length = 0
    earthquakes_params_dictionary = {
        "total": length,
        "mag": {
            "min": "N/A",
            "max": "N/A",
            "average": "N/A",
        },
        "depth": {
            "min": "N/A",
            "max": "N/A",
            "average": "N/A",
        },
    }
    return earthquakes_params_dictionary


def prepare_statistics_for_csv(earthquakes_params_dictionary):
    earthquakes_statistics_dictionaries = [
        {
            "Metric": "Total earthquakes",
            "Value": earthquakes_params_dictionary["total"],
        },
        {
            "Metric": "Min magnitude",
            "Value": earthquakes_params_dictionary["mag"]["min"],
        },
        {
            "Metric": "Max magnitude",
            "Value": earthquakes_params_dictionary["mag"]["max"],
        },
        {
            "Metric": "Average magnitude",
            "Value": earthquakes_params_dictionary["mag"]["average"],
        },
        {
            "Metric": "Min depth (km)",
            "Value": earthquakes_params_dictionary["depth"]["min"],
        },
        {
            "Metric": "Max depth (km)",
            "Value": earthquakes_params_dictionary["depth"]["max"],
        },
        {
            "Metric": "Average depth (km)",
            "Value": earthquakes_params_dictionary["depth"]["average"],
        },
    ]
    return earthquakes_statistics_dictionaries


def prepare_comparison_statistics_for_csv(
    earthquakes_params_dictionary,
    earthquakes_new_params_dictionary,
    key_name,
    key_name_new,
    start_time_string="",
    end_time_string="",
    previous_start_time_string="",
    previous_end_time_string="",
):
    if (
        start_time_string != ""
        and end_time_string != ""
        and previous_start_time_string != ""
        and previous_end_time_string != ""
    ):
        earthquakes_comparison_periods_dictionaries = [
            {
                "Metric": "Start time (UTC)",
                key_name: start_time_string,
                key_name_new: previous_start_time_string,
            },
            {
                "Metric": "End time (UTC)",
                key_name: end_time_string,
                key_name_new: previous_end_time_string,
            },
        ]
    else:
        earthquakes_comparison_periods_dictionaries = []
    earthquakes_comparison_statistics_dictionaries = [
        {
            "Metric": "Total earthquakes",
            key_name: earthquakes_params_dictionary["total"],
            key_name_new: earthquakes_new_params_dictionary["total"],
        },
        {
            "Metric": "Min magnitude",
            key_name: earthquakes_params_dictionary["mag"]["min"],
            key_name_new: earthquakes_new_params_dictionary["mag"]["min"],
        },
        {
            "Metric": "Max magnitude",
            key_name: earthquakes_params_dictionary["mag"]["max"],
            key_name_new: earthquakes_new_params_dictionary["mag"]["max"],
        },
        {
            "Metric": "Average magnitude",
            key_name: earthquakes_params_dictionary["mag"]["average"],
            key_name_new: earthquakes_new_params_dictionary["mag"]["average"],
        },
        {
            "Metric": "Min depth (km)",
            key_name: earthquakes_params_dictionary["depth"]["min"],
            key_name_new: earthquakes_new_params_dictionary["depth"]["min"],
        },
        {
            "Metric": "Max depth (km)",
            key_name: earthquakes_params_dictionary["depth"]["max"],
            key_name_new: earthquakes_new_params_dictionary["depth"]["max"],
        },
        {
            "Metric": "Average depth (km)",
            key_name: earthquakes_params_dictionary["depth"]["average"],
            key_name_new: earthquakes_new_params_dictionary["depth"]["average"],
        },
    ]
    full_earthquakes_comparison_dictionaries = (
        earthquakes_comparison_periods_dictionaries
        + earthquakes_comparison_statistics_dictionaries
    )
    return full_earthquakes_comparison_dictionaries


def calculate_place_field_length(earthquakes):
    max_length = len("place")
    for earthquake in earthquakes:
        length = len(earthquake["place"])
        if length > max_length:
            max_length = length
    return max_length


def convert_date_to_string(day_time):
    return day_time.strftime("%Y-%m-%dT%H:%M:%S")


def format_params_dictionary(params_dictionary):
    string_params_dictionary = {
        "min": f"{params_dictionary['min']:.2f}",
        "max": f"{params_dictionary['max']:.2f}",
        "average": f"{params_dictionary['average']:.2f}",
    }
    return string_params_dictionary


def format_activity_change_count(delta_dictionary):
    if delta_dictionary["delta_count"] <= 0:
        return f"{delta_dictionary['delta_count']}"
    else:
        return f"{delta_dictionary['delta_count']:+}"


def format_activity_change_percentage(delta_dictionary):
    if delta_dictionary["delta_percentage"] is None:
        return "N/A"
    elif delta_dictionary["delta_percentage"] <= 0:
        return f"{delta_dictionary['delta_percentage']:.2f}%"
    else:
        return f"{delta_dictionary['delta_percentage']:+.2f}%"


# ===== Results Display =====


def display_results(earthquakes, max_symbols):
    """Print results to the terminal in a readable format."""
    count = len(earthquakes)
    if count != 0:
        max_length = calculate_place_field_length(earthquakes)
        if max_length > max_symbols:
            max_length = max_symbols
        print(
            f"{'Time UTC':<23}{'Place':<{max_length}}{'Magnitude':>10}{'Depth (km)':>15}"
        )
        for earthquake in earthquakes:
            if len(earthquake["place"]) > max_length:
                earthquake_place = earthquake["place"][: max_length - 3] + "..."
            else:
                earthquake_place = earthquake["place"]
            if earthquake["time"] != "N/A":
                string_time = format_timestamp_to_utc(earthquake["time"])
            else:
                string_time = "N/A"
            print(
                f"{string_time:<23}{earthquake_place:<{max_length}}{earthquake['mag']:>10.2f}{earthquake['depth']:>15.2f}"
            )
    print(f"Displayed earthquakes: {count}")
    print()
    print()


def display_processing_summary(received_records, skipped_records):
    """Print results of counts receiving and skipped records to the terminal in a readable format."""
    print(f"Received earthquakes: {received_records}")
    print(f"Processed earthquakes: {received_records - skipped_records}")
    print(f"Skipped records: {skipped_records}")
    print()
    print()


def display_statistic(earthquakes_params_dictionary):
    print("Earthquake statistics")
    print("-" * 25)
    print(f"Total earthquakes: {earthquakes_params_dictionary['total']}")
    print()
    print()
    print("Magnitude:")
    print(f"   Minimum: {earthquakes_params_dictionary['mag']['min']}")
    print(f"   Maximum: {earthquakes_params_dictionary['mag']['max']}")
    print(f"   Average: {earthquakes_params_dictionary['mag']['average']}")
    print()
    print()
    print("Depth (km):")
    print(f"   Minimum: {earthquakes_params_dictionary['depth']['min']}")
    print(f"   Maximum: {earthquakes_params_dictionary['depth']['max']}")
    print(f"   Average: {earthquakes_params_dictionary['depth']['average']}")
    print()
    print()


def display_comparison_table(
    earthquakes_params_dictionary, earthquakes_new_params_dictionary
):
    print("-" * 75)
    print(
        f"{'Total earthquakes':<25}{earthquakes_params_dictionary['total']:>25}{earthquakes_new_params_dictionary['total']:>25}"
    )
    print()
    print()
    print(
        f"{'Min magnitude':<25}{earthquakes_params_dictionary['mag']['min']:>25}{earthquakes_new_params_dictionary['mag']['min']:>25}"
    )
    print(
        f"{'Max magnitude':<25}{earthquakes_params_dictionary['mag']['max']:>25}{earthquakes_new_params_dictionary['mag']['max']:>25}"
    )
    print(
        f"{'Average magnitude':<25}{earthquakes_params_dictionary['mag']['average']:>25}{earthquakes_new_params_dictionary['mag']['average']:>25}"
    )
    print()
    print()
    print(
        f"{'Min depth (km)':<25}{earthquakes_params_dictionary['depth']['min']:>25}{earthquakes_new_params_dictionary['depth']['min']:>25}"
    )
    print(
        f"{'Max depth (km)':<25}{earthquakes_params_dictionary['depth']['max']:>25}{earthquakes_new_params_dictionary['depth']['max']:>25}"
    )
    print(
        f"{'Average depth (km)':<25}{earthquakes_params_dictionary['depth']['average']:>25}{earthquakes_new_params_dictionary['depth']['average']:>25}"
    )
    print()
    print()


def display_activity_comparison(
    earthquakes_params_dictionary,
    earthquakes_new_params_dictionary,
    time_choice,
    region,
    new_region,
):
    print("Earthquake regions activity comparison")
    print(f"Period: Last {TIME_OPTIONS[time_choice]} day(s)")
    print()
    print(f"{'Metric':<25}{region:>25}{new_region:>25}")
    display_comparison_table(
        earthquakes_params_dictionary, earthquakes_new_params_dictionary
    )


def display_period_comparison(
    earthquakes_params_dictionary,
    earthquakes_new_params_dictionary,
    time_choice,
    region,
    url_params,
    new_url_params,
):
    print("Earthquake period activity comparison")
    print(f"Region: {region}")
    print(f"Period duration: {TIME_OPTIONS[time_choice]} day(s)")
    print()
    print("Current period (UTC): ")
    print(
        f"{url_params['starttime'].replace('T', ' ')} - {url_params['endtime'].replace('T', ' ')}"
    )
    print()
    print("Previous period (UTC): ")
    print(
        f"{new_url_params['starttime'].replace('T', ' ')} - {new_url_params['endtime'].replace('T', ' ')}"
    )
    print()
    print(f"{'Metric':<25}{'Current':>25}{'Previous':>25}")
    display_comparison_table(
        earthquakes_params_dictionary, earthquakes_new_params_dictionary
    )
    print("-" * 75)
    delta_dictionary = calculate_activity_change(
        earthquakes_params_dictionary["total"],
        earthquakes_new_params_dictionary["total"],
    )
    delta_string = format_activity_change_count(delta_dictionary)
    percentage_string = format_activity_change_percentage(delta_dictionary)
    print(f"Activity change: {delta_string} earthquakes ({percentage_string})")
    print()
    print()


# ===== Menus and User Input =====


def display_menu(menu_text, zero_value_text, prompt):
    print(f"{menu_text}{zero_value_text}")
    print()
    choice = input(f"Choose option ({prompt}): ").strip()
    print()
    print()
    return choice


def get_min_magnitude():
    while True:
        min_magnitude_string = input("Please enter magnitude to filter (0.0 - 12.0): ")
        try:
            min_magnitude = float(min_magnitude_string)
        except ValueError:
            print("Please enter correct value for magnitude")
            continue
        else:
            if min_magnitude >= 0 and min_magnitude <= 12.0:
                return min_magnitude
            else:
                print("Magnitude should be between 0.0 - 12.0")


# ===== Operation Handlers =====


def handle_activity_comparison(
    earthquakes,
    region_choice,
    time_choice,
    regions_dictionary,
    url_params,
    initial_end_date,
):
    while True:
        user_choice = display_menu(
            MENU_ACTIVITY_TEXT, MENU_BACK_TO_OPERATION_TEXT, MENU_RANGE_0_2
        )
        if user_choice == "0":
            break
        elif user_choice not in ["1", "2"]:
            print("Invalid option. Please choose 0 - 2")
        elif user_choice == "1":
            result = handle_region_selection_for_comparison(
                region_choice, time_choice, regions_dictionary, initial_end_date
            )
            if result is not None:
                new_earthquakes, new_region_choice = result
                handle_regions_comparison(
                    earthquakes,
                    new_earthquakes,
                    time_choice,
                    regions_dictionary[region_choice]["region"],
                    regions_dictionary[new_region_choice]["region"],
                )
        elif user_choice == "2":
            handle_periods_comparison(
                region_choice,
                time_choice,
                regions_dictionary,
                earthquakes,
                url_params,
                initial_end_date,
            )


def handle_periods_comparison(
    region_choice,
    time_choice,
    regions_dictionary,
    earthquakes,
    url_params,
    initial_end_date,
):
    print("Fetching earthquake data from USGS API...")
    new_period_data = handle_earthquake_data(
        region_choice,
        time_choice,
        regions_dictionary,
        initial_end_date,
        TIME_OPTIONS[time_choice],
    )
    if new_period_data is None:
        print("Unable to load earthquake data.")
        return
    else:
        print("Data successfully received.")
        (
            new_earthquakes,
            received_records,
            skipped_records,
            new_url_params,
        ) = new_period_data
        print("Data processing completed.")
        display_processing_summary(received_records, skipped_records)
        region = regions_dictionary[region_choice]["region"]
        earthquakes_params_dictionary, earthquakes_new_params_dictionary = (
            prepare_comparison_statistics(earthquakes, new_earthquakes, True)
        )
        display_period_comparison(
            earthquakes_params_dictionary,
            earthquakes_new_params_dictionary,
            time_choice,
            region,
            url_params,
            new_url_params,
        )
        handle_csv_export_for_periods_comparison(
            earthquakes_params_dictionary,
            earthquakes_new_params_dictionary,
            TIME_OPTIONS[time_choice],
            region,
            url_params,
            new_url_params,
            EXPORT_DICTIONARY["7"],
            MENU_RANGE_0_1,
        )


def handle_operation(
    region_choice,
    time_choice,
    operation_choice,
    earthquakes,
    regions_dictionary,
    url_params,
    initial_end_date,
):
    region = regions_dictionary[region_choice]["region"]
    time_period = TIME_OPTIONS[time_choice]
    if operation_choice == "1":
        display_results(earthquakes, MAX_PLACE_COLUMN_LENGTH)
    elif operation_choice == "2":
        min_magnitude = get_min_magnitude()
        filtered_earthquakes = filter_by_magnitude(earthquakes, min_magnitude)
        display_results(filtered_earthquakes, MAX_PLACE_COLUMN_LENGTH)
    elif operation_choice == "3":
        sorted_earthquakes = sort_by_depth(earthquakes)
        display_results(sorted_earthquakes, MAX_PLACE_COLUMN_LENGTH)
    elif operation_choice == "4":
        top_earthquakes = get_top_earthquakes_by_magnitude(
            earthquakes, STRONGEST_RECORDS_COUNT
        )
        display_results(top_earthquakes, MAX_PLACE_COLUMN_LENGTH)
    elif operation_choice == "5":
        handle_statistics(earthquakes)
    elif operation_choice == "6":
        handle_activity_comparison(
            earthquakes,
            region_choice,
            time_choice,
            regions_dictionary,
            url_params,
            initial_end_date,
        )
    elif operation_choice == "9":
        handle_export(region, time_period, earthquakes, MENU_RANGE_0_5)
    elif operation_choice == "10":
        handle_visualization(
            time_period,
            regions_dictionary,
            MENU_RANGE_0_2,
            initial_end_date,
            earthquakes,
            region,
            region_choice,
            time_choice,
        )


def handle_earthquake_activity_by_region(
    initial_end_date, time_period, regions_dictionary
):
    print("Fetching earthquake data from USGS API...")
    raw_region_counts = fetch_activity_by_region_data(
        initial_end_date, time_period, regions_dictionary
    )
    requested_regions = len(raw_region_counts)
    if requested_regions == 0:
        print("""No regional earthquake data available.
Unable to generate the visualization.""")
        return
    print("Data received. Processing data...")
    region_counts, skipped_regions = process_activity_by_region_data(raw_region_counts)
    length_region_counts = len(region_counts)
    if length_region_counts == 0:
        print(f"""No valid regional earthquake data after processing. 
Skipped regions - {skipped_regions}.
Unable to generate the visualization.""")
        return
    print("Data processed. Validating data...")
    region_counts, skipped_regions = validate_activity_by_region_data(
        region_counts, skipped_regions
    )
    length_validated_counts = len(region_counts)
    if length_validated_counts == 0:
        print(f"""No regional earthquake data passed validation. 
Skipped regions - {skipped_regions}.
Unable to generate the visualization.""")
        return
    print(f"""
Data validated. 
Requested regions: {requested_regions}
Processed regions: {requested_regions - skipped_regions}
Skipped regions: {skipped_regions}.
""")
    return region_counts


def handle_scatter_data_for_comparison(
    time_choice, regions_dictionary, initial_end_date, region, region_for_comparison
):
    if region.lower() == region_for_comparison.lower():
        region_scatter_data_worldwide = {
            "region": "",
            "depth_list_x": [],
            "magnitudes_list_y": [],
        }
    else:
        new_region_choice = ""
        for key, value in regions_dictionary.items():
            if value["region"].lower() == region_for_comparison.lower():
                new_region_choice = key
                break
        if new_region_choice == "":
            print(
                "Configuration error: Worldwide region is missing from the regions configuration. Unable to generate the visualization."
            )
            return None
        else:
            result = load_earthquake_data_with_feedback(
                new_region_choice,
                time_choice,
                regions_dictionary,
                initial_end_date,
                VISUALIZATION_RETRY_MESSAGE,
            )
        if result is None:
            return None
        else:
            earthquakes_worldwide, url_params = result
            region_scatter_data_worldwide = prepare_data_for_scatter_plot(
                earthquakes_worldwide, value["region"]
            )
    return region_scatter_data_worldwide


def handle_visualization(
    time_period,
    regions_dictionary,
    menu_range,
    initial_end_date,
    earthquakes,
    region,
    region_choice,
    time_choice,
):
    while True:
        visualization_choice = display_menu(
            MENU_VISUALIZATION_TEXT, MENU_BACK_TO_OPERATION_TEXT, menu_range
        )
        if visualization_choice == "0":
            break
        elif visualization_choice == "1":
            region_counts = handle_earthquake_activity_by_region(
                initial_end_date, time_period, regions_dictionary
            )
            if region_counts is not None:
                sorted_regions = sort_by_count(region_counts)
                create_earthquake_activity_by_region_barh(
                    sorted_regions, time_period, MIN_MAGNITUDE
                )
            else:
                continue
        elif visualization_choice == "2":
            region_scatter_data = prepare_data_for_scatter_plot(earthquakes, region)
            pearson_coefficient = calculate_correlation(region_scatter_data)
            if pearson_coefficient is None:
                pearson_coefficient = "N/A"
            result = handle_scatter_data_for_comparison(
                time_choice,
                regions_dictionary,
                initial_end_date,
                region,
                REGION_FOR_COMPARISON,
            )
            if result is None:
                continue
            else:
                region_scatter_data_worldwide = result
                pearson_coefficient_worldwide = None
                if region_scatter_data_worldwide["region"] != "":
                    pearson_coefficient_worldwide = calculate_correlation(
                        region_scatter_data_worldwide
                    )
                if pearson_coefficient_worldwide is None:
                    pearson_coefficient_worldwide = "N/A"
            create_scatter_plot_magnitude_depth_dependency(
                region_scatter_data,
                region_scatter_data_worldwide,
                time_period,
                pearson_coefficient,
                pearson_coefficient_worldwide,
            )
        else:
            print(f"Invalid option. Please choose {menu_range}")


def handle_export(region, time_period, earthquakes, menu_range):
    length = len(earthquakes)
    while True:
        export_choice = display_menu(
            MENU_EXPORT_TEXT, MENU_BACK_TO_OPERATION_TEXT, menu_range
        )
        if export_choice == "0":
            break
        elif export_choice == "1":
            export_earthquakes_to_csv(
                earthquakes,
                region,
                time_period,
                EXPORT_DICTIONARY[export_choice],
            )
        elif export_choice == "2":
            min_magnitude = get_min_magnitude()
            filtered_earthquakes = filter_by_magnitude(earthquakes, min_magnitude)
            export_earthquakes_to_csv(
                filtered_earthquakes,
                region,
                time_period,
                EXPORT_DICTIONARY[export_choice],
            )
        elif export_choice == "3":
            sorted_earthquakes = sort_by_depth(earthquakes)
            export_earthquakes_to_csv(
                sorted_earthquakes,
                region,
                time_period,
                EXPORT_DICTIONARY[export_choice],
            )
        elif export_choice == "4":
            top_earthquakes = get_top_earthquakes_by_magnitude(
                earthquakes, STRONGEST_RECORDS_COUNT
            )
            export_earthquakes_to_csv(
                top_earthquakes,
                region,
                time_period,
                EXPORT_DICTIONARY[export_choice],
            )
        elif export_choice == "5":
            if length == 0:
                earthquakes_params_dictionary = prepare_empty_statistics()
            else:
                earthquakes_params_dictionary = prepare_statistics(earthquakes)
            earthquakes_statistics_dictionaries = prepare_statistics_for_csv(
                earthquakes_params_dictionary
            )
            export_earthquakes_statistics_to_csv(
                earthquakes_statistics_dictionaries,
                region,
                time_period,
                EXPORT_DICTIONARY[export_choice],
                ["Metric", "Value"],
            )
        else:
            print(f"Invalid option. Please choose {menu_range}")


def handle_region_selection_for_comparison(
    region_choice, time_choice, regions_dictionary, initial_end_date
):
    while True:
        new_choice = display_menu(
            MENU_REGION_TEXT,
            MENU_BACK_TO_COMPARISON_TEXT,
            MENU_RANGE_0_8,
        )
        if new_choice == "0":
            break
        elif new_choice == region_choice:
            print("Please select a different region for comparison.")
            continue
        elif new_choice in REGIONS_OPTIONS:
            print("Fetching earthquake data for new region from USGS API...")
            load_result = handle_earthquake_data(
                new_choice, time_choice, regions_dictionary, initial_end_date
            )
            if load_result is None:
                print("Unable to load earthquake data.")
                print(
                    "Please select another region to try again or choose 0 to return to the comparison menu."
                )
                continue
            else:
                print("Data successfully received.")
                (
                    new_earthquakes,
                    received_records,
                    skipped_records,
                    new_url_params,
                ) = load_result
                print("Data processing completed.")
                display_processing_summary(received_records, skipped_records)
                return new_earthquakes, new_choice
        else:
            print("Invalid option. Please choose 0 - 8")


def handle_csv_export_for_periods_comparison(
    earthquakes_params_dictionary,
    earthquakes_new_params_dictionary,
    time_period,
    region,
    url_params,
    new_url_params,
    export_type,
    option_range,
):
    start_time_string = url_params["starttime"].replace("T", " ")
    end_time_string = url_params["endtime"].replace("T", " ")
    previous_start_time_string = new_url_params["starttime"].replace("T", " ")
    previous_end_time_string = new_url_params["endtime"].replace("T", " ")
    while True:
        csv_export_choice = display_menu(
            MENU_EXPORT_COMPARISON_TEXT, MENU_BACK_TO_COMPARISON_TEXT, option_range
        )
        if csv_export_choice == "0":
            break
        elif csv_export_choice == "1":
            earthquakes_comparison_statistics_dictionaries = (
                prepare_comparison_statistics_for_csv(
                    earthquakes_params_dictionary,
                    earthquakes_new_params_dictionary,
                    "Current",
                    "Previous",
                    start_time_string=start_time_string,
                    end_time_string=end_time_string,
                    previous_start_time_string=previous_start_time_string,
                    previous_end_time_string=previous_end_time_string,
                )
            )
            if export_earthquakes_statistics_to_csv(
                earthquakes_comparison_statistics_dictionaries,
                region,
                time_period,
                export_type,
                ["Metric", "Current", "Previous"],
            ):
                return
        else:
            print(f"Invalid option. Please choose {option_range}")


def handle_csv_export_for_regions_comparison(
    earthquakes_params_dictionary,
    earthquakes_new_params_dictionary,
    region,
    new_region,
    time_period,
    export_type,
    option_range,
):
    while True:
        csv_export_choice = display_menu(
            MENU_EXPORT_COMPARISON_TEXT, MENU_BACK_TO_COMPARISON_TEXT, option_range
        )
        if csv_export_choice == "0":
            break
        elif csv_export_choice == "1":
            earthquakes_comparison_statistics_dictionaries = (
                prepare_comparison_statistics_for_csv(
                    earthquakes_params_dictionary,
                    earthquakes_new_params_dictionary,
                    region,
                    new_region,
                )
            )
            if export_earthquakes_statistics_to_csv(
                earthquakes_comparison_statistics_dictionaries,
                region,
                time_period,
                export_type,
                ["Metric", region, new_region],
                new_region,
            ):
                return
        else:
            print(f"Invalid option. Please choose {option_range}")


def handle_regions_comparison(
    earthquakes, new_earthquakes, time_choice, region, new_region
):
    earthquakes_params_dictionary, earthquakes_new_params_dictionary = (
        prepare_comparison_statistics(earthquakes, new_earthquakes, False)
    )
    display_activity_comparison(
        earthquakes_params_dictionary,
        earthquakes_new_params_dictionary,
        time_choice,
        region,
        new_region,
    )
    handle_csv_export_for_regions_comparison(
        earthquakes_params_dictionary,
        earthquakes_new_params_dictionary,
        region,
        new_region,
        TIME_OPTIONS[time_choice],
        EXPORT_DICTIONARY["6"],
        MENU_RANGE_0_1,
    )


def handle_statistics(earthquakes):
    length = len(earthquakes)
    if length == 0:
        earthquakes_params_dictionary = prepare_empty_statistics()
    else:
        earthquakes_params_dictionary = prepare_statistics(earthquakes)
    display_statistic(earthquakes_params_dictionary)


# ===== Main =====


def main():
    file_data = load_regions_coordinates(CSV_PATH)
    if file_data is None:
        return
    elif len(REGIONS_OPTIONS) != len(file_data):
        print(
            "Configuration error: The number of regions in the CSV file does not match the number of menu options."
        )
        return
    regions_dictionary = prepare_choice_regions_dictionary(file_data, REGIONS_OPTIONS)
    operation_choice = ""
    print("<<====EARTHQUAKE EXPLORER====>>")
    while True:
        region_choice = display_menu(MENU_REGION_TEXT, MENU_EXIT_TEXT, MENU_RANGE_0_8)
        if region_choice == "0":
            print("Goodbye!")
            return
        elif region_choice in REGIONS_OPTIONS:
            while True:
                if operation_choice == "8":
                    operation_choice = ""
                    break
                time_choice = display_menu(
                    MENU_TIME_PERIOD_TEXT,
                    MENU_BACK_TEXT,
                    MENU_RANGE_0_4,
                )
                if time_choice == "0":
                    break
                elif time_choice in TIME_OPTIONS:
                    initial_end_date = datetime.now(timezone.utc)
                    result = load_earthquake_data_with_feedback(
                        region_choice,
                        time_choice,
                        regions_dictionary,
                        initial_end_date,
                        TIME_PERIOD_RETRY_MESSAGE,
                    )
                    if result is None:
                        continue
                    else:
                        earthquakes, url_params = result
                        while True:
                            operation_choice = display_menu(
                                MENU_OPERATION_TEXT,
                                MENU_EXIT_TEXT,
                                MENU_RANGE_0_10,
                            )
                            if operation_choice == "0":
                                print("Goodbye!")
                                return
                            elif operation_choice in OPERATION_OPTIONS:
                                handle_operation(
                                    region_choice,
                                    time_choice,
                                    operation_choice,
                                    earthquakes,
                                    regions_dictionary,
                                    url_params,
                                    initial_end_date,
                                )
                            elif operation_choice == "7":
                                break
                            elif operation_choice == "8":
                                break
                            else:
                                print(
                                    f"Invalid option. Please choose {MENU_RANGE_0_10}"
                                )
                else:
                    print(f"Invalid option. Please choose {MENU_RANGE_0_4}")
        else:
            print(f"Invalid option. Please choose {MENU_RANGE_0_8}")


if __name__ == "__main__":
    main()
