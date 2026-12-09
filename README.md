# Dewesoft NET Synchronisation Benchmark

**Dewesoft NET Synchronisation Benchmark** shows why synchronisation matters when one measurement is spread over several DAQ devices, and measures how well the different Dewesoft NET sync methods work.

Large rotating machines, such as gas turbines, need sensors at many points, and these often end up on separate DAQ devices. Order tracking combines the vibration of the machine with its rotation angle, so all signals must share one time base: a time offset between devices directly distorts the result. The project simulates this on the **Dewesoft vibro kit** (2 encoders for the machine angle, an IEPE accelerometer for vibration, screws for artificial imbalance), with the sensors split over two Dewesoft NET units, each on its own PC.

To measure the time offset between the units, both measure the same diagnostic square wave. A C++ Script detects its edges on both units and outputs the delay `Delta T` between them. The benchmark compares three NET sync methods:

- **Standalone:** no sync, each unit runs on its own clock. Shows clock drift.
- **Clock/Trigger:** sample sync over a sync cable.
- **IRIG-B DC:** time sync over a sync cable, also tested with the cable disconnected mid-measurement.

The presentation in `documentation/` gives the full background.

## Results

![Delta T between devices](benchmarks/delta_t_comparison.png)

## Project structure

```
├── main.py                      Plots Delta T of all benchmarks from the JSON exports
├── requirements.txt
├── file_util.py                 Loads the DewesoftX JSON exports and extracts a channel
├── plot_util.py                 Comparison plot (log scale, zoomed insets)
├── cpp_script/                  C++ Script that measures Delta T (main.cpp, README)
├── dewesoft_files/
│   ├── setup/
│   │   ├── Igor_second_project_master.dxs   Master setup: channels, C++ Script, order tracking, displays
│   │   └── Igor_second_project_slave.dxs    Slave setup: B encoder, B diagnostic measurement
│   ├── master_projects/         Master project per sync method (clock master)
│   ├── slave_projects/          Slave project per sync method (clock slave)
│   └── sequencer/
│       └── Synchronisation_demo.dxt         Benchmark sequence
├── benchmarks/                  Result plot
└── documentation/               Presentation
```

## Requirements

- Two Dewesoft NET units, each with DewesoftX: a master with an analog output, and a slave (SBOX)
- Sync cable between the units (for Clock/Trigger and IRIG-B DC)
- Dewesoft vibro kit (encoders, IEPE accelerometer)
- [DSMinGW](https://downloads.dewesoft.com/developers/dsmingw.exe) for the C++ Script
- 64-bit Python 3.9+

## Setup

1. **Wire the diagnostic signal** from the master's AO (`Diagnostic signal`) to AI 5 on the master and AI 0 on the slave. Connect the sync cable between the units.

2. **Load the projects**

   - Master: add the three projects from `master_projects/` to DewesoftX under the same names. The sequence loads them by name.
   - Slave: import the three projects from `slave_projects/` on the SBOX.

3. **Copy the setups**

   The sequence loads `C:\Users\Public\Documents\Dewesoft\Setups\Igor_second_project.dxs`. Copy `Igor_second_project_master.dxs` there under that name, or change the *Load setup* steps. Load `Igor_second_project_slave.dxs` on the slave.

4. **Check the C++ Script**

   The script code is stored in the master setup. If `cpp_script/main.cpp` changes, paste it into the C++ Script channel (`Time drift`) and compile. Settings are in [`cpp_script/README.md`](cpp_script/README.md).

5. **Install the Python dependencies**

   ```
   python -m venv .venv
   .venv\Scripts\pip install -r requirements.txt
   ```

6. **Adjust the Python paths in the sequence**

   In the step of `Synchronisation_demo.dxt` that runs `main.py`, set the **Python interpreter** to `.venv\Scripts\python.exe` in your project folder (the virtual environment from step 5), and the script path to `main.py` in your project folder.

## Running

Start the sequence `Synchronisation_demo.dxt` on the master. For each sync method it loads the project and setup, stores for `benchmark_time` (10 s), recalculates the C++ Script offline and exports the data to JSON. Between the runs it asks you to switch the project on the SBOX, and before the last run to disconnect the sync cable (`disconnect_benchmark_time`, 30 s). At the end it runs `main.py`, which plots the results.

To plot again without the sequence, from the project folder:

```
.venv\Scripts\python.exe main.py
```

`main.py` reads the exports from `C:\Users\Public\Documents\Dewesoft\Exports` and saves the plot to `benchmarks/delta_t_comparison.png`.

## Configuration

In `main.py`:

| Setting | Meaning |
|---------|---------|
| `EXPORTS_DIR` | Folder with the JSON exports from the sequence |
| `BENCHMARK_FILES` | Export names, one per benchmark (match the file name variables in the sequence) |
| `DELTA_T_CHANNEL` | Full name of the `Delta T` channel in the export |
| `ZOOM_WINDOWS` | Benchmarks shown in each zoomed inset, and their unit |

**Channel not found.** `DELTA_T_CHANNEL` includes the input channel names and the slave IP. If a channel or the slave is renamed in DewesoftX, update it to the name shown in the export.

## Expansion

The demo is bench-scale (USB + NET + sync cable). Possible next steps: test more sync methods (NTP, GPS PPS, SoftSync), add more NET units with one shared clock source, and move towards a real configuration with more accelerometers (2 axes per bearing) and mixed device families (SIRIUS + KRYPTON via ECAT-SYNC-JUNCTION).
