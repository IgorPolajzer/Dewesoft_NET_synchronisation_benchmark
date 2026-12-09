"""Delta T illustration: sampled rising edges of signal A and B, processed exactly like the
C++ script (Schmitt trigger at +/-2.5 V, edge time = linearly interpolated 0 V crossing)."""
import numpy as np
from scipy.special import erf
import matplotlib.pyplot as plt

# --- constants from the C++ script ---
MID_LEVEL, HIGH_LEVEL, LOW_LEVEL = 0.0, 2.5, -2.5
FS = 100e3                 # 100 kHz (script comment)
TS = 1.0 / FS              # 10 us

# --- synthetic signals: +/-5 V square-wave rising edge, smoothed by the ADC filter, small noise ---
rng = np.random.default_rng(7)
t = np.arange(-30e-6, 120e-6 + 1e-12, TS)          # sample times
tA_true, dt_true = 31.4e-6, 23.7e-6
sigma = 8e-6                                        # edge smoothing (anti-aliasing filter)
def edge(t0):
    return 5.0 * erf((t - t0) / (np.sqrt(2) * sigma)) + rng.normal(0, 0.03, t.size)
A = edge(tA_true)
B = edge(tA_true + dt_true)

# --- port of EdgeDetector::process ---
def detect(v, t):
    state = 1 if v[0] >= HIGH_LEVEL else (-1 if v[0] <= LOW_LEVEL else 0)
    prev_v, prev_t, has_cross, cross_t = v[0], t[0], False, 0.0
    edges = []                                      # (cross_time, confirm_index, cross_index)
    cross_i = None
    for i in range(1, len(v)):
        if (prev_v < MID_LEVEL) != (v[i] < MID_LEVEL):
            cross_t = prev_t + (MID_LEVEL - prev_v) / (v[i] - prev_v) * (t[i] - prev_t)
            has_cross, cross_i = True, i
        prev_v, prev_t = v[i], t[i]
        if v[i] >= HIGH_LEVEL:
            new = 1
        elif v[i] <= LOW_LEVEL:
            new = -1
        else:
            continue
        if state != 0 and new != state and has_cross and new == 1:   # EDGE_MODE = rising
            edges.append((cross_t, i, cross_i))
        state, has_cross = new, False
    return edges

(eA,) = detect(A, t)
(eB,) = detect(B, t)
tA, iA_conf, _ = eA
tB, iB_conf, iB_cross = eB
delta = tB - tA

# block boundary: between B's 0 V crossing and its confirmation (edge spans two blocks)
assert iB_conf > iB_cross
t_block = t[iB_cross]            # last sample of block k = sample just after the crossing
boundary = t_block + TS / 2

us = 1e6
# --- plot ---
BG, FG, GRID = "#000000", "#d9d9d9", "#3a3a3a"
CA, CB = "#f26a21", "#3fb8af"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, ax = plt.subplots(figsize=(10, 5), dpi=200)
fig.patch.set_facecolor(BG); ax.set_facecolor(BG)

ax.axvspan(t[0] * us - 5, boundary * us, color="#ffffff", alpha=0.06, lw=0)
ax.axvline(boundary * us, color="#8a8a8a", lw=1, ls=(0, (6, 4)))
ax.text((t[0] * us - 5 + boundary * us) / 2, 6.15, "block k", ha="center", color=FG)
ax.text((boundary * us + t[-1] * us + 5) / 2, 6.15, "block k+1", ha="center", color=FG)

for lvl, name in [(HIGH_LEVEL, "HIGH_LEVEL  +2.5 V"), (MID_LEVEL, "MID_LEVEL  0 V"), (LOW_LEVEL, "LOW_LEVEL  −2.5 V")]:
    ax.axhline(lvl, color="#9a9a9a", lw=0.9 if lvl == 0 else 0.7, ls="--" if lvl == 0 else ":")
    ax.text(t[-1] * us + 3, lvl + 0.18, name, ha="right", va="bottom", color="#a8a8a8", fontsize=9.5)

ax.plot(t * us, A, "-o", color=CA, ms=4.5, lw=1.4, label="signal A (device A AI)")
ax.plot(t * us, B, "-o", color=CB, ms=4.5, lw=1.4, label="signal B (device B AI)")

# interpolated crossings and confirmation samples
for tc, iconf, c in [(tA, iA_conf, CA), (tB, iB_conf, CB)]:
    ax.plot([tc * us], [0], marker="x", color="white", ms=8, mew=1.8, zorder=5)
    ax.plot([tc * us, tc * us], [-6.05, 0], color=c, lw=0.9, ls=":")
    ax.plot(t[iconf] * us, (A if c == CA else B)[iconf], "o", mfc="none", mec="white", ms=11, mew=1.3, zorder=5)

ax.annotate("edge confirmed\n(first sample ≥ +2.5 V)", xy=(t[iB_conf] * us + 1.5, B[iB_conf] - 0.3),
            xytext=(t[iB_conf] * us + 14, 1.3), color=FG, fontsize=9.5,
            arrowprops=dict(arrowstyle="-", color="#9a9a9a", lw=0.8))
ax.annotate("edge time = 0 V crossing,\nlinear interpolation", xy=(tB * us + 0.8, -0.15),
            xytext=(tB * us + 14, -1.7), color=FG, fontsize=9.5,
            arrowprops=dict(arrowstyle="-", color="#9a9a9a", lw=0.8))

ax.annotate("", xy=(tB * us, -6.05), xytext=(tA * us, -6.05),
            arrowprops=dict(arrowstyle="<->", color="white", lw=1.1, shrinkA=0, shrinkB=0))
ax.text((tA + tB) / 2 * us, -6.3, f"Δt = t$_B$ − t$_A$ = {delta*us:.1f} µs", ha="center", va="top", color="white", fontsize=10.5)
ax.text(tA * us - 1.5, 0.3, "t$_A$", ha="right", va="bottom", color=CA, fontsize=11)
ax.text(tB * us - 1.5, 0.3, "t$_B$", ha="right", va="bottom", color=CB, fontsize=11)

ax.set_xlim(t[0] * us - 5, t[-1] * us + 5)
ax.set_ylim(-7.3, 6.8)
ax.set_xlabel("time [µs]   (sample period 10 µs @ 100 kHz)", color=FG)
ax.set_ylabel("voltage [V]", color=FG)
ax.set_yticks([-5, -2.5, 0, 2.5, 5])
ax.tick_params(colors=FG)
for s in ax.spines.values():
    s.set_color("#5a5a5a")
ax.grid(True, color=GRID, lw=0.5)
leg = ax.legend(loc="upper left", frameon=False, labelcolor=FG, fontsize=9.5, bbox_to_anchor=(0.0, 0.93))
fig.tight_layout()
fig.savefig("/home/claude/delta_t_edge_detection.png", facecolor=BG)
print(f"tA={tA*us:.2f} us  tB={tB*us:.2f} us  delta={delta*us:.2f} us  true={dt_true*us:.2f} us")
print("A confirm at", t[iA_conf]*us, "B cross idx", iB_cross, "confirm idx", iB_conf, "boundary", boundary*us)