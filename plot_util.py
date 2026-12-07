from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from file_util import Samples

MS_TO_US = 1000
SUBPLOT_WIDTH = 4.7

DEFAULT_LINE_STYLE = {"linestyle": "-", "marker": "o", "markersize": 6}
LINE_STYLES = {
    "IRIG-B_DC_synchronisation": {
        "linestyle": "--",
        "marker": "o",
        "markersize": 11,
        "markerfacecolor": "none",
        "markeredgewidth": 1.8,
    },
    "IRIG-B_DC_disconnection_synchronisation": {
        "linestyle": ":",
        "marker": "s",
        "markersize": 8,
        "markerfacecolor": "none",
        "markeredgewidth": 1.5,
    },
}


def plot_channels(axes: plt.Axes, channels: dict[str, Samples], colors: dict[str, str]) -> None:
    for name, samples in channels.items():
        times, values = zip(*samples)
        style = LINE_STYLES.get(name, DEFAULT_LINE_STYLE)
        axes.plot(times, values, color=colors[name], label=name, **style)


def add_overlap_inset(
    axes: plt.Axes,
    channels: dict[str, Samples],
    colors: dict[str, str],
    overlapping: tuple[str, ...],
) -> None:
    overlapping_values = [value for name in overlapping for _, value in channels[name]]
    padding = (max(overlapping_values) - min(overlapping_values)) * 0.2

    inset = axes.inset_axes((0.35, 0.3, 0.4, 0.45))
    plot_channels(inset, {name: channels[name] for name in overlapping}, colors)
    inset.set_ylim(min(overlapping_values) - padding, max(overlapping_values) + padding)
    inset.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value * MS_TO_US:.3f}"))
    inset.set_ylabel("Delta T [µs]", fontsize=8)
    inset.set_title("Zoom: synchronised benchmarks (linear)", fontsize=9)
    inset.tick_params(labelsize=8)
    inset.grid(True, linestyle="--", alpha=0.5)
    axes.indicate_inset_zoom(inset, edgecolor="grey")


def plot_overview(
    axes: plt.Axes,
    channels: dict[str, Samples],
    colors: dict[str, str],
    zoomed: tuple[str, ...],
) -> None:
    plot_channels(axes, channels, colors)

    axes.set_yscale("log")
    axes.set_ylabel("Delta T [ms]")
    axes.set_title("Absolute Delta T between devices (log scale)")
    axes.grid(True, which="both", linestyle="--", alpha=0.5)
    axes.legend(loc="upper right", bbox_to_anchor=(1, 0.9))

    add_overlap_inset(axes, channels, colors, zoomed)


def plot_deviation(axes: plt.Axes, name: str, samples: Samples, color: str) -> None:
    times, values = zip(*samples)
    mean_delta_t = mean(values)
    deviations_us = [(value - mean_delta_t) * MS_TO_US for value in values]
    peak_to_peak_us = max(deviations_us) - min(deviations_us)

    axes.plot(times, deviations_us, marker="o", color=color)
    axes.axhline(0, color="grey", linewidth=0.8)
    axes.set_title(
        f"{name}\nmean = {mean_delta_t:.4f} ms, peak-to-peak = {peak_to_peak_us:.3f} µs",
        fontsize=10,
    )
    axes.set_xlabel("Time since storing started [s]")
    axes.grid(True, linestyle="--", alpha=0.5)


def plot_delta_t(
    channels: dict[str, Samples], zoomed: tuple[str, ...], output_file: Path
) -> None:
    colors = {name: f"C{index}" for index, name in enumerate(channels)}

    figure = plt.figure(figsize=(SUBPLOT_WIDTH * len(channels), 9))
    grid = figure.add_gridspec(2, len(channels))

    overview_axes = figure.add_subplot(grid[0, :])
    plot_overview(overview_axes, channels, colors, zoomed)

    deviation_axes = [
        figure.add_subplot(grid[1, column], sharex=overview_axes)
        for column in range(len(channels))
    ]

    for axes, (name, samples) in zip(deviation_axes, channels.items()):
        plot_deviation(axes, name, samples, colors[name])

    deviation_axes[0].set_ylabel("Deviation from mean [µs]")

    figure.suptitle("Synchronisation benchmark: Delta T between devices")
    figure.tight_layout()

    output_file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_file, dpi=150)
    plt.show()
