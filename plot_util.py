from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from file_util import Samples

ZOOM_PADDING_RATIO = 0.2
ZOOM_INSET_BOUNDS = (
    (0.09, 0.22, 0.38, 0.45),
    (0.57, 0.22, 0.39, 0.45),
)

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


@dataclass(frozen=True)
class ZoomWindow:
    title: str
    benchmarks: tuple[str, ...]
    unit: str
    scale_from_ms: float


def plot_channels(axes: plt.Axes, channels: dict[str, Samples], colors: dict[str, str]) -> None:
    for name, samples in channels.items():
        times, values = zip(*samples)
        style = LINE_STYLES.get(name, DEFAULT_LINE_STYLE)
        axes.plot(times, values, color=colors[name], label=name, **style)


def add_zoom_inset(
    axes: plt.Axes,
    channels: dict[str, Samples],
    colors: dict[str, str],
    zoom: ZoomWindow,
    bounds: tuple[float, float, float, float],
) -> None:
    zoomed_values = [value for name in zoom.benchmarks for _, value in channels[name]]
    padding = (max(zoomed_values) - min(zoomed_values)) * ZOOM_PADDING_RATIO

    inset = axes.inset_axes(bounds)
    plot_channels(inset, {name: channels[name] for name in zoom.benchmarks}, colors)
    inset.set_ylim(min(zoomed_values) - padding, max(zoomed_values) + padding)
    inset.yaxis.set_major_formatter(
        FuncFormatter(lambda value, _: f"{value * zoom.scale_from_ms:.3f}")
    )
    inset.set_ylabel(f"Delta T [{zoom.unit}]", fontsize=8)
    inset.set_title(f"Zoom: {zoom.title} (linear)", fontsize=9)
    inset.tick_params(labelsize=8)
    inset.grid(True, linestyle="--", alpha=0.5)
    axes.indicate_inset_zoom(inset, edgecolor="grey")


def plot_delta_t(
    channels: dict[str, Samples], zoom_windows: tuple[ZoomWindow, ...], output_file: Path
) -> None:
    colors = {name: f"C{index}" for index, name in enumerate(channels)}

    figure, axes = plt.subplots(figsize=(16, 9))
    plot_channels(axes, channels, colors)

    axes.set_yscale("log")
    axes.set_xlabel("Time since storing started [s]")
    axes.set_ylabel("Delta T [ms]")
    axes.set_title("Synchronisation benchmark: Delta T between devices (log scale)")
    axes.grid(True, which="both", linestyle="--", alpha=0.5)
    axes.legend(loc="upper right")

    for zoom, bounds in zip(zoom_windows, ZOOM_INSET_BOUNDS):
        add_zoom_inset(axes, channels, colors, zoom, bounds)

    figure.tight_layout()

    output_file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_file, dpi=150)
    plt.show()
