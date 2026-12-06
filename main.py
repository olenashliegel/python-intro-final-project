import requests
import csv
from datetime import datetime, timezone, timedelta

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
CSV_PATH = "regions.csv"
REGIONS_OPTIONS = ["1", "2", "3", "4", "5", "6", "7", "8"]
TIME_OPTIONS = {
    "1": 1,
    "2": 3,
    "3": 7,
    "4": 30,
}
PLACE_DISPLAY_MAX_SIZE = 60


def prepare_parameters(time_period, region):
    end_date = convert_date_to_string(datetime.now(timezone.utc))
    start_date = convert_date_to_string(get_start_day(time_period))
    minlatitude = region["minlatitude"]
    maxlatitude = region["maxlatitude"]
    minlongitude = region["minlongitude"]
    maxlongitude = region["maxlongitude"]
    params = {
        "format": "geojson",
        "eventtype": "earthquake",
        "starttime": start_date,
        "endtime": end_date,
        "minlatitude": minlatitude,
        "maxlatitude": maxlatitude,
        "minlongitude": minlongitude,
        "maxlongitude": maxlongitude,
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


def process_data(data):
    """Extract and transform the fields you need. Returns a list of dictionaries, total received records count, skipped records count."""
    earthquakes = []
    skipped_records = 0
    received_earthquakes = 0
    if data is not None and data.get("features"):
        received_earthquakes = len(data["features"])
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

    return earthquakes, received_earthquakes, skipped_records


def count_place_field_length(earthquakes):
    max_length = len("place")
    for earthquake in earthquakes:
        length = len(earthquake["place"])
        if length > max_length:
            max_length = length
    return max_length


def display_results(earthquakes, max_symbols):
    """Print results to the terminal in a readable format."""
    count = len(earthquakes)
    if count != 0:
        max_length = count_place_field_length(earthquakes)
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


def display_processing_summary(received_earthquakes, skipped_records):
    """Print results of counts receiving and skipped records to the terminal in a readable format."""
    print(f"Received earthquakes: {received_earthquakes}")
    print(f"Processed earthquakes: {received_earthquakes - skipped_records}")
    print(f"Skipped records: {skipped_records}")


def display_region_menu():
    print("<<====EARTHQUAKE EXPLORER====>>")
    print("Select a region:")
    print("""1. Worldwide
2. North America
3. South America
4. Europe
5. Asia
6. Africa
7. Australia and Oceania
8. Antarctica

0. Exit""")
    choice = input("Choose option (0-8): ").strip()
    return choice


def display_time_period_menu():
    print("Select a time period:")
    print("""1. Last 24 hours
2. Last 3 days
3. Last 7 days
4. Last 30 days

0. Back""")
    choice = input("Choose option (0-4): ").strip()
    return choice


def display_operation_menu():
    print("Select an operation:")
    print("""1. Show all earthquakes
2. Filter by magnitude (above specified value)
3. Sort by depth (ascending)
4. Show strongest earthquakes
5. Show statistics
6. Compare earthquake activity

7. Change time period
8. Change region

0. Exit""")
    choice = input("Choose option (0-8): ").strip()
    return choice


def display_activity_menu():
    print("Compare earthquake activity:")
    print("""1. Compare regions
2. Compare time periods

0. Back""")
    choice = input("Choose option (0-2): ").strip()
    return choice


def get_start_day(time_period):
    now = datetime.now(timezone.utc)
    start_day = now - timedelta(days=time_period)
    return start_day


def convert_date_to_string(day_time):
    format_time_string = day_time.strftime("%Y-%m-%dT%H:%M:%S")
    return format_time_string


def prepare_regions_coordinates(csv_path):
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


def get_choice_regions_dictionary(file_data, user_choice_options):
    choice_regions = {}
    for i in range(len(user_choice_options)):
        key = user_choice_options[i]
        value = file_data[i]
        choice_regions[key] = value
    return choice_regions


def load_earthquake_data(region_choice, time_choice, regions_dictionary):
    region = regions_dictionary[region_choice]
    params = prepare_parameters(TIME_OPTIONS[time_choice], region)
    data = fetch_data(params)
    if data is None:
        return None
    else:
        earthquakes, received_earthquakes, skipped_records = process_data(data)
        return (earthquakes, received_earthquakes, skipped_records)


def display_filter_by_magnitude_ui():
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


def filter_by_magnitude(earthquakes, min_magnitude):
    filtered_earthquakes = []
    for earthquake in earthquakes:
        if earthquake["mag"] > min_magnitude:
            filtered_earthquakes.append(earthquake)
    return filtered_earthquakes


def get_depth(earthquake):
    return earthquake["depth"]


def sort_by_depth(earthquakes):
    sorted_earthquakes = sorted(earthquakes, key=get_depth)
    return sorted_earthquakes


def handle_operation(operation_choice, earthquakes):
    if operation_choice == "1":
        display_results(earthquakes, PLACE_DISPLAY_MAX_SIZE)
    elif operation_choice == "2":
        min_magnitude = display_filter_by_magnitude_ui()
        filtered_earthquakes = filter_by_magnitude(earthquakes, min_magnitude)
        display_results(filtered_earthquakes, PLACE_DISPLAY_MAX_SIZE)
    elif operation_choice == "3":
        sorted_earthquakes = sort_by_depth(earthquakes)
        display_results(sorted_earthquakes, PLACE_DISPLAY_MAX_SIZE)
    elif operation_choice == "4":
        pass
    elif operation_choice == "5":
        pass
    elif operation_choice == "6":
        pass


def main():
    file_data = prepare_regions_coordinates(CSV_PATH)
    if file_data is None:
        return
    elif len(REGIONS_OPTIONS) != len(file_data):
        print(
            "Configuration error: The number of regions in the CSV file does not match the number of menu options."
        )
        return
    regions_dictionary = get_choice_regions_dictionary(file_data, REGIONS_OPTIONS)
    operation_choice = ""
    while True:
        region_choice = display_region_menu()
        if region_choice == "0":
            print("Goodbye!")
            return
        elif region_choice in ["1", "2", "3", "4", "5", "6", "7", "8"]:
            while True:
                if operation_choice == "8":
                    operation_choice = ""
                    break
                time_choice = display_time_period_menu()
                if time_choice == "0":
                    break
                elif time_choice in ["1", "2", "3", "4"]:
                    print("Fetching earthquake data from USGS API...")
                    load_result = load_earthquake_data(
                        region_choice, time_choice, regions_dictionary
                    )
                    if load_result is None:
                        print("Unable to load earthquake data.")
                        print(
                            "Please select a time period to try again or choose 0 to return to the region menu."
                        )
                        continue
                    else:
                        print("Data successfully received.")
                        earthquakes, received_earthquakes, skipped_records = load_result
                        print("Data processing completed.")
                        display_processing_summary(
                            received_earthquakes, skipped_records
                        )
                        while True:
                            operation_choice = display_operation_menu()
                            if operation_choice == "0":
                                print("Goodbye!")
                                return
                            elif operation_choice in ["1", "2", "3", "4", "5", "6"]:
                                handle_operation(operation_choice, earthquakes)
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
