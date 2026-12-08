from main import process_data

test_data = {
    "features": [
        # 1. Valid record
        {
            "id": "test01",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 5. Time is a string
        {
            "id": "test05",
            "properties": {"mag": 4.1, "place": "Mexico", "time": "1796657000000"},
            "geometry": {"coordinates": [-100.0, 20.0, 12.0]},
        },
        # 2. Time is zero
        {
            "id": "test02",
            "properties": {"mag": 3.2, "place": "Alaska", "time": 0},
            "geometry": {"coordinates": [-150.2, 60.1, 5.0]},
        },
        # 3. Time key is missing
        {
            "id": "test03",
            "properties": {"mag": 2.5, "place": "California"},
            "geometry": {"coordinates": [-120.5, 35.0, 8.0]},
        },
        # 4. Time is None
        {
            "id": "test04",
            "properties": {"mag": 3.1, "place": "Chile", "time": None},
            "geometry": {"coordinates": [-70.2, -30.5, 15.0]},
        },
        # 6. Time is a float
        {
            "id": "test06",
            "properties": {"mag": 2.8, "place": "Turkey", "time": 1796657000000.5},
            "geometry": {"coordinates": [35.0, 39.0, 7.0]},
        },
        # 7. Place key is missing
        {
            "id": "test07",
            "properties": {"mag": 3.4, "time": 1796657000000},
            "geometry": {"coordinates": [20.0, 40.0, 9.0]},
        },
        # 8. Place is an empty string
        {
            "id": "test08",
            "properties": {"mag": 3.5, "place": "", "time": 1796657000000},
            "geometry": {"coordinates": [20.0, 40.0, 9.0]},
        },
        # 9. Place is an integer
        {
            "id": "test09",
            "properties": {"mag": 3.6, "place": 123, "time": 1796657000000},
            "geometry": {"coordinates": [20.0, 40.0, 9.0]},
        },
        # 10. Place is None
        {
            "id": "test10",
            "properties": {"mag": 3.7, "place": None, "time": 1796657000000},
            "geometry": {"coordinates": [20.0, 40.0, 9.0]},
        },
        # 11. ID key is missing
        {
            "properties": {"mag": 4.0, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 12. ID is an integer
        {
            "id": 12345,
            "properties": {"mag": 4.0, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 13. ID is an empty string
        {
            "id": "",
            "properties": {"mag": 4.0, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 14. Numeric values are strings
        {
            "id": "test14",
            "properties": {"mag": "4.5", "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": ["140.5", "35.2", "10.0"]},
        },
        # 15. Invalid magnitude
        {
            "id": "test15",
            "properties": {
                "mag": "invalid",
                "place": "Japan",
                "time": 1796657000000,
            },
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 16. Depth is missing
        {
            "id": "test16",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2]},
        },
        # 17. Time is boolean
        {
            "id": "test17",
            "properties": {"mag": 4.5, "place": "Japan", "time": True},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
    ]
}

data, receive, skipped = process_data(test_data)
for row in data:
    print(row)
    print()
