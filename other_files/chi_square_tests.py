"""
================================================================================
CSE 413: Simulation and Modeling
Chi-Square Goodness-of-Fit Test Module for Ramadan Food Price Surges
Strictly following the Course Reference Implementation ('T_Day_6.ipynb')
================================================================================

This module performs distribution fitting and Chi-Square Goodness-of-Fit tests
for Ramadan price surges in Bangladesh staple food markets:
  1. Rice (coarse)
  2. Lentils (masur)
  3. Palm Oil
  4. Wheat Flour (atta)
  5. Pooled Surges (all staples combined)

The analysis implements the project 8-step methodology from 'T_Day_6.ipynb':
  - Step 1: Observed data (frequencies in each category/bin)
  - Step 2: Expected frequencies (based on hypothesized distribution):
            total = np.sum(observed)
            expected = np.full_like(observed, total / len(observed))
  - Step 3: Chi-square statistic calculation:
            chi_square_stat = np.sum(((observed - expected) ** 2) / expected)
  - Step 4: Degrees of freedom:
            df = len(observed) - 1
  - Step 5: Calculate p-value and critical value (alpha = 0.05):
            critical_value = stats.chi2.ppf(1 - alpha, df)
            p_value = 1 - stats.chi2.cdf(chi_square_stat, df)
  - Step 6: Display the results
  - Step 7: Conclusion based on chi_square_stat vs critical_value
  - Step 8: Plotting observed vs expected frequencies
================================================================================
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt

# Ensure src/ is accessible if available
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
SRC_PATH = WORKSPACE_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

try:
    import ramadan_surge as rs
except ImportError:
    rs = None


# ------------------------------------------------------------------------------

# ------------------------------------------------------------------------------

def chi_square_goodness_of_fit(
    observed: np.ndarray | list[float],
    expected: np.ndarray | list[float] | None = None,
    alpha: float = 0.05,
    title: str = "Observed vs Expected Frequencies",
    save_path: str | Path | None = None,
    show_plot: bool = False,
    category_labels: list[str] | None = None
) -> dict:
    """
    Executes the Chi-Square Goodness-of-Fit test strictly following T_Day_6.ipynb.

    Parameters:
    -----------
    observed : array-like
        Frequencies observed in each category/bin.
    expected : array-like, optional
        Frequencies expected in each category/bin. If None, assumes a uniform
        expected frequency: total / len(observed).
    alpha : float, default 0.05
        Significance level.
    title : str
        Plot title for the bar chart.
    save_path : str or Path, optional
        Filepath to save the generated bar plot.
    show_plot : bool, default False
        Whether to display the plot interactively.
    category_labels : list of str, optional
        Custom names for the categories.

    Returns:
    --------
    dict containing chi_square_stat, df, critical_value, p_value, decision, and frequencies.
    """
    # --------------------------------------------------------------------------
    # Step 1: Observed data (frequencies in each category)
    # --------------------------------------------------------------------------
    observed = np.asarray(observed, dtype=float)

    # --------------------------------------------------------------------------
    # Step 2: Expected frequencies (assuming uniform or specified distribution)
    # --------------------------------------------------------------------------
    total = np.sum(observed)
    if expected is None:
        expected = np.full_like(observed, total / len(observed), dtype=float)
    else:
        expected = np.asarray(expected, dtype=float)

    # --------------------------------------------------------------------------
    # Step 3: Chi-square statistic calculation
    # --------------------------------------------------------------------------
    chi_square_stat = float(np.sum(((observed - expected) ** 2) / expected))

    # --------------------------------------------------------------------------
    # Step 4: Degrees of freedom
    # --------------------------------------------------------------------------
    df = len(observed) - 1

    # --------------------------------------------------------------------------
    # Step 5: Calculate the p-value and critical value
    # --------------------------------------------------------------------------
    critical_value = float(stats.chi2.ppf(1 - alpha, df))  # Critical value
    p_value = float(1 - stats.chi2.cdf(chi_square_stat, df))  # p-value

    # --------------------------------------------------------------------------
    # Step 6: Display the results
    # --------------------------------------------------------------------------
    print(f"Chi-square statistic: {chi_square_stat:.2f}")
    print(f"Degrees of freedom: {df}")
    print(f"Critical value ({alpha} significance level): {critical_value:.2f}")
    print(f"P-value: {p_value:.4f}")

    # --------------------------------------------------------------------------
    # Step 7: Conclusion
    # --------------------------------------------------------------------------
    if chi_square_stat > critical_value:
        conclusion = "Reject the null hypothesis. Observed data does not match expected distribution."
        decision = "Reject H0"
    else:
        conclusion = "Fail to reject the null hypothesis. Observed data matches the expected distribution."
        decision = "Fail to reject H0"
    print(conclusion)

    # --------------------------------------------------------------------------
    # Step 8: Plotting observed vs expected frequencies
    # --------------------------------------------------------------------------
    plt.figure(figsize=(7, 4.5))
    x_indices = np.arange(1, len(observed) + 1)
    plt.bar(x_indices, observed, width=0.4, label='Observed', alpha=0.7, color='tab:blue', edgecolor='black')
    plt.bar(x_indices + 0.4, expected, width=0.4, label='Expected', alpha=0.7, color='tab:orange', edgecolor='black')
    
    if category_labels and len(category_labels) == len(observed):
        plt.xticks(x_indices + 0.2, category_labels)
    else:
        plt.xticks(x_indices + 0.2, [f"Cat {i}" for i in x_indices])

    plt.xlabel('Categories')
    plt.ylabel('Frequencies')
    plt.title(title)
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()

    if save_path:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=300)
        print(f"Plot saved to: {save_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()

    return {
        "observed": observed,
        "expected": expected,
        "chi_square_stat": chi_square_stat,
        "df": df,
        "critical_value": critical_value,
        "p_value": p_value,
        "decision": decision,
        "conclusion": conclusion,
    }


# ------------------------------------------------------------------------------
# Data Loading and Ramadan Surge Computation
# ------------------------------------------------------------------------------

def load_data_and_compute_surges() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Loads monthly clean prices and computes Ramadan surges using the verified
    calendar and surge methodology.
    """
    data_path = WORKSPACE_ROOT / "data" / "clean" / "prices_monthly.csv"
    if not data_path.exists():
        raise FileNotFoundError(f"Clean price dataset not found at: {data_path}")

    df = pd.read_csv(data_path, parse_dates=["date"])
    nat = df[df["series"] == "National"].pivot(index="date", columns="commodity", values="price_bdt")

    if rs is not None:
        cal = rs.ramadan_calendar(nat.index.min().year, nat.index.max().year + 1)
        cal_nat = cal[(cal["baseline_m1"] >= nat.index.min()) & (cal["flag_month"] <= nat.index.max())].reset_index(drop=True)
        surge_nat = rs.surge_table(nat, cal_nat).assign(series="National")
    else:
        extracted_path = WORKSPACE_ROOT / "data" / "ramadan_surges_extracted.csv"
        if extracted_path.exists():
            surge_df = pd.read_csv(extracted_path)
            surge_nat = surge_df[surge_df["series"] == "National"].copy()
            if surge_nat.empty:
                surge_nat = surge_df.copy()
        else:
            raise RuntimeError("ramadan_surge module or extracted CSV required.")

    return nat, surge_nat


