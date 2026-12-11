import matplotlib.pyplot as plt
import os
from datetime import datetime, timezone

EXPORT_FOLDER_NAME = "visualization"


def prepare_file_name(
    main_text,
    time_period,
    suffix="",
):
    if not os.path.exists(EXPORT_FOLDER_NAME):
        os.makedirs(EXPORT_FOLDER_NAME)
    file_name = f"{main_text}_period_last_{time_period}day{suffix}_{datetime.now(tz=timezone.utc).strftime('%Y_%m_%d_%H_%M_%S')}.png"
    return os.path.join(EXPORT_FOLDER_NAME, file_name)


def create_earthquake_activity_by_region_barh(regions_dictionaries, time_period):
    regions = []
    earthquakes_counts = []
    strong_earthquake_counts = []
    suffix = "" if time_period == 1 else "s"
    title = f"Earthquake Activity by Region - Last {time_period} day{suffix}"
    file_path = prepare_file_name("Earthquake_Activity_by_Region", time_period, suffix)
    for region in regions_dictionaries:
        regions.append(region["region"])
        earthquakes_counts.append(region["counts"])
        strong_earthquake_counts.append(region["strong_counts"])
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(15, 7),
        sharey=True,
        layout="constrained",
        facecolor="#F2F2F2",
    )
    fig.suptitle(title, fontsize=18, fontweight="bold")
    fig.get_layout_engine().set(rect=[0, 0, 0.95, 0.98])
    count_bars = axes[0].barh(regions, earthquakes_counts, color="#3B6E8C")
    axes[0].set_title("All Earthquakes", fontweight="bold")
    axes[0].set_xlabel("Counts", fontweight="bold")
    axes[0].bar_label(count_bars, padding=4, fontweight="bold")
    axes[0].margins(x=0.15)
    strong_count_bars = axes[1].barh(regions, strong_earthquake_counts, color="#C86D51")
    axes[1].set_title("Earthquakes with Magnitude ≥ 5.0", fontweight="bold")
    axes[1].set_xlabel("Counts", fontweight="bold")
    axes[1].bar_label(strong_count_bars, padding=4, fontweight="bold")
    axes[1].margins(x=0.15)
    try:
        fig.savefig(file_path, dpi=300)
    except OSError as e:
        print(f"""Unable to save file. Error: {e}
Please try again later.""")
    else:
        print(f"{file_path} successfully saved")
    plt.show()
    plt.close(fig)


regions_data = [
    {"region": "North America", "counts": 1250, "strong_counts": 24},
    {"region": "South America", "counts": 430, "strong_counts": 38},
    {"region": "Europe", "counts": 215, "strong_counts": 5},
    {"region": "Asia", "counts": 980, "strong_counts": 62},
    {"region": "Africa", "counts": 75, "strong_counts": 3},
    {"region": "Australia and Oceania", "counts": 620, "strong_counts": 47},
    {"region": "Antarctica", "counts": 8, "strong_counts": 0},
]

create_earthquake_activity_by_region_barh(regions_data, 1)
