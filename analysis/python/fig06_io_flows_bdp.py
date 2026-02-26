#!/usr/bin/env python3
"""Fig 06: I-O flows vs BDP at kappa=0.85 + timeseries.

Produces: fig06_io_flows_bdp.png
Source: Campaign 4 (c4_sectoral)
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import RESULTS_DIR, FIGURES_DIR, read_terminal, load_c4_timeseries

# BDP values for timeseries traces
TS_BDPS = [0, 500, 1000, 2000, 3000]
TS_COLORS = {0: "#1f77b4", 500: "#2ca02c", 1000: "#ff7f0e",
             2000: "#d62728", 3000: "#9467bd"}

def main():
    bdp_levels = [0, 500, 1000, 2000, 3000]
    flows_mean = []
    flows_std = []

    for bdp in bdp_levels:
        fname = f"c4_io085_bdp{bdp}_terminal.csv"
        fpath = RESULTS_DIR / "c4_sectoral" / fname
        if fpath.exists():
            df = read_terminal(fpath)
            flows_mean.append(df["IoFlows"].mean() / 1e6)
            flows_std.append(df["IoFlows"].std() / 1e6)
        else:
            flows_mean.append(0)
            flows_std.append(0)

    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(16, 6))

    # --- Left: existing bar chart ---
    ax_left.bar(range(len(bdp_levels)), flows_mean, yerr=flows_std,
           color="#2ca02c", alpha=0.8, capsize=5, edgecolor="black",
           linewidth=0.5)
    ax_left.set_xticks(range(len(bdp_levels)))
    ax_left.set_xticklabels([str(b) for b in bdp_levels])
    ax_left.set_xlabel("BDP (PLN)")
    ax_left.set_ylabel("Total I-O Flows (million PLN)")
    ax_left.set_title(r"Terminal Volume at $\kappa = 0.85$")

    # --- Right: timeseries ---
    ts_data = load_c4_timeseries()

    for bdp in TS_BDPS:
        if bdp not in ts_data:
            continue
        df = ts_data[bdp]
        months = df["Month"].values
        color = TS_COLORS[bdp]
        label = f"BDP = {bdp} PLN"

        ax_right.plot(months, df["IoFlows_mean"].values / 1e6,
                      color=color, label=label)
        ax_right.fill_between(months,
                              df["IoFlows_p05"].values / 1e6,
                              df["IoFlows_p95"].values / 1e6,
                              alpha=0.15, color=color)

    ax_right.axvline(30, ls=":", color="gray", alpha=0.5, label="AI shock (M30)")
    ax_right.set_xlabel("Month")
    ax_right.set_ylabel("Total I-O Flows (million PLN)")
    ax_right.set_title(r"Time Evolution at $\kappa = 0.85$")
    ax_right.legend(fontsize=9)

    fig.suptitle(r"Intermediate Market Volume at $\kappa = 0.85$",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig06_io_flows_bdp.png")
    plt.close()
    print("Saved fig06_io_flows_bdp.png")

if __name__ == "__main__":
    main()
