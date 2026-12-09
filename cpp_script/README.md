# Delta t - C++ Script

DewesoftX C++ Script that measures the time delay between two synchronization signals. `signal_A` is the reference and `signal_B` arrives at the same time or later. The script outputs the delay `delta_t` in milliseconds, once per period of the signals.

The inputs are ±5 V square waves (1 Hz) measured with a DAQ instrument. The delay can range from a few microseconds to 5 s.

## How it works

1. **Edge detection:** the time of each edge is the 0 V crossing, linearly interpolated between the two samples around it, so the resolution is finer than one sample. An edge is counted only once the signal passes ±2.5 V, so noise and jitter around 0 V do not create extra edges.
2. **Pairing:** the k-th edge of `signal_B` is paired with the k-th edge of `signal_A`, and `delta_t = t_B − t_A`. Because edges are counted, delays longer than one period are measured correctly.
3. **Output:** one value per rising edge (`EDGE_MODE = 1`), or per falling edge with `EDGE_MODE = -1`.

## Requirements

- DewesoftX with the C++ Script module
- [DSMinGW](https://downloads.dewesoft.com/developers/dsmingw.exe), the compiler package for C++ Scripts in DewesoftX ([Dewesoft Developer downloads](https://dewesoft.com/download/developer-downloads)). It installs to `C:\Program Files (x86)\DSMinGW`.

DSMinGW supports **C++11** only. Do not use newer language features or headers.

## Setup in DewesoftX

1. Add a **C++ Script** math channel and set it up in the *Configure* tab:

   | Setting | Value |
   |---------|-------|
   | Calculation call | Block based, block size 100 ms (e.g. 2000 samples at 20 kHz) |
   | Inputs | `signal_A` (first: sets the call rate), `signal_B` |
   | Output | `delta_t`: Scalar, **Asynchronous**, unit `ms`, expected async rate 1 value/s |

   Both inputs must be synchronous channels with the same sample rate.

2. Paste the contents of `main.cpp` into the code editor and compile.

3. Show `delta_t` with at least 3 decimals. A delay of 3 µs is `0.003` ms and would otherwise be displayed as 0.

## Limitations

- **Delays longer than one period (1 s)** are measured correctly only if both signals start toggling after the measurement starts. If both are already running at the start, a delay of 3.4 s cannot be distinguished from 0.4 s and is reported as 0.4 s.
- **Accuracy** depends on the sample rate and the edge steepness. At 20 kHz one sample is 50 µs. The interpolation resolves less than that only when an edge spans several samples (typically due to the DAQ's anti-aliasing filter). For delays of a few µs, use a sample rate of 1 MHz or higher.
- **Block size** must stay well below 1 s, otherwise values can be lost.

## Configuration

Constants at the top of `main.cpp`:

| Constant | Default | Meaning |
|----------|---------|---------|
| `MID_LEVEL` | `0.0` V | Level whose crossing defines the edge time |
| `HIGH_LEVEL`, `LOW_LEVEL` | `±2.5` V | Hysteresis levels that confirm an edge |
| `EDGE_MODE` | `1` | Measured edges: `1` rising, `-1` falling |
| `MAX_DELAY_S` | `6.0` s | Longest accepted delay (5 s + margin) |
| `MAX_LEAD_S` | `0.01` s | How much earlier B may come than A (jitter at ~0 delay) |
