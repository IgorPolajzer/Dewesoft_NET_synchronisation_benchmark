import json
import re
from pathlib import Path

Samples = list[tuple[float, float]]

# Dewesoft exports array channel rows without separating commas ("]\n[").
MISSING_ROW_COMMA = re.compile(r"\]\s*\n\[")


def repair_dewesoft_json(text: str) -> str:
    return MISSING_ROW_COMMA.sub("],\n[", text)


def load_json(file_path: Path) -> dict:
    text = file_path.read_text(encoding="utf-8")
    return json.loads(repair_dewesoft_json(text))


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
