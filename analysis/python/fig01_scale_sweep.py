#!/usr/bin/env python3
"""Fig 01: IO_SCALE sweep — adoption and unemployment vs kappa + timeseries.

Produces: fig01_scale_sweep.png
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
TS_KAPPAS = [0.0, 0.30, 0.50, 0.80, 0.90, 1.00]
TS_COLORS = {0.0: "#1f77b4", 0.30: "#2ca02c", 0.50: "#ff7f0e",
             0.80: "#9467bd", 0.90: "#d62728", 1.00: "#8c564b"}

def main():
    fig, axes = plt.subplots(2, 4, figsize=(20, 8))

    for col_pair, bdp in enumerate([500, 2000]):
        col_term = col_pair * 2      # terminal panel column
        col_ts = col_pair * 2 + 1    # timeseries panel column

        # --- Terminal panels (existing) ---
        data = load_c2(bdp)
        scales = sorted(data.keys())
        adopt_mean = [data[s]["TotalAdoption"].mean() * 100 for s in scales]
        adopt_std = [data[s]["TotalAdoption"].std() * 100 for s in scales]
        unemp_mean = [data[s]["Unemployment"].mean() * 100 for s in scales]
        unemp_std = [data[s]["Unemployment"].std() * 100 for s in scales]

        ax_a = axes[0, col_term]
        ax_a.errorbar(scales, adopt_mean, yerr=adopt_std, fmt="o-",
                       color="#1f77b4", capsize=3, markersize=4)
        ax_a.axvspan(0.75, 0.90, alpha=0.15, color="green",
                      label=r"Empirical range")
        ax_a.axvline(0.93, ls="--", color="red", alpha=0.7,
                      label=r"$\kappa_c \approx 0.93$")
        ax_a.set_ylabel("Adoption (%)")
        ax_a.set_title(f"Terminal (BDP = {bdp} PLN)")
        ax_a.legend(fontsize=7)

        ax_u = axes[1, col_term]
        ax_u.errorbar(scales, unemp_mean, yerr=unemp_std, fmt="s-",
                       color="#d62728", capsize=3, markersize=4)
        ax_u.axvspan(0.75, 0.90, alpha=0.15, color="green")
        ax_u.axvline(0.93, ls="--", color="red", alpha=0.7)
        ax_u.set_xlabel(r"I-O pass-through $\kappa$")
        ax_u.set_ylabel("Unemployment (%)")

        # --- Timeseries panels ---
        ts_data = load_c2_timeseries(bdp)

        ax_at = axes[0, col_ts]
        ax_ut = axes[1, col_ts]

        for kappa in TS_KAPPAS:
            if kappa not in ts_data:
                continue
            df = ts_data[kappa]
            months = df["Month"].values
            color = TS_COLORS[kappa]
            label = rf"$\kappa={kappa:.2f}$"

            ax_at.plot(months, df["TotalAdoption_mean"].values * 100,
                       color=color, label=label)
            ax_at.fill_between(months,
                               df["TotalAdoption_p05"].values * 100,
                               df["TotalAdoption_p95"].values * 100,
                               alpha=0.15, color=color)

            ax_ut.plot(months, df["Unemployment_mean"].values * 100,
                       color=color, label=label)
            ax_ut.fill_between(months,
                               df["Unemployment_p05"].values * 100,
                               df["Unemployment_p95"].values * 100,
                               alpha=0.15, color=color)

        for ax in [ax_at, ax_ut]:
            ax.axvline(30, ls=":", color="gray", alpha=0.5, label="AI shock (M30)")
            ax.set_xlabel("Month")

        ax_at.set_ylabel("Adoption (%)")
        ax_at.set_title(f"Time Evolution (BDP = {bdp} PLN)")
        ax_at.legend(fontsize=6, ncol=2)

        ax_ut.set_ylabel("Unemployment (%)")
        ax_ut.legend(fontsize=6, ncol=2)

    fig.suptitle(r"I-O Scale Sweep: Phase Transition at $\kappa_c \approx 0.93$",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig01_scale_sweep.png")
    plt.close()
    print("Saved fig01_scale_sweep.png")

if __name__ == "__main__":
    main()