# ------------------------------------------------------------------------------
# Surge Discretization Helpers for Hypothesized Distributions
# ------------------------------------------------------------------------------

def bin_surges_normal(surges: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """
    Discretizes continuous surge values into k equal-probability bins under
    a fitted Normal distribution N(mu, sigma).
    Expected counts per bin are exactly N / k.
    """
    n = len(surges)
    mu, sigma = float(np.mean(surges)), float(np.std(surges, ddof=0))
    # Quantiles dividing the normal distribution into k equal probability bins
    prob_edges = np.linspace(0, 1, k + 1)
    norm_edges = stats.norm.ppf(prob_edges, loc=mu, scale=sigma)
    
    # Histogram edges: extend outer boundaries to -inf and +inf
    hist_edges = np.r_[-np.inf, norm_edges[1:-1], np.inf]
    observed, _ = np.histogram(surges, bins=hist_edges)
    expected = np.full(k, n / k, dtype=float)

    labels = [f"Bin {i+1}\n(P={1/k:.2f})" for i in range(k)]
    return observed, expected, labels


def bin_surges_uniform(surges: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """
    Discretizes continuous surge values into k equal-width bins spanning the data range.
    Under a uniform distribution hypothesis, expected counts are N / k.
    """
    n = len(surges)
    observed, bin_edges = np.histogram(surges, bins=k)
    expected = np.full(k, n / k, dtype=float)
    labels = [f"[{bin_edges[i]:.2f}, {bin_edges[i+1]:.2f}]" for i in range(k)]
    return observed, expected, labels


# ------------------------------------------------------------------------------
# Main Test Runner
# ------------------------------------------------------------------------------

def run_all_chi_square_tests(save_figures: bool = True, show_plots: bool = False) -> pd.DataFrame:
    """
    Runs the Chi-Square Goodness-of-Fit test for each staple commodity and
    pooled surges, testing both Normal and Uniform hypothesized distributions.
    """
    print("=" * 80)
    print("CSE 413: Ramadan Food Price Surge Chi-Square Goodness-of-Fit Tests")
    print("=" * 80)

    nat_prices, surge_nat = load_data_and_compute_surges()
    commodities = ["rice", "lentils", "palm_oil", "wheat_flour"]
    commodity_names = {
        "rice": "Rice (Coarse)",
        "lentils": "Lentils (Masur)",
        "palm_oil": "Palm Oil",
        "wheat_flour": "Wheat Flour (Atta)",
    }

    fig_dir = WORKSPACE_ROOT / "outputs" / "figures"
    if save_figures:
        fig_dir.mkdir(parents=True, exist_ok=True)

    summary_records = []

    # --------------------------------------------------------------------------
    # 1. Hypothesized Normal Distribution Tests
    # --------------------------------------------------------------------------
    print("\n" + "#" * 80)
    print("PART A: HYPOTHESIZED NORMAL DISTRIBUTION (EQUAL-PROBABILITY BINS)")
    print("#" * 80)

    for c in commodities:
        c_label = commodity_names[c]
        print(f"\n------------------------------------------------------------")
        print(f"Commodity: {c_label} ({c}) - Normal Fit Test")
        print(f"------------------------------------------------------------")

        x = surge_nat.loc[surge_nat["commodity"] == c, "surge"].to_numpy()
        k = 4  # 20 observations / 4 bins = 5 expected per bin (Cochran rule)
        obs, exp, labels = bin_surges_normal(x, k=k)

        fig_path = fig_dir / f"chi2_normal_{c}.png" if save_figures else None
        res = chi_square_goodness_of_fit(
            observed=obs,
            expected=exp,
            alpha=0.05,
            title=f"Chi-Square Test (Normal Fit): {c_label}\nObserved vs Expected (df={len(obs)-1})",
            save_path=fig_path,
            show_plot=show_plots,
            category_labels=labels
        )

        summary_records.append({
            "Commodity / Sample": c_label,
            "Distribution": "Normal",
            "N": len(x),
            "Bins (k)": k,
            "Chi2 Stat": round(res["chi_square_stat"], 2),
            "DF": res["df"],
            "Critical Value (0.05)": round(res["critical_value"], 2),
            "P-Value": round(res["p_value"], 4),
            "Decision": res["decision"]
        })

    # Pooled surges against Normal
    print(f"\n------------------------------------------------------------")
    print(f"Commodity: Pooled Surges (All 4 Staples Combined) - Normal Fit Test")
    print(f"------------------------------------------------------------")
    x_pooled = surge_nat["surge"].to_numpy()
    k_pooled = 8  # 80 observations / 8 bins = 10 expected per bin
    obs, exp, labels = bin_surges_normal(x_pooled, k=k_pooled)

    fig_path = fig_dir / "chi2_normal_pooled.png" if save_figures else None
    res = chi_square_goodness_of_fit(
        observed=obs,
        expected=exp,
        alpha=0.05,
        title=f"Chi-Square Test (Normal Fit): Pooled Surges\nObserved vs Expected (df={len(obs)-1})",
        save_path=fig_path,
        show_plot=show_plots,
        category_labels=labels
    )

    summary_records.append({
        "Commodity / Sample": "Pooled Surges",
        "Distribution": "Normal",
        "N": len(x_pooled),
        "Bins (k)": k_pooled,
        "Chi2 Stat": round(res["chi_square_stat"], 2),
        "DF": res["df"],
        "Critical Value (0.05)": round(res["critical_value"], 2),
        "P-Value": round(res["p_value"], 4),
        "Decision": res["decision"]
    })

    # --------------------------------------------------------------------------
    # 2. Hypothesized Uniform Distribution Tests
    # --------------------------------------------------------------------------
    print("\n" + "#" * 80)
    print("PART B: HYPOTHESIZED UNIFORM DISTRIBUTION (EQUAL-WIDTH BINS)")
    print("#" * 80)

    for c in commodities:
        c_label = commodity_names[c]
        print(f"\n------------------------------------------------------------")
        print(f"Commodity: {c_label} ({c}) - Uniform Fit Test")
        print(f"------------------------------------------------------------")

        x = surge_nat.loc[surge_nat["commodity"] == c, "surge"].to_numpy()
        k = 4
        obs, exp, labels = bin_surges_uniform(x, k=k)

        fig_path = fig_dir / f"chi2_uniform_{c}.png" if save_figures else None
        res = chi_square_goodness_of_fit(
            observed=obs,
            expected=exp,
            alpha=0.05,
            title=f"Chi-Square Test (Uniform Fit): {c_label}\nObserved vs Expected (df={len(obs)-1})",
            save_path=fig_path,
            show_plot=show_plots,
            category_labels=labels
        )

        summary_records.append({
            "Commodity / Sample": c_label,
            "Distribution": "Uniform",
            "N": len(x),
            "Bins (k)": k,
            "Chi2 Stat": round(res["chi_square_stat"], 2),
            "DF": res["df"],
            "Critical Value (0.05)": round(res["critical_value"], 2),
            "P-Value": round(res["p_value"], 4),
            "Decision": res["decision"]
        })

    # Pooled surges against Uniform
    print(f"\n------------------------------------------------------------")
    print(f"Commodity: Pooled Surges (All 4 Staples Combined) - Uniform Fit Test")
    print(f"------------------------------------------------------------")
    obs, exp, labels = bin_surges_uniform(x_pooled, k=k_pooled)

    fig_path = fig_dir / "chi2_uniform_pooled.png" if save_figures else None
    res = chi_square_goodness_of_fit(
        observed=obs,
        expected=exp,
        alpha=0.05,
        title=f"Chi-Square Test (Uniform Fit): Pooled Surges\nObserved vs Expected (df={len(obs)-1})",
        save_path=fig_path,
        show_plot=show_plots,
        category_labels=labels
    )

    summary_records.append({
        "Commodity / Sample": "Pooled Surges",
        "Distribution": "Uniform",
        "N": len(x_pooled),
        "Bins (k)": k_pooled,
        "Chi2 Stat": round(res["chi_square_stat"], 2),
        "DF": res["df"],
        "Critical Value (0.05)": round(res["critical_value"], 2),
        "P-Value": round(res["p_value"], 4),
        "Decision": res["decision"]
    })

    # --------------------------------------------------------------------------
    # Master Summary Table
    # --------------------------------------------------------------------------
    summary_df = pd.DataFrame(summary_records)
    print("\n" + "=" * 80)
    print("MASTER SUMMARY: CHI-SQUARE GOODNESS-OF-FIT RESULTS")
    print("=" * 80)
    print(summary_df.to_string(index=False))
    print("=" * 80)

    # Save summary table as CSV for reference
    summary_csv_path = WORKSPACE_ROOT / "outputs" / "chi_square_summary.csv"
    summary_df.to_csv(summary_csv_path, index=False)
    print(f"Summary table saved to: {summary_csv_path}")

    return summary_df


if __name__ == "__main__":
    run_all_chi_square_tests(save_figures=True, show_plots=False)
