"""Shared configuration for Paper-07 analysis scripts."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parents[2]
RESULTS_DIR = BASE_DIR / "simulations" / "results"
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# --- Matplotlib defaults ---
plt.rcParams.update({
    "figure.dpi": 200,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
})

# --- Sweep grids ---
BDP_LEVELS = list(range(0, 5001, 250))  # 21 levels: 0, 250, ..., 5000
IO_SCALES = [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]

# --- I-O variants for C3 ---
IO_VARIANTS = {
    "noio":   {"scale": None, "label": "No I-O (baseline)", "env": {}},
    "io_050": {"scale": 0.50, "label": r"I-O $\kappa=0.50$", "env": {"IO_MODE": "enabled", "IO_SCALE": "0.50"}},
    "io_075": {"scale": 0.75, "label": r"I-O $\kappa=0.75$", "env": {"IO_MODE": "enabled", "IO_SCALE": "0.75"}},
    "io_090": {"scale": 0.90, "label": r"I-O $\kappa=0.90$", "env": {"IO_MODE": "enabled", "IO_SCALE": "0.90"}},
}

# --- Colors ---
VARIANT_COLORS = {
    "noio":   "#1f77b4",  # blue
    "io_050": "#2ca02c",  # green
    "io_075": "#ff7f0e",  # orange
    "io_090": "#d62728",  # red
}

SECTOR_NAMES = ["BPO/SSC", "Manufacturing", "Retail/Services",
                "Healthcare", "Public", "Agriculture"]
SECTOR_SIGMAS = [50.0, 10.0, 5.0, 2.0, 1.0, 3.0]

# --- I-O matrix (GUS 2015/2019 calibration) ---
IO_MATRIX = [
    [0.05, 0.03, 0.04, 0.02, 0.03, 0.01],  # BPO
    [0.04, 0.35, 0.12, 0.15, 0.05, 0.18],  # Mfg
    [0.15, 0.10, 0.12, 0.08, 0.07, 0.08],  # Retail
    [0.01, 0.00, 0.01, 0.05, 0.02, 0.01],  # Healthcare
    [0.01, 0.01, 0.01, 0.01, 0.03, 0.01],  # Public
    [0.00, 0.08, 0.05, 0.01, 0.01, 0.12],  # Agriculture
]

# --- CSV helper ---
def read_terminal(path):
    """Read a terminal CSV (European format: semicolon sep, comma decimals)."""
    return pd.read_csv(path, sep=";", decimal=",")


def read_timeseries(path):
    """Read a timeseries CSV (European format)."""
    return pd.read_csv(path, sep=";", decimal=",")


def load_c1_validation(mode, bdp_levels=None):
    """Load C1 validation results. mode: 'noio' or 'io'. Returns dict: bdp -> DataFrame."""
    if bdp_levels is None:
        bdp_levels = [0, 500, 1000, 2000, 3000]
    data = {}
    for bdp in bdp_levels:
        fname = f"c1_{mode}_bdp{bdp}_terminal.csv"
        fpath = RESULTS_DIR / "c1_validation" / mode / fname
        if fpath.exists():
            data[bdp] = read_terminal(fpath)
    return data


def load_c2_scale_sweep(bdp):
    """Load C2 scale sweep for a given BDP. Returns dict: scale -> DataFrame."""
    data = {}
    for scale in IO_SCALES:
        scale_safe = _c2_scale_safe(scale)
        fname = f"c2_s{scale_safe}_bdp{bdp}_terminal.csv"
        fpath = RESULTS_DIR / "c2_scale_sweep" / fname
        if fpath.exists():
            data[scale] = read_terminal(fpath)
    return data


def load_c3_bdp_phase(variant):
    """Load C3 BDP phase for a given variant. Returns dict: bdp -> DataFrame."""
    # Filename uses variant without underscore (io050), dir uses with (io_050)
    fname_variant = variant.replace("_", "")
    data = {}
    for bdp in BDP_LEVELS:
        fname = f"c3_{fname_variant}_bdp{bdp}_terminal.csv"
        fpath = RESULTS_DIR / "c3_bdp_phase" / variant / fname
        if fpath.exists():
            data[bdp] = read_terminal(fpath)
    return data


def adoption_curve(sweep_data):
    """From a bdp->DataFrame sweep, compute mean and std of TotalAdoption at each BDP."""
    bdps, means, stds = [], [], []
    for bdp in sorted(sweep_data.keys()):
        df = sweep_data[bdp]
        bdps.append(bdp)
        means.append(df["TotalAdoption"].mean())
        stds.append(df["TotalAdoption"].std())
    return bdps, means, stds


def find_critical_bdp(bdps, stds):
    """Find BDP_c = argmax(std(adoption)) -- variance peak proxy for critical point."""
    if not stds:
        return None
    idx = max(range(len(stds)), key=lambda i: stds[i])
    return bdps[idx]


def _c2_scale_safe(scale):
    """Convert scale float to filename-safe string matching bash naming convention."""
    if scale == 0.0:
        return "0_0"
    return f"{scale:.2f}".replace(".", "_")


def load_c2_timeseries(bdp):
    """Load C2 scale sweep timeseries. Returns dict: scale -> DataFrame."""
    data = {}
    for scale in IO_SCALES:
        scale_safe = _c2_scale_safe(scale)
        fname = f"c2_s{scale_safe}_bdp{bdp}_timeseries.csv"
        fpath = RESULTS_DIR / "c2_scale_sweep" / fname
        if fpath.exists():
            data[scale] = read_timeseries(fpath)
    return data


def load_c3_timeseries(variant):
    """Load C3 BDP phase timeseries. Returns dict: bdp -> DataFrame."""
    fname_variant = variant.replace("_", "")
    data = {}
    for bdp in BDP_LEVELS:
        fname = f"c3_{fname_variant}_bdp{bdp}_timeseries.csv"
        fpath = RESULTS_DIR / "c3_bdp_phase" / variant / fname
        if fpath.exists():
            data[bdp] = read_timeseries(fpath)
    return data


def load_c4_timeseries():
    """Load C4 sectoral timeseries. Returns dict: bdp -> DataFrame."""
    bdp_levels = [0, 500, 1000, 2000, 3000]
    data = {}
    for bdp in bdp_levels:
        fname = f"c4_io085_bdp{bdp}_timeseries.csv"
        fpath = RESULTS_DIR / "c4_sectoral" / fname
        if fpath.exists():
            data[bdp] = read_timeseries(fpath)
    return data
