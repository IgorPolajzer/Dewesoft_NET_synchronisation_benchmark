import json
from pathlib import Path

Samples = list[tuple[float, float]]


def load_json(file_path: Path) -> dict:
    with file_path.open(encoding="utf-8") as file:
        return json.load(file)


def load_benchmarks(directory: Path, file_names: tuple[str, ...]) -> dict[str, dict]:
    return {name: load_json(directory / f"{name}.json") for name in file_names}


def extract_channel(benchmark: dict, channel_name: str) -> Samples:
    for trigger_block in benchmark["Data"]:
        if channel_name in trigger_block:
            return [(time, value) for time, value in trigger_block[channel_name]]
    raise KeyError(f"Channel '{channel_name}' not found in benchmark data")


def crop_to_shortest(channels: dict[str, Samples]) -> dict[str, Samples]:
    shortest_end = min(samples[-1][0] for samples in channels.values())
    return { name: [(time, value) for time, value in samples if time <= shortest_end] for name, samples in channels.items() }
