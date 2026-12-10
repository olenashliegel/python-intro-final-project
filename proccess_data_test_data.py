from main import process_data, validate_earthquake_fields, validate_time_field
from datetime import datetime, timezone, timedelta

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
        # 18. Mag NaN
        {
            "id": "test18",
            "properties": {"mag": "NaN", "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 19. Mag inf
        {
            "id": "test19",
            "properties": {"mag": "inf", "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 20. Mag -inf
        {
            "id": "test20",
            "properties": {"mag": "-inf", "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, 10.0]},
        },
        # 21. Depth NaN
        {
            "id": "test21",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, "NaN"]},
        },
        # 22. Depth inf
        {
            "id": "test22",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, "inf"]},
        },
        # 23. Depth -inf
        {
            "id": "test23",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 35.2, "-inf"]},
        },
        # 24. latitude - NaN
        {
            "id": "test24",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, "NaN", 10.0]},
        },
        # 25. latitude - inf
        {
            "id": "test25",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, "inf", 10.0]},
        },
        # 26. latitude - -inf
        {
            "id": "test26",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, "-inf", 10.0]},
        },
        # 27. latitude < - 90
        {
            "id": "test27",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, -90.01, 10.0]},
        },
        # 28. latitude > 90
        {
            "id": "test28",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 90.01, 10.0]},
        },
        # 29. latitude = - 90 Valid record
        {
            "id": "test29",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, -90.0, 10.0]},
        },
        # 30. latitude = 90 Valid record
        {
            "id": "test30",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 90.0, 10.0]},
        },
        # 31. latitude =0 Valid record
        {
            "id": "test31",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [140.5, 0.0, 10.0]},
        },
        # 32. longitude - NaN
        {
            "id": "test32",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": ["NaN", 35.2, 10.0]},
        },
        # 33. longitude - inf
        {
            "id": "test33",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": ["inf", 35.2, 10.0]},
        },
        # 34. longitude - -inf
        {
            "id": "test34",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": ["-inf", 35.2, 10.0]},
        },
        # 35. longitude < - 180
        {
            "id": "test35",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [-180.01, -90.00, 10.0]},
        },
        # 36. longitude > 180
        {
            "id": "test36",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [180.01, 90.00, 10.0]},
        },
        # 37. longitude = - -180 Valid record
        {
            "id": "test37",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [-180.0, -90.0, 10.0]},
        },
        # 38. longitude = 180 Valid record
        {
            "id": "test38",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [180.0, 90.0, 10.0]},
        },
        # 39. longitude =0 Valid record
        {
            "id": "test39",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1796657000000},
            "geometry": {"coordinates": [0.0, 35.2, 10.0]},
        },
        # 40. Time Valid record
        {
            "id": "test40",
            "properties": {"mag": 4.5, "place": "Japan", "time": -1000},
            "geometry": {"coordinates": [0.0, 35.2, 10.0]},
        },
        # 41. Time in the future
        {
            "id": "test41",
            "properties": {"mag": 4.5, "place": "Japan", "time": 1830297600000},
            "geometry": {"coordinates": [0.0, 35.2, 10.0]},
        },
    ]
}

data, received, skipped = process_data(test_data)
print(skipped)
validated_data, skipped = validate_earthquake_fields(data, skipped)
print(skipped)
for row in validated_data:
    print(row)
    print()

earthquake = {
    "id": "test01",
    "mag": 4.5,
    "longitude": 140.5,
    "latitude": 35.2,
    "depth": 10.0,
    "place": "Japan",
    "time": 10**100,
}

now_time = datetime.now(timezone.utc)

validate_time_field(earthquake, now_time)
