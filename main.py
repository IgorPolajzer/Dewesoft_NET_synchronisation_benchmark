from pathlib import Path

from file_util import crop_to_shortest, extract_channel, load_benchmarks
from plot_util import plot_delta_t

EXPORTS_DIR = Path(r"C:\Users\Public\Documents\Dewesoft\Exports")
OUTPUT_FILE = Path(__file__).parent / "benchmarks" / "delta_t_comparison.png"

BENCHMARK_FILES = (
    "Standalone_synchronisation",
    "Clock_trigger_synchronisation",
    "IRIG-B_DC_synchronisation",
    "IRIG-B_DC_disconnection_synchronisation",
)

ZOOMED_BENCHMARKS = (
    "Clock_trigger_synchronisation",
    "IRIG-B_DC_synchronisation",
    "IRIG-B_DC_disconnection_synchronisation",
)

DELTA_T_CHANNEL = (
    "Channel :A diagnostic measurment,169.254.8.120:B diagnostic measurement/Delta T[ms]"
)


def main() -> None:
    benchmarks = load_benchmarks(EXPORTS_DIR, BENCHMARK_FILES)

    delta_t_channels = { name: extract_channel(benchmark, DELTA_T_CHANNEL) for name, benchmark in benchmarks.items() }
    delta_t_channels = crop_to_shortest(delta_t_channels)

    plot_delta_t(delta_t_channels, ZOOMED_BENCHMARKS, OUTPUT_FILE)


if __name__ == "__main__":
    main()
