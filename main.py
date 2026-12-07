import json
from pathlib import Path

EXPORTS_DIR = Path(r"C:\Users\Public\Documents\Dewesoft\Exports")

BENCHMARK_FILES = (
    "Standalone_synchronisation",
    "Clock_trigger_synchronisation",
    "IRIG-B_DC_synchronisation",
)


def load_json(file_path: Path) -> dict:
    with file_path.open(encoding="utf-8") as file:
        return json.load(file)


def load_benchmarks(directory: Path, file_names: tuple[str, ...]) -> dict[str, dict]:
    return {name: load_json(directory / f"{name}.json") for name in file_names}


def main() -> None:
    benchmarks = load_benchmarks(EXPORTS_DIR, BENCHMARK_FILES)

    standalone_sync = benchmarks["Standalone_synchronisation"]
    clock_trigger_sync = benchmarks["Clock_trigger_synchronisation"]
    irig_b_dc_sync = benchmarks["IRIG-B_DC_synchronisation"]
    print("")


if __name__ == "__main__":
    main()
