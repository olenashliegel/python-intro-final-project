import matplotlib.pyplot as plt
import os
from datetime import datetime, timezone

EXPORT_FOLDER_NAME = "visualization"


def prepare_file_name(
    main_text,
    time_period,
    suffix="",
    region="",
    new_region="",
):
    if not os.path.exists(EXPORT_FOLDER_NAME):
        os.makedirs(EXPORT_FOLDER_NAME)
    if new_region is None:
        region_addition = ""
    elif new_region != "":
        region_addition = (
            "_" + region.replace(" ", "_") + "_vs_" + new_region.replace(" ", "_")
        )
    else:
        region_addition = "_" + region.replace(" ", "_")
    file_name = f"{main_text}{region_addition}_period_last_{time_period}day{suffix}_{datetime.now(tz=timezone.utc).strftime('%Y_%m_%d_%H_%M_%S')}.png"
    return os.path.join(EXPORT_FOLDER_NAME, file_name)


def create_earthquake_activity_by_region_barh(
    regions_dictionaries, time_period, strong_magnitude
):
    regions = []
    earthquakes_counts = []
    strong_earthquake_counts = []
    suffix = "" if time_period == 1 else "s"
    title = f"Earthquake Activity by Region - Last {time_period} day{suffix}"
    for region in regions_dictionaries:
        regions.append(region["region"])
        earthquakes_counts.append(region["count"])
        strong_earthquake_counts.append(region["strong_count"])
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
    axes[1].set_title(
        f"Earthquakes with Magnitude ≥ {strong_magnitude:.1f}", fontweight="bold"
    )
    axes[1].set_xlabel("Counts", fontweight="bold")
    axes[1].bar_label(strong_count_bars, padding=4, fontweight="bold")
    axes[1].margins(x=0.15)
    try:
        file_path = prepare_file_name(
            "Earthquake_Activity_by_Region", time_period, suffix, new_region=None
        )
        fig.savefig(file_path, dpi=300)
    except OSError as e:
        print(f"""Unable to save file. Error: {e}
Please try again later.""")
    else:
        print(f"{file_path} successfully saved")
    plt.show()
    plt.close(fig)


def create_scatter_plot_magnitude_depth_dependency(
    region_scatter_data,
    region_scatter_data_worldwide,
    time_period,
    pearson_coefficient,
    pearson_coefficient_worldwide,
):
    suffix = "" if time_period == 1 else "s"
    if region_scatter_data_worldwide["region"] == "":
        region_subtitle = region_scatter_data["region"]
    else:
        region_subtitle = f"{region_scatter_data["region"]} vs. {region_scatter_data_worldwide["region"]}"
    title = f"""Magnitude vs. Depth
{region_subtitle} — Last {time_period} day{suffix}"""

    fig, axe = plt.subplots(figsize=(15, 8), facecolor="#F2F2F2")
    fig.set_facecolor("#F2F2F2")
    axe.set_facecolor("#F7F8FA")
    if pearson_coefficient == "N/A":
        r_label = pearson_coefficient
    else:
        r_label = f"{pearson_coefficient:.2f}"
    label_name = f"{region_scatter_data['region']} (r={r_label}, n={len(region_scatter_data['depth_list_x'])})"
    axe.scatter(
        region_scatter_data["depth_list_x"],
        region_scatter_data["magnitudes_list_y"],
        color="#C05D3C",
        label=label_name,
        alpha=0.85,
        s=28,
        zorder=2,
    )
    if region_scatter_data_worldwide["region"] != "":
        if pearson_coefficient_worldwide == "N/A":
            r_label_worldwide = pearson_coefficient_worldwide
        else:
            r_label_worldwide = f"{pearson_coefficient_worldwide:.2f}"
        label_name_worldwide = f"{region_scatter_data_worldwide['region']} (r={r_label_worldwide}, n={len(region_scatter_data_worldwide['depth_list_x'])})"
    else:
        label_name_worldwide = ""
    axe.scatter(
        region_scatter_data_worldwide["depth_list_x"],
        region_scatter_data_worldwide["magnitudes_list_y"],
        color="#8496AA",
        label=label_name_worldwide,
        alpha=0.6,
        s=28,
        zorder=1,
    )

    axe.legend(
        loc="best",
        fontsize=14,
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#B0B7BF",
    )

    axe.grid(
        True,
        linestyle="--",
        linewidth=0.8,
        alpha=0.5,
        color="#DCE2E8",
    )
    axe.set_axisbelow(True)

    axe.set_title(
        title,
        fontsize=16,
        fontweight="bold",
        color="#303B45",
        pad=14,
    )
    axe.set_ylabel("Magnitude", fontsize=14, color="#303B45")
    axe.set_xlabel("Depth (km)", fontsize=14, color="#303B45")
    axe.tick_params(axis="both", labelsize=12, labelcolor="#303B45", color="#B0B7BF")

    axe.spines["top"].set_color("#B0B7BF")
    axe.spines["bottom"].set_color("#B0B7BF")
    axe.spines["left"].set_color("#B0B7BF")
    axe.spines["right"].set_color("#B0B7BF")
    try:
        file_path = prepare_file_name(
            "Magnitude_vs_Depth",
            time_period,
            suffix,
            region_scatter_data["region"],
            region_scatter_data_worldwide["region"],
        )
        fig.savefig(
            file_path,
            dpi=300,
            bbox_inches="tight",
        )
    except OSError as e:
        print(f"""Unable to save file. Error: {e}
Please try again later.""")
    else:
        print(f"{file_path} successfully saved")
    plt.show()
    plt.close(fig)
