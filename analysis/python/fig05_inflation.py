#!/usr/bin/env python3
"""Fig 05: Inflation vs BDP for 4 I-O variants + timeseries.

Produces: fig05_inflation.png
Source: Campaign 3 (c3_bdp_phase)
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (RESULTS_DIR, FIGURES_DIR, BDP_LEVELS,
                    IO_VARIANTS, VARIANT_COLORS, load_c3_bdp_phase,
                    load_c3_timeseries)

# BDP values for timeseries traces
TS_BDPS = [0, 500, 2000, 5000]
TS_COLORS = {0: "#1f77b4", 500: "#2ca02c", 2000: "#ff7f0e", 5000: "#d62728"}

def main():
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(20, 7))

    # --- Left: existing terminal plot ---
    for variant_key in ["noio", "io_050", "io_075", "io_090"]:
        info = IO_VARIANTS[variant_key]
        data = load_c3_bdp_phase(variant_key)
        if not data:
            continue
        bdps = sorted(data.keys())
        means = [data[b]["Inflation"].mean() * 100 for b in bdps]
        stds = [data[b]["Inflation"].std() * 100 for b in bdps]
        color = VARIANT_COLORS[variant_key]

        ax_left.plot(bdps, means, "o-", color=color, markersize=3,
                label=info["label"])
        ax_left.fill_between(bdps,
                         [m - s for m, s in zip(means, stds)],
                         [m + s for m, s in zip(means, stds)],
                         alpha=0.15, color=color)

    ax_left.axhline(0, ls=":", color="gray", alpha=0.5)
    ax_left.set_xlabel("BDP (PLN)")
    ax_left.set_ylabel("Inflation (%)")
    ax_left.set_title("Terminal Inflation across I-O Variants")
    ax_left.legend(fontsize=10)
    ax_left.set_xlim(-100, 5100)

    # --- Right: timeseries for noio variant ---
    ts_data = load_c3_timeseries("noio")

    for bdp in TS_BDPS:
        if bdp not in ts_data:
            continue
        df = ts_data[bdp]
        months = df["Month"].values
        color = TS_COLORS[bdp]
        label = f"BDP = {bdp} PLN"

        ax_right.plot(months, df["Inflation_mean"].values * 100,
                      color=color, label=label)
        ax_right.fill_between(months,
                              df["Inflation_p05"].values * 100,
                              df["Inflation_p95"].values * 100,
                              alpha=0.15, color=color)

    ax_right.axvline(30, ls=":", color="gray", alpha=0.5, label="AI shock (M30)")
    ax_right.axhline(0, ls=":", color="gray", alpha=0.5)
    ax_right.set_xlabel("Month")
    ax_right.set_ylabel("Inflation (%)")
    ax_right.set_title("Time Evolution (No I-O baseline)")
    ax_right.legend(fontsize=10)

    fig.suptitle("Inflation Phase Diagram across I-O Variants",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig05_inflation.png")
    plt.close()
    print("Saved fig05_inflation.png")

if __name__ == "__main__":
    main()
