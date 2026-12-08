# ===== Imports =====

import requests
import csv
from datetime import datetime, timezone, timedelta

# ===== Constants =====

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
CSV_PATH = "regions.csv"
REGIONS_OPTIONS = ["1", "2", "3", "4", "5", "6", "7", "8"]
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

0. """
MENU_ACTIVITY_TEXT = """
Compare earthquake activity:
1. Compare regions
2. Compare time periods

0. """
MENU_RANGE_0_8 = "0 - 8"
MENU_RANGE_0_4 = "0 - 4"
MENU_RANGE_0_2 = "0 - 2"
MENU_EXIT_TEXT = "Exit"
MENU_BACK_TEXT = "Back"
MENU_BACK_TO_COMPARISON_TEXT = "Back to the comparison menu"
MENU_BACK_TO_OPERATION_TEXT = "Back to the operation menu"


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


# ===== Date and Time Operations =====
def calculate_start_end_days(initial_end_date, time_period, delta=0):
    end_day = initial_end_date - timedelta(days=delta)
    start_day = end_day - timedelta(days=time_period)
    return end_day, start_day


# ===== API Operations =====


def prepare_parameters(initial_end_date, time_period, region, delta=0):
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
    }
    return params


def fetch_data(params):
    """Fetch data from the API. Returns the raw JSON response, or None."""
    try:
        response = requests.get(API_URL, params=params, timeout=(3, 30))
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        print("Read timeout! Server took too long to respond.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error: could not fetch data. {e}")
        return None


def handle_earthquake_data(
    region_choice, time_choice, regions_dictionary, initial_end_date
):
    region = regions_dictionary[region_choice]
    params = prepare_parameters(initial_end_date, TIME_OPTIONS[time_choice], region)
    data = fetch_data(params)
    if data is None:
        return None
    else:
        earthquakes, received_records, skipped_records = process_data(data)
        return (
            earthquakes,
            received_records,
            skipped_records,
            params,
            initial_end_date,
        )


def handle_new_period_data(
    region_choice, time_choice, regions_dictionary, initial_end_date
):
    region = regions_dictionary[region_choice]
    params = prepare_parameters(
        initial_end_date, TIME_OPTIONS[time_choice], region, TIME_OPTIONS[time_choice]
    )
    data = fetch_data(params)
    if data is None:
        return None
    else:
        earthquakes, received_records, skipped_records = process_data(data)
        return (earthquakes, received_records, skipped_records, params)


# ===== Data Processing =====


def process_data(data):
    """Extract and transform the fields you need. Returns a list of dictionaries, total received records count, skipped records count."""
    earthquakes = []
    skipped_records = 0
    received_records = 0
    if data is not None and data.get("features"):
        received_records = len(data["features"])
        for event in data["features"]:
            if event.get("id"):
                try:
                    mag = float(event["properties"]["mag"])
                    longitude = float(event["geometry"]["coordinates"][0])
                    latitude = float(event["geometry"]["coordinates"][1])
                    depth = float(event["geometry"]["coordinates"][2])
                except (ValueError, TypeError, KeyError, IndexError):
                    skipped_records += 1
                else:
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
                                else "N/A"
                            ),
                            "time": (
                                event["properties"]["time"]
                                if event["properties"].get("time")
                                else "N/A"
                            ),
                        }
                    )
            else:
                skipped_records += 1

    return earthquakes, received_records, skipped_records


# ===== Data Analysis =====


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


def sort_by_depth(earthquakes):
    sorted_earthquakes = sorted(earthquakes, key=get_depth)
    return sorted_earthquakes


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


def calculate_place_field_length(earthquakes):
    max_length = len("place")
    for earthquake in earthquakes:
        length = len(earthquake["place"])
        if length > max_length:
            max_length = length
    return max_length


def convert_date_to_string(day_time):
    format_time_string = day_time.strftime("%Y-%m-%dT%H:%M:%S")
    return format_time_string


def format_params_dictionary(params_dictionary):
    string_params_dictionary = {
        "min": f"{params_dictionary["min"]:.2f}",
        "max": f"{params_dictionary["max"]:.2f}",
        "average": f"{params_dictionary["average"]:.2f}",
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
                time = datetime.fromtimestamp(
                    earthquake["time"] / 1000, tz=timezone.utc
                )
                string_time = time.strftime("%Y-%m-%dT%H:%M:%S")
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


def display_statistic(length, mag_params, depth_params):
    print("Earthquake statistics")
    print("-" * 25)
    print(f"Total earthquakes: {length}")
    print()
    print()
    print("Magnitude:")
    print(f"   Minimum: {mag_params['min']}")
    print(f"   Maximum: {mag_params['max']}")
    print(f"   Average: {mag_params['average']}")
    print()
    print()
    print("Depth (km):")
    print(f"   Minimum: {depth_params['min']}")
    print(f"   Maximum: {depth_params['max']}")
    print(f"   Average: {depth_params['average']}")
    print()
    print()


def display_activity_comparison(
    total,
    total_new,
    mag_params,
    mag_new_params,
    depth_params,
    depth_new_params,
    time_choice,
    region,
    new_region,
):
    print("Earthquake activity comparison")
    print(f"Period: Last {TIME_OPTIONS[time_choice]} day(s)")
    print()
    print(f"{'Metric':<25}{region:>25}{new_region:>25}")
    print("-" * 75)
    print(f"{'Total earthquakes':<25}{total:>25}{total_new:>25}")
    print()
    print()
    print(f"{'Min magnitude':<25}{mag_params['min']:>25}{mag_new_params['min']:>25}")
    print(f"{'Max magnitude':<25}{mag_params['max']:>25}{mag_new_params['max']:>25}")
    print(
        f"{'Average magnitude':<25}{mag_params['average']:>25}{mag_new_params['average']:>25}"
    )
    print()
    print()
    print(
        f"{'Min depth (km)':<25}{depth_params['min']:>25}{depth_new_params['min']:>25}"
    )
    print(
        f"{'Max depth (km)':<25}{depth_params['max']:>25}{depth_new_params['max']:>25}"
    )
    print(
        f"{'Average depth (km)':<25}{depth_params['average']:>25}{depth_new_params['average']:>25}"
    )
    print()
    print()


def display_period_comparison(
    total,
    total_new,
    mag_params,
    mag_new_params,
    depth_params,
    depth_new_params,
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
    print(f"{url_params['starttime']} - {url_params['endtime']}")
    print()
    print("Previous period (UTC): ")
    print(f"{new_url_params['starttime']} - {new_url_params['endtime']}")
    print()
    print(f"{'Metric':<25}{'Current':>25}{'Previous':>25}")
    print("-" * 75)
    print(f"{'Total earthquakes':<25}{total:>25}{total_new:>25}")
    print()
    print()
    print(f"{'Min magnitude':<25}{mag_params['min']:>25}{mag_new_params['min']:>25}")
    print(f"{'Max magnitude':<25}{mag_params['max']:>25}{mag_new_params['max']:>25}")
    print(
        f"{'Average magnitude':<25}{mag_params['average']:>25}{mag_new_params['average']:>25}"
    )
    print()
    print()
    print(
        f"{'Min depth (km)':<25}{depth_params['min']:>25}{depth_new_params['min']:>25}"
    )
    print(
        f"{'Max depth (km)':<25}{depth_params['max']:>25}{depth_new_params['max']:>25}"
    )
    print(
        f"{'Average depth (km)':<25}{depth_params['average']:>25}{depth_new_params['average']:>25}"
    )
    print()
    print()
    print("-" * 75)
    delta_dictionary = calculate_activity_change(total, total_new)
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
                handle_result_comparison(
                    earthquakes,
                    new_earthquakes,
                    time_choice,
                    regions_dictionary[region_choice]["region"],
                    regions_dictionary[new_region_choice]["region"],
                )
        elif user_choice == "2":
            print("Fetching earthquake data from USGS API...")
            new_period_data = handle_new_period_data(
                region_choice, time_choice, regions_dictionary, initial_end_date
            )
            if new_period_data is None:
                print("Unable to load earthquake data.")
                continue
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
            if new_earthquakes is not None:
                new_earthquakes = remove_duplicate_earthquakes(
                    earthquakes, new_earthquakes
                )
                total = len(earthquakes)
                total_new = len(new_earthquakes)
                region = regions_dictionary[region_choice]["region"]
                if total == 0 and total_new == 0:
                    mag_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    depth_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    mag_new_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    depth_new_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                elif total == 0 and total_new != 0:
                    mag_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    depth_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    mag_new_params = calculate_statistic_parameters(
                        new_earthquakes, "mag", get_magnitude
                    )
                    depth_new_params = calculate_statistic_parameters(
                        new_earthquakes, "depth", get_depth
                    )
                    mag_new_params_string_dictionary = format_params_dictionary(
                        mag_new_params
                    )
                    depth_new_params_string_dictionary = format_params_dictionary(
                        depth_new_params
                    )
                elif total_new == 0 and total != 0:
                    mag_new_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    depth_new_params_string_dictionary = {
                        "min": "N/A",
                        "max": "N/A",
                        "average": "N/A",
                    }
                    mag_params = calculate_statistic_parameters(
                        earthquakes, "mag", get_magnitude
                    )
                    depth_params = calculate_statistic_parameters(
                        earthquakes, "depth", get_depth
                    )
                    mag_params_string_dictionary = format_params_dictionary(mag_params)
                    depth_params_string_dictionary = format_params_dictionary(
                        depth_params
                    )
                else:
                    mag_params = calculate_statistic_parameters(
                        earthquakes, "mag", get_magnitude
                    )
                    mag_new_params = calculate_statistic_parameters(
                        new_earthquakes, "mag", get_magnitude
                    )
                    depth_params = calculate_statistic_parameters(
                        earthquakes, "depth", get_depth
                    )
                    depth_new_params = calculate_statistic_parameters(
                        new_earthquakes, "depth", get_depth
                    )
                    mag_params_string_dictionary = format_params_dictionary(mag_params)
                    mag_new_params_string_dictionary = format_params_dictionary(
                        mag_new_params
                    )
                    depth_params_string_dictionary = format_params_dictionary(
                        depth_params
                    )
                    depth_new_params_string_dictionary = format_params_dictionary(
                        depth_new_params
                    )
                display_period_comparison(
                    total,
                    total_new,
                    mag_params_string_dictionary,
                    mag_new_params_string_dictionary,
                    depth_params_string_dictionary,
                    depth_new_params_string_dictionary,
                    time_choice,
                    region,
                    url_params,
                    new_url_params,
                )
        else:
            print("Invalid option. Please choose 0 - 2")


def handle_operation(
    region_choice,
    time_choice,
    operation_choice,
    earthquakes,
    regions_dictionary,
    url_params,
    initial_end_date,
):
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
        elif new_choice in ["1", "2", "3", "4", "5", "6", "7", "8"]:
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
                    initial_end_date,
                ) = load_result
                print("Data processing completed.")
                display_processing_summary(received_records, skipped_records)
                return new_earthquakes, new_choice
        else:
            print("Invalid option. Please choose 0 - 8")


def handle_result_comparison(
    earthquakes, new_earthquakes, time_choice, region, new_region
):
    mag_params_string_dictionary = {}
    mag_new_params_string_dictionary = {}
    depth_params_string_dictionary = {}
    depth_new_params_string_dictionary = {}
    if new_earthquakes is not None:
        total = len(earthquakes)
        total_new = len(new_earthquakes)
        if total == 0 and total_new == 0:
            mag_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            depth_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            mag_new_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            depth_new_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
        elif total == 0 and total_new != 0:
            mag_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            depth_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            mag_new_params = calculate_statistic_parameters(
                new_earthquakes, "mag", get_magnitude
            )
            depth_new_params = calculate_statistic_parameters(
                new_earthquakes, "depth", get_depth
            )
            mag_new_params_string_dictionary = format_params_dictionary(mag_new_params)
            depth_new_params_string_dictionary = format_params_dictionary(
                depth_new_params
            )
        elif total_new == 0 and total != 0:
            mag_new_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            depth_new_params_string_dictionary = {
                "min": "N/A",
                "max": "N/A",
                "average": "N/A",
            }
            mag_params = calculate_statistic_parameters(
                earthquakes, "mag", get_magnitude
            )
            depth_params = calculate_statistic_parameters(
                earthquakes, "depth", get_depth
            )
            mag_params_string_dictionary = format_params_dictionary(mag_params)
            depth_params_string_dictionary = format_params_dictionary(depth_params)
        else:
            mag_params = calculate_statistic_parameters(
                earthquakes, "mag", get_magnitude
            )
            mag_new_params = calculate_statistic_parameters(
                new_earthquakes, "mag", get_magnitude
            )
            depth_params = calculate_statistic_parameters(
                earthquakes, "depth", get_depth
            )
            depth_new_params = calculate_statistic_parameters(
                new_earthquakes, "depth", get_depth
            )
            mag_params_string_dictionary = format_params_dictionary(mag_params)
            mag_new_params_string_dictionary = format_params_dictionary(mag_new_params)
            depth_params_string_dictionary = format_params_dictionary(depth_params)
            depth_new_params_string_dictionary = format_params_dictionary(
                depth_new_params
            )
        display_activity_comparison(
            total,
            total_new,
            mag_params_string_dictionary,
            mag_new_params_string_dictionary,
            depth_params_string_dictionary,
            depth_new_params_string_dictionary,
            time_choice,
            region,
            new_region,
        )


def handle_statistics(earthquakes):
    length = len(earthquakes)
    if length == 0:
        mag_params_string_dictionary = {
            "min": "N/A",
            "max": "N/A",
            "average": "N/A",
        }
        depth_params_string_dictionary = {
            "min": "N/A",
            "max": "N/A",
            "average": "N/A",
        }
    else:
        mag_params = calculate_statistic_parameters(earthquakes, "mag", get_magnitude)
        depth_params = calculate_statistic_parameters(earthquakes, "depth", get_depth)
        mag_params_string_dictionary = format_params_dictionary(mag_params)
        depth_params_string_dictionary = format_params_dictionary(depth_params)
    display_statistic(
        length, mag_params_string_dictionary, depth_params_string_dictionary
    )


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
        elif region_choice in ["1", "2", "3", "4", "5", "6", "7", "8"]:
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
                elif time_choice in ["1", "2", "3", "4"]:
                    print("Fetching earthquake data from USGS API...")
                    initial_end_date = datetime.now(timezone.utc)
                    load_result = handle_earthquake_data(
                        region_choice, time_choice, regions_dictionary, initial_end_date
                    )
                    if load_result is None:
                        print("Unable to load earthquake data.")
                        print(
                            "Please select a time period to try again or choose 0 to return to the region menu."
                        )
                        continue
                    else:
                        print("Data successfully received.")
                        (
                            earthquakes,
                            received_records,
                            skipped_records,
                            url_params,
                            initial_end_date,
                        ) = load_result
                        print("Data processing completed.")
                        display_processing_summary(received_records, skipped_records)
                        while True:
                            operation_choice = display_menu(
                                MENU_OPERATION_TEXT,
                                MENU_EXIT_TEXT,
                                MENU_RANGE_0_8,
                            )
                            if operation_choice == "0":
                                print("Goodbye!")
                                return
                            elif operation_choice in ["1", "2", "3", "4", "5", "6"]:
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
                                print("Invalid option. Please choose 0 - 8")
                else:
                    print("Invalid option. Please choose 0 - 4")
        else:
            print("Invalid option. Please choose 0 - 8")


if __name__ == "__main__":
    main()
