from main import process_data, display_results, display_processing_summary

# TEST 1: Mixed valid and invalid records
test_data = {
    "features": [
        {
            "id": "test_1",
            "properties": {
                "mag": 5.2,
                "place": "Japandggfdggfdsggggggggg fdgsdgsgdsgd dfgfdsgf dfg  dsf dasf dsf fsdfsafasdef  sdfr fasrfweasfd dsf ads ",
                "time": 1796300000000,
            },
            "geometry": {"coordinates": [140.5, 35.2, 10]},
        },
        {
            # Missing ID
            "properties": {"mag": 4.5, "place": "Europe"},
            "geometry": {"coordinates": [20, 45, 15]},
        },
        {
            "id": "test_3",
            "properties": {"mag": None, "place": "Alaska"},
            "geometry": {"coordinates": [-150, 60, 20]},
        },
        {
            "id": "test_4",
            "properties": {"mag": 0, "place": "California"},
            "geometry": {"coordinates": [-120, 35, 5]},
        },
        {
            "id": "test_5",
            "properties": {"mag": "abc", "place": "Mexico"},
            "geometry": {"coordinates": [-100, 20, 30]},
        },
        {
            "id": "test_6",
            "properties": {"mag": 4.2, "place": "Indonesia"},
            # Missing depth
            "geometry": {"coordinates": [120, -5]},
        },
        {
            "id": "test_7",
            "properties": {"mag": 3.5, "time": 1796300000000},
            # Missing place
            "geometry": {"coordinates": [30, 40, 12]},
        },
        {
            "id": "test_8",
            "properties": {"mag": -0.5, "place": "Alaska"},
            # Missing time
            "geometry": {"coordinates": [-150, 60, 8]},
        },
    ]
}

print("TEST 1: Mixed valid and invalid records")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(test_data)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)


# TEST 2: All records are valid
test_data_all_correct = {
    "features": [
        {
            "id": "test_1",
            "properties": {"mag": 5.2, "place": "Japan", "time": 1796300000000},
            "geometry": {"coordinates": [140.5, 35.2, 10]},
        },
        {
            "id": "test_4",
            "properties": {"mag": 0, "place": "California"},
            "geometry": {"coordinates": [-120, 35, 5]},
        },
        {
            "id": "test_7",
            "properties": {"mag": 3.5, "time": 1796300000000},
            # Missing place
            "geometry": {"coordinates": [30, 40, 12]},
        },
        {
            "id": "test_8",
            "properties": {"mag": -0.5, "place": "Alaska"},
            # Missing time
            "geometry": {"coordinates": [-150, 60, 8]},
        },
    ]
}

print("\nTEST 2: All records are valid")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(test_data_all_correct)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)


# TEST 3: All records are invalid
test_data_incorrect = {
    "features": [
        {
            # Missing ID
            "properties": {"mag": 4.5, "place": "Europe"},
            "geometry": {"coordinates": [20, 45, 15]},
        },
        {
            "id": "test_3",
            "properties": {"mag": None, "place": "Alaska"},
            "geometry": {"coordinates": [-150, 60, 20]},
        },
        {
            "id": "test_5",
            "properties": {"mag": "abc", "place": "Mexico"},
            "geometry": {"coordinates": [-100, 20, 30]},
        },
        {
            "id": "test_6",
            "properties": {"mag": 4.2, "place": "Indonesia"},
            # Missing depth
            "geometry": {"coordinates": [120, -5]},
        },
    ]
}

print("\nTEST 3: All records are invalid")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(test_data_incorrect)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)


# TEST 4: Input data is None
test_data_none = None

print("\nTEST 4: Input data is None")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(test_data_none)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)


# TEST 5: Features value is None
test_data_feature_none = {"features": None}

print("\nTEST 5: Features value is None")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(
    test_data_feature_none
)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)


# TEST 6: Empty dictionary
test_data_empty = {}

print("\nTEST 6: Empty dictionary")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(test_data_empty)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)


# TEST 7: Empty features list
test_data_empty_feature = {"features": []}

print("\nTEST 7: Empty features list")
print("\nActual result:")
earthquakes, received_earthquakes, skipped_records = process_data(
    test_data_empty_feature
)
display_results(earthquakes, 60)
display_processing_summary(received_earthquakes, skipped_records)
