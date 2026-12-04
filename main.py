import requests
import csv
from datetime import datetime, timezone, timedelta

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
csv_path = "regions.csv"


def prepare_parameters(time_period, region):
    end_date = convert_date_to_string(datetime.now(timezone.utc))
    start_date = convert_date_to_string(get_start_day(time_period))
    if region is not None:
        minlatitude = region["minlatitude"]
        maxlatitude = region["maxlatitude"]
        minlongitude = region["minlongitude"]
        maxlongitude = region["maxlongitude"]
    else:
        minlatitude = ""
        maxlatitude = ""
        minlongitude = ""
        maxlongitude = ""
    return end_date, start_date, minlatitude, maxlatitude, minlongitude, maxlongitude


def fetch_data(
    end_date, start_date, minlatitude, maxlatitude, minlongitude, maxlongitude
):
    """Fetch data from the API. Returns the raw JSON response, or None."""
    try:
        response = requests.get(
            API_URL,
            params={
                "format": "geojson",
                "eventtype": "earthquake",
                "starttime": start_date,
                "endtime": end_date,
                "minlatitude": minlatitude,
                "maxlatitude": maxlatitude,
                "minlongitude": minlongitude,
                "maxlongitude": maxlongitude,
            },
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: could not fetch data. {e}")
        return None


def process_data(data):
    """Extract and transform the fields you need. Returns a list of dictionaries."""
    earthquakes = []
    if data is not None and data.get("features"):
        for event in data["features"]:
            if event.get("id"):
                try:
                    mag = float(event["properties"]["mag"])
                    longitude = float(event["geometry"]["coordinates"][0])
                    latitude = float(event["geometry"]["coordinates"][1])
                    depth = float(event["geometry"]["coordinates"][2])
                except (ValueError, TypeError, KeyError, IndexError):
                    print("Some fields are not correct. The record will be skipped")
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
    return earthquakes


def display_results(results):
    """Print results to the terminal in a readable format."""
    pass


def display_region_menu():
    print("<<====EARTHQUAKE EXPLORER====>")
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
    print("""1. Last 3 days
2. Last 7 days
3. Last 30 days

0. Back""")
    choice = input("Choose option (0-3): ").strip()
    return choice


def display_operation_menu():
    print("Select an operation:")
    print("""1. Filter by magnitude
2. Sort by depth
3. Show strongest earthquakes
4. Show statistics
5. Compare earthquake activity
6. Change time period
7. Change region

0. Exit""")
    choice = input("Choose option (0-7): ").strip()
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


def get_region_coordinates(file_data, region):
    for row in file_data:
        if row["region"].lower() == region.lower():
            return row


def main():
    operation_choice = ""
    while True:
        region_choice = display_region_menu()
        if region_choice == "0":
            print("Goodbye!")
            return
        elif region_choice in ["1", "2", "3", "4", "5", "6", "7", "8"]:
            while True:
                if operation_choice == "7":
                    operation_choice = ""
                    break
                time_choice = display_time_period_menu()
                if time_choice == "0":
                    break
                elif time_choice in ["1", "2", "3"]:
                    while True:
                        operation_choice = display_operation_menu()
                        if operation_choice == "0":
                            print("Goodbye!")
                            return
                        elif operation_choice in ["1", "2", "3", "4", "5"]:
                            pass
                        elif operation_choice == "6":
                            break
                        elif operation_choice == "7":
                            break
                        else:
                            print("Invalid option. Please choose 0 - 7")
                else:
                    print("Invalid option. Please choose 0 - 3")
        else:
            print("Invalid option. Please choose 0 - 8")


if __name__ == "__main__":
    #    main()
    file_data = prepare_regions_coordinates(csv_path)
    region = get_region_coordinates(file_data, "Europe")
    end_date, start_date, minlatitude, maxlatitude, minlongitude, maxlongitude = (
        prepare_parameters(3, region)
    )
    data = fetch_data(
        end_date, start_date, minlatitude, maxlatitude, minlongitude, maxlongitude
    )
    events = process_data(data)

    print(events)
