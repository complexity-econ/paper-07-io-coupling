#!/usr/bin/env python3
"""Fig 02: I-O flows vs kappa — shows collapse at cascade threshold + timeseries.

Produces: fig02_io_flows.png
Source: Campaign 2 (c2_scale_sweep)
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (RESULTS_DIR, FIGURES_DIR, IO_SCALES, read_terminal,
                    load_c2_timeseries, _c2_scale_safe)

def load_c2(bdp):
    data = {}
    for scale in IO_SCALES:
        scale_safe = _c2_scale_safe(scale)
        fname = f"c2_s{scale_safe}_bdp{bdp}_terminal.csv"
        fpath = RESULTS_DIR / "c2_scale_sweep" / fname
        if fpath.exists():
            data[scale] = read_terminal(fpath)
    return data

# Kappa values for timeseries traces
TS_KAPPAS = [0.10, 0.50, 0.80, 0.90, 1.00]
TS_COLORS = {0.10: "#1f77b4", 0.50: "#2ca02c", 0.80: "#9467bd",
             0.90: "#ff7f0e", 1.00: "#d62728"}

def main():
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(16, 6))

    # --- Left: existing terminal plot ---
    for bdp, color, marker in [(500, "#1f77b4", "o"), (2000, "#d62728", "s")]:
        data = load_c2(bdp)
        scales = sorted(data.keys())
        flows = [data[s]["IoFlows"].mean() / 1e6 for s in scales]
        ax_left.plot(scales, flows, f"{marker}-", color=color, markersize=5,
                label=f"BDP = {bdp} PLN")

    ax_left.axvspan(0.75, 0.90, alpha=0.12, color="green", label="Empirical range")
    ax_left.axvline(0.93, ls="--", color="red", alpha=0.7,
               label=r"$\kappa_c \approx 0.93$")
    ax_left.set_xlabel(r"I-O pass-through $\kappa$")
    ax_left.set_ylabel("Total I-O Flows (million PLN)")
    ax_left.set_title("Terminal I-O Flows vs. Coupling Strength")
    ax_left.legend(fontsize=9)

    # --- Right: timeseries for BDP=2000 ---
    ts_data = load_c2_timeseries(2000)

    for kappa in TS_KAPPAS:
        if kappa not in ts_data:
            continue
        df = ts_data[kappa]
        months = df["Month"].values
        color = TS_COLORS[kappa]
        label = rf"$\kappa={kappa:.2f}$"

        ax_right.plot(months, df["IoFlows_mean"].values / 1e6,
                      color=color, label=label)
        ax_right.fill_between(months,
                              df["IoFlows_p05"].values / 1e6,
                              df["IoFlows_p95"].values / 1e6,
                              alpha=0.15, color=color)

    ax_right.axvline(30, ls=":", color="gray", alpha=0.5, label="AI shock (M30)")
    ax_right.set_xlabel("Month")
    ax_right.set_ylabel("Total I-O Flows (million PLN)")
    ax_right.set_title("Time Evolution (BDP = 2000 PLN)")
    ax_right.legend(fontsize=9)

    fig.suptitle("I-O Flow Volume vs. Coupling Strength",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig02_io_flows.png")
    plt.close()
    print("Saved fig02_io_flows.png")

if __name__ == "__main__":
    main()
