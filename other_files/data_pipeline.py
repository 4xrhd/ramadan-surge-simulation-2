"""
================================================================================
CSE 413: Simulation and Modeling
Project: Ramadan Food Price Surge Analysis in Bangladesh
Module: Data Extraction, Vector Analysis, and Matrix Operations Pipeline
File: Final Project/Root/data_pipeline.py
================================================================================
Strictly adhering to:
- Course Day 1: SIM_Lab_Day 1.ipynb (NumPy Vector Analysis, Mathematical Functions)
- Course Day 2: Student_Copy_SIM_Lab_Day_2(matrix_op_graph_plot_subplot).ipynb
  (Matrix Types, Linear Algebra Operations, Characteristic Polynomial, Subplots,
   Heatmap, Scatter & Line Plots)

Core Objectives:
1. Data Extraction & Preprocessing:
   - Load clean WFP food price dataset ('data/clean/prices_monthly.csv')
   - Load and log data imputation history ('data/clean/filled_cells_log.csv')
   - Target commodities: coarse rice, masur lentils, palm oil, wheat flour
   - Target series: Dhaka Division and National matched-market series
2. Vector Analysis (Day 1):
   - Vector metrics: max_value, max_index (np.argmax), min_value, min_index (np.argmin),
     vec_length (len), sorted_vec (np.sort), sum_values (np.sum), prod_values (np.prod),
     median_value (np.median), mean_value (np.mean), std_dev (np.std), log_values (np.log).
   - Mathematical element-wise functions: sin, cos, tan, exp, abs, sqrt, rem, round, floor, ceil.
3. Ramadan Surge Computation:
   - Surge formula: P(flag_month) / mean(P(baseline_m1), P(baseline_m2)) - 1
   - Flag month: calendar month containing the plurality of Ramadan days
   - Baseline months: two calendar months prior to Ramadan onset
4. Matrix Operations & Linear Algebra (Day 2):
   - Matrix construction: Commodity Price Changes & Correlation Matrices
   - Matrix properties: shape (A.shape), determinant (np.linalg.det), rank (np.linalg.matrix_rank),
     inverse (np.linalg.inv if det != 0), eigenvalues & eigenvectors (np.linalg.eig),
     characteristic polynomial (np.poly) and roots (np.roots).
   - Matrix arithmetic: addition (A + B), subtraction (A - B), dot product (np.dot(A, B)).
   - Visualizations:
     * Line graph of flattened sequences (marker='o', linestyle='-')
     * Scatter plot of price changes (plt.scatter)
     * Seaborn heatmap (sns.heatmap with annot=True, cmap='coolwarm', linewidths=0.5, linecolor='black')
     * Subplots (3-panel bar charts for Sum, Difference, Dot Product)
================================================================================
"""

from __future__ import annotations

import os
import sys
import datetime as dt
import warnings
from pathlib import Path
from typing import Dict, Tuple, Any

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure headless execution compatibility for matplotlib
import matplotlib
matplotlib.use("Agg")

# ------------------------------------------------------------------------------
# Configuration & Constants
# ------------------------------------------------------------------------------
COMMODITIES = ["rice", "lentils", "palm_oil", "wheat_flour"]
COMMODITY_LABELS = {
    "rice": "Coarse Rice (BDT/kg)",
    "lentils": "Masur Lentils (BDT/kg)",
    "palm_oil": "Palm Oil (BDT/L)",
    "wheat_flour": "Wheat Flour (BDT/kg)"
}
SERIES_NAMES = ["Dhaka", "National"]

# Setup directories
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------------------
# 1. Data Extraction & Preprocessing
# ------------------------------------------------------------------------------
def resolve_path(relative_path: str) -> Path:
    """Resolve file path relative to project root or current working directory."""
    candidates = [
        PROJECT_ROOT / relative_path,
        Path.cwd() / relative_path,
        Path(relative_path)
    ]
    for c in candidates:
        if c.exists():
            return c.resolve()
    # Default to candidate 0
    return candidates[0]


def load_clean_data(
    prices_path: str = "data/clean/prices_monthly.csv",
    log_path: str = "data/clean/filled_cells_log.csv"
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, pd.DataFrame]]:
    """
    Load clean WFP food price dataset and imputation logs.
    
    Returns:
        df_prices: Tidy long-format dataframe
        df_log: Imputation log dataframe
        wide_dict: Dictionary mapping series name ('Dhaka', 'National') to wide pivot tables
    """
    p_path = resolve_path(prices_path)
    l_path = resolve_path(log_path)
    
    if not p_path.exists():
        raise FileNotFoundError(f"Prices file not found: {p_path}")
    if not l_path.exists():
        raise FileNotFoundError(f"Log file not found: {l_path}")
        
    print("=" * 80)
    print("1. DATA EXTRACTION & PREPROCESSING")
    print("=" * 80)
    print(f"[LOAD] Clean monthly prices: {p_path}")
    print(f"[LOAD] Filled cells log:     {l_path}")
    
    df_prices = pd.read_csv(p_path)
    df_prices["date"] = pd.to_datetime(df_prices["date"])
    
    df_log = pd.read_csv(l_path)
    
    print(f"\n[INFO] Total price records loaded: {len(df_prices)}")
    print(f"[INFO] Series distribution:\n{df_prices['series'].value_counts().to_string()}")
    print(f"[INFO] Commodity distribution:\n{df_prices['commodity'].value_counts().to_string()}")
    print(f"\n[INFO] Imputation log records: {len(df_log)}")
    print(f"[INFO] Imputation breakdown by series & method:\n"
          f"{df_log.groupby(['series', 'method'])['commodity'].count().to_string()}")

    # Build wide frames (Date index, Commodity columns)
    wide_dict: Dict[str, pd.DataFrame] = {}
    for s_name in SERIES_NAMES:
        sub = df_prices[df_prices["series"] == s_name]
        pivot = sub.pivot(index="date", columns="commodity", values="price_bdt")
        pivot = pivot[COMMODITIES]  # Ensure consistent column ordering
        wide_dict[s_name] = pivot
        print(f"\n[INFO] Wide frame for '{s_name}': shape {pivot.shape}, date range: "
              f"{pivot.index.min().strftime('%Y-%m')} to {pivot.index.max().strftime('%Y-%m')}")
        
    return df_prices, df_log, wide_dict


# ------------------------------------------------------------------------------

# ------------------------------------------------------------------------------
def run_vector_analysis(series_name: str, commodity: str, price_series: pd.Series) -> Dict[str, Any]:
    """
    Implements Vector Analysis strictly following SIM_Lab_Day 1.
    Calculates:
      max_value, max_index (np.argmax), min_value, min_index (np.argmin),
      vec_length (len), sorted_vec (np.sort), sum_values (np.sum),
      prod_values (np.prod), median_value (np.median), mean_value (np.mean),
      std_dev (np.std), log_values (np.log).
    Also demonstrates mathematical element-wise operations from Day 1.
    """
    # Clean vector (drop NaNs if any)
    vec = price_series.dropna().to_numpy(dtype=float)
    
    # 1. Maximum value and index of max element
    max_value = np.max(vec)
    max_index = np.argmax(vec)
    
    # 2. Minimum value and index of min element
    min_value = np.min(vec)
    min_index = np.argmin(vec)
    
    # 3. Length of the vector
    vec_length = len(vec)
    
    # 4. Sorting in ascending order
    sorted_vec = np.sort(vec)
    
    # 5. Sum of elements
    sum_values = np.sum(vec)
    
    # 6. Product of elements (with overflow handling as in Day 1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        prod_values = np.prod(vec)
        
    # 7. Median value
    median_value = np.median(vec)
    
    # 8. Mean value
    mean_value = np.mean(vec)
    
    # 9. Standard deviation
    std_dev = np.std(vec)
    
    # 10. Natural logarithm
    log_values = np.log(vec)
    
    # Mathematical element-wise operations from Day 1
    sin_values = np.sin(vec)
    cos_values = np.cos(vec)
    tan_values = np.tan(vec)
    exp_values = np.exp(vec / np.max(vec))  # scaled to prevent float overflow
    abs_values = np.abs(vec)
    sqrt_values = np.sqrt(vec)
    rem_values = np.remainder(vec, 2)
    round_values = np.round(vec)
    floor_values = np.floor(vec)
    ceil_values = np.ceil(vec)
    
    print("-" * 60)
    print(f"VECTOR ANALYSIS (SIM_Lab_Day 1): {series_name} | {COMMODITY_LABELS[commodity]}")
    print("-" * 60)
    print(f"Max value:            {max_value:.4f} at index {max_index}")
    print(f"Min value:            {min_value:.4f} at index {min_index}")
    print(f"Length of vector:     {vec_length}")
    print(f"Sum of elements:      {sum_values:.4f}")
    print(f"Product of elements:  {prod_values}")
    print(f"Median value:         {median_value:.4f}")
    print(f"Mean value:           {mean_value:.4f}")
    print(f"Standard deviation:   {std_dev:.4f}")
    print(f"Sorted vector (first 5, last 5): {np.round(sorted_vec[:5], 2)} ... {np.round(sorted_vec[-5:], 2)}")
    print(f"Log values (first 5): {np.round(log_values[:5], 4)}")
    print(f"Math check [round, floor, ceil, sqrt] (first 3):")
    print(f"  round: {round_values[:3]}")
    print(f"  floor: {floor_values[:3]}")
    print(f"  ceil:  {ceil_values[:3]}")
    print(f"  sqrt:  {np.round(sqrt_values[:3], 4)}")
    
    return {
        "series": series_name,
        "commodity": commodity,
        "max_value": max_value,
        "max_index": max_index,
        "min_value": min_value,
        "min_index": min_index,
        "vec_length": vec_length,
        "sorted_vec": sorted_vec,
        "sum_values": sum_values,
        "prod_values": prod_values,
        "median_value": median_value,
        "mean_value": mean_value,
        "std_dev": std_dev,
        "log_values": log_values,
        "sin_values": sin_values,
        "cos_values": cos_values,
        "tan_values": tan_values,
        "exp_values": exp_values,
        "abs_values": abs_values,
        "sqrt_values": sqrt_values,
        "rem_values": rem_values,
        "round_values": round_values,
        "floor_values": floor_values,
        "ceil_values": ceil_values
    }


# ------------------------------------------------------------------------------
# 3. Ramadan Calendar & Surge Computation
# ------------------------------------------------------------------------------
def build_ramadan_calendar(start_year: int = 2006, end_year: int = 2026) -> pd.DataFrame:
    """
    Construct Gregorian dates and flag months for Ramadan between start_year and end_year.
    Adheres strictly to the project specification:
      - flag_month: calendar month holding the plurality of Ramadan days
      - baseline_m1, baseline_m2: the two calendar months before the month Ramadan starts
    """
    # Attempt to import hijridate for exact Umm al-Qura astronomical dates
    try:
        from hijridate import Gregorian, Hijri
        has_hijri = True
    except ImportError:
        has_hijri = False

    rows = []
    # Hijri 1427 corresponds to 2006, up to 1447 for 2026
    for hy in range(1426, 1449):
        if has_hijri:
            start_date = Hijri(hy, 9, 1).to_gregorian()
            end_date = Hijri(hy, 10, 1).to_gregorian() - dt.timedelta(days=1)
        else:
            # Fallback astronomical lookup table (2006 - 2026)
            table = {
                1427: (dt.date(2006, 9, 24), dt.date(2006, 10, 23)),
                1428: (dt.date(2007, 9, 13), dt.date(2007, 10, 12)),
                1429: (dt.date(2008, 9, 1), dt.date(2008, 9, 29)),
                1430: (dt.date(2009, 8, 22), dt.date(2009, 9, 19)),
                1431: (dt.date(2010, 8, 11), dt.date(2010, 9, 9)),
                1432: (dt.date(2011, 8, 1), dt.date(2011, 8, 29)),
                1433: (dt.date(2012, 7, 20), dt.date(2012, 8, 18)),
                1434: (dt.date(2013, 7, 9), dt.date(2013, 8, 7)),
                1435: (dt.date(2014, 6, 29), dt.date(2014, 7, 27)),
                1436: (dt.date(2015, 6, 18), dt.date(2015, 7, 16)),
                1437: (dt.date(2016, 6, 6), dt.date(2016, 7, 5)),
                1438: (dt.date(2017, 5, 27), dt.date(2017, 6, 24)),
                1439: (dt.date(2018, 5, 16), dt.date(2018, 6, 14)),
                1440: (dt.date(2019, 5, 6), dt.date(2019, 6, 3)),
                1441: (dt.date(2020, 4, 24), dt.date(2020, 5, 23)),
                1442: (dt.date(2021, 4, 13), dt.date(2021, 5, 12)),
                1443: (dt.date(2022, 4, 2), dt.date(2022, 5, 1)),
                1444: (dt.date(2023, 3, 23), dt.date(2023, 4, 20)),
                1445: (dt.date(2024, 3, 11), dt.date(2024, 4, 9)),
                1446: (dt.date(2025, 3, 1), dt.date(2025, 3, 29)),
                1447: (dt.date(2026, 2, 18), dt.date(2026, 3, 19)),
            }
            if hy not in table:
                continue
            start_date, end_date = table[hy]
            
        if not (start_year <= start_date.year <= end_year):
            continue
            
        days = pd.date_range(start_date, end_date, freq="D")
        counts = days.to_period("M").value_counts().sort_index()
        counts_dict = {p.to_timestamp(): int(n) for p, n in counts.items()}
        
        # Flag month: month holding most days (tie-break: earlier)
        flag = max(counts_dict, key=lambda m: (counts_dict[m], -m.value))
        n_days = sum(counts_dict.values())
        start_month = pd.Timestamp(start_date.year, start_date.month, 1)
        
        rows.append({
            "hijri_year": hy,
            "gregorian_year": start_date.year,
            "start": pd.Timestamp(start_date),
            "end": pd.Timestamp(end_date),
            "n_days": n_days,
            "start_month": start_month,
            "flag_month": flag,
            "flag_days": counts_dict[flag],
            "baseline_m1": start_month - pd.DateOffset(months=2),
            "baseline_m2": start_month - pd.DateOffset(months=1),
        })
        
    return pd.DataFrame(rows)


def calculate_ramadan_surges(wide_dict: Dict[str, pd.DataFrame], cal: pd.DataFrame) -> pd.DataFrame:
    """
    Requirement 4:
    Calculate Ramadan surge for each year:
    Price in the Ramadan flag month divided by the average of the two pre-Ramadan months minus 1.
      Surge = P(flag_month) / (0.5 * (P(baseline_m1) + P(baseline_m2))) - 1
    """
    print("\n" + "=" * 80)
    print("3. RAMADAN PRICE SURGE COMPUTATION")
    print("=" * 80)
    
    surge_rows = []
    for s_name, prices in wide_dict.items():
        for _, r in cal.iterrows():
            m1, m2, flag = r["baseline_m1"], r["baseline_m2"], r["flag_month"]
            months = [m1, m2, flag]
            
            if not all(m in prices.index for m in months):
                continue
                
            for c in COMMODITIES:
                b1 = prices.at[m1, c]
                b2 = prices.at[m2, c]
                f = prices.at[flag, c]
                
                if pd.isna(b1) or pd.isna(b2) or pd.isna(f):
                    continue
                    
                baseline = (b1 + b2) / 2.0
                surge = (f / baseline) - 1.0
                
                surge_rows.append({
                    "series": s_name,
                    "hijri_year": r["hijri_year"],
                    "year": r["gregorian_year"],
                    "commodity": c,
                    "flag_month": flag,
                    "baseline_m1": m1,
                    "baseline_m2": m2,
                    "baseline_m1_price": b1,
                    "baseline_m2_price": b2,
                    "baseline": baseline,
                    "flag_price": f,
                    "surge": surge
                })
                
    df_surges = pd.DataFrame(surge_rows)
    
    print("\n[SUMMARY] Ramadan Surges Aggregated by Series and Commodity:")
    summary = df_surges.groupby(["series", "commodity"])["surge"].agg(
        Count="count",
        Mean_Pct=lambda x: np.mean(x) * 100,
        Std_Pct=lambda x: np.std(x, ddof=1) * 100,
        Min_Pct=lambda x: np.min(x) * 100,
        Max_Pct=lambda x: np.max(x) * 100
    )
    print(summary.round(2).to_string())
    
    return df_surges


# ------------------------------------------------------------------------------

# ------------------------------------------------------------------------------
def demonstrate_day2_matrix_types():
    """
    Strictly following SIM_Lab_Day_2:
    1. Identity matrix (np.eye)
    2. Matrix of zeros (np.zeros)
    3. Matrix of ones (np.ones)
    4. Diagonal matrix (np.diag, np.fliplr for anti-diagonal)
    5. Upper triangular matrix (np.triu)
    6. Lower triangular matrix (np.tril)
    7. Random matrix (np.random.rand, np.random.randint)
    """
    print("\n" + "=" * 80)
    print("4. MATRIX OPERATIONS (SIM_Lab_Day_2): MATRIX TYPES & GENERATION")
    print("=" * 80)
    
    I = np.eye(4)
    Z = np.zeros((3, 3))
    O = np.ones((3, 4))
    A_sample = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    diag_elements = np.diag(A_sample)
    D = np.diag([1, 2, 3])
    Anti_D = np.fliplr(D)
    U = np.triu(A_sample)
    L = np.tril(A_sample)
    R = np.random.rand(3, 3)
    Q = np.random.randint(45, 100, (3, 3))
    
    print("1. Identity matrix (4x4):\n", I)
    print("2. Zero matrix (3x3):\n", Z)
    print("3. Ones matrix (3x4):\n", O)
    print("4. Diagonal elements:", diag_elements)
    print("   Diagonal matrix:\n", D)
    print("   Anti-Diagonal matrix:\n", Anti_D)
    print("5. Upper triangular matrix:\n", U)
    print("6. Lower triangular matrix:\n", L)
    print("7. Random matrix (uniform [0,1)):\n", np.round(R, 4))
    print("   Random integer matrix (45 to 100):\n", Q)


def run_matrix_linear_algebra(A: np.ndarray, matrix_name: str = "A") -> Dict[str, Any]:
    """
    Strictly following SIM_Lab_Day_2:
    1. Size / Shape of matrix: A.shape
    2. Determinant: np.linalg.det(A)
    3. Inverse: np.linalg.inv(A) if det != 0
    4. Rank: np.linalg.matrix_rank(A)
    5. Eigenvalues and eigenvectors: np.linalg.eig(A)
    6. Characteristic polynomial: np.poly(A)
    7. Roots of Characteristic Polynomial: np.roots(char_poly)
    """
    print("\n" + "-" * 60)
    print(f"MATRIX LINEAR ALGEBRA PROPERTIES (Day 2): {matrix_name}")
    print("-" * 60)
    
    # 1. Size of matrix
    size_A = A.shape
    
    # 2. Determinant
    det_A = np.linalg.det(A)
    
    # 3. Inverse
    if np.abs(det_A) > 1e-9:
        inv_A = np.linalg.inv(A)
    else:
        inv_A = "Matrix is singular, cannot compute inverse"
        
    # 4. Rank
    rank_A = np.linalg.matrix_rank(A)
    
    # 5. Eigenvalues and eigenvectors
    eigenvalues, eigenvectors = np.linalg.eig(A)
    
    # 6. Characteristic polynomial
    char_poly = np.poly(A)
    
    # 7. Roots of characteristic polynomial
    roots = np.roots(char_poly)
    
    print(f"Size of {matrix_name}: {size_A}")
    print(f"Determinant of {matrix_name}: {det_A:.6f}")
    if isinstance(inv_A, np.ndarray):
        print(f"Inverse of {matrix_name}:\n{np.round(inv_A, 4)}")
    else:
        print(f"Inverse of {matrix_name}: {inv_A}")
    print(f"Rank of {matrix_name}: {rank_A}")
    print(f"Eigenvalues of {matrix_name}:\n{np.round(eigenvalues, 4)}")
    print(f"Eigenvectors of {matrix_name}:\n{np.round(eigenvectors, 4)}")
    print(f"Characteristic polynomial coefficients:\n{np.round(char_poly, 4)}")
    print(f"Roots of Characteristic Polynomial (Eigenvalues):\n{np.round(roots, 4)}")
    
    return {
        "size": size_A,
        "det": det_A,
        "inv": inv_A,
        "rank": rank_A,
        "eigenvalues": eigenvalues,
        "eigenvectors": eigenvectors,
        "char_poly": char_poly,
        "roots": roots
    }


def perform_matrix_arithmetic(A: np.ndarray, B: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Strictly following SIM_Lab_Day_2:
    - Matrix addition: A + B
    - Matrix subtraction: A - B
    - Matrix multiplication (dot product): np.dot(A, B) or np.matmul(A, B)
    """
    print("\n" + "-" * 60)
    print("MATRIX ARITHMETIC OPERATIONS (SIM_Lab_Day_2)")
    print("-" * 60)
    print("Matrix A:\n", np.round(A, 4))
    print("\nMatrix B:\n", np.round(B, 4))
    
    matrix_sum = A + B
    matrix_diff = A - B
    matrix_prod = np.dot(A, B)
    
    print("\nThe sum of A and B is (A + B):\n", np.round(matrix_sum, 4))
    print("\nThe difference of A and B is (A - B):\n", np.round(matrix_diff, 4))
    print("\nThe product of A and B is (np.dot(A, B)):\n", np.round(matrix_prod, 4))
    
    return matrix_sum, matrix_diff, matrix_prod


# ------------------------------------------------------------------------------

# ------------------------------------------------------------------------------
def generate_day2_visualizations(
    A: np.ndarray,
    B: np.ndarray,
    matrix_sum: np.ndarray,
    matrix_diff: np.ndarray,
    matrix_prod: np.ndarray,
    df_surges: pd.DataFrame
):
    """
    Generates all visualization types required by SIM_Lab_Day_2:
    1. Line Graph of flattened matrices / sequences (marker='o', linestyle='-', label=...)
    2. Scatter Plot of price surge pairs (plt.scatter, color='r', label=...)
    3. Seaborn Heatmap (sns.heatmap with annot=True, cmap='coolwarm', linewidths=0.5, linecolor='black')
    4. Subplots (1x3 figure with bar charts for Matrix Addition, Subtraction, Dot Product)
    5. Ramadan Surge overview comparison across commodities
    """
    print("\n" + "=" * 80)
    print("5. GENERATING VISUALIZATIONS (SIM_Lab_Day_2 STYLES)")
    print("=" * 80)
    
    # ----------------------------------------------------
    # Visual 1: Line Graph of Flattened Matrices
    # ----------------------------------------------------
    A_flat = A.flatten()
    B_flat = B.flatten()
    x = np.arange(len(A_flat))
    
    plt.figure(figsize=(9, 5))
    plt.plot(x, A_flat, marker='o', linestyle='-', color='#1f77b4', label="Matrix A (Dhaka Correlation)")
    plt.plot(x, B_flat, marker='s', linestyle='--', color='#ff7f0e', label="Matrix B (National Correlation)")
    plt.xlabel("Index")
    plt.ylabel("Value")
    plt.title("Line Graph of Flattened Matrices A and B (Day 2 Method)")
    plt.legend()
    plt.grid(True)
    f1 = FIGURES_DIR / "fig1_flattened_matrices_line.png"
    plt.savefig(f1, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[SAVE] Line graph saved: {f1}")

    # ----------------------------------------------------
    # Visual 2: Scatter Plot of Price Surge Pairs
    # ----------------------------------------------------
    # Merge Dhaka and National surges for identical (year, commodity) pairs
    dh_s = df_surges[df_surges["series"] == "Dhaka"][["hijri_year", "commodity", "surge"]]
    nat_s = df_surges[df_surges["series"] == "National"][["hijri_year", "commodity", "surge"]]
    merged_s = pd.merge(dh_s, nat_s, on=["hijri_year", "commodity"], suffixes=("_dhaka", "_national"))
    
    x_val = merged_s["surge_dhaka"].to_numpy() * 100
    y_val = merged_s["surge_national"].to_numpy() * 100
    
    plt.figure(figsize=(7, 6))
    plt.scatter(x_val, y_val, color='r', label='Observed Ramadan Surges (%)')
    plt.plot([-30, 40], [-30, 40], linestyle='--', color='gray', alpha=0.7, label='45-degree Line (1:1)')
    plt.title('Scatter Plot of Dhaka vs National Ramadan Surges (Day 2 Method)')
    plt.xlabel('Dhaka Ramadan Surge (%)')
    plt.ylabel('National Ramadan Surge (%)')
    plt.legend()
    plt.grid(True)
    f2 = FIGURES_DIR / "fig2_surge_scatter.png"
    plt.savefig(f2, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[SAVE] Scatter plot saved: {f2}")

    # ----------------------------------------------------
    # Visual 3: Seaborn Heatmaps (Coolwarm, Linewidths=0.5, Linecolor='black')
    # ----------------------------------------------------
    labels = [COMMODITY_LABELS[c].split(" ")[0] for c in COMMODITIES]
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    # Heatmap A: Dhaka
    sns.heatmap(A, annot=True, fmt=".2f", cmap='coolwarm', linewidths=0.5, linecolor='black',
                xticklabels=labels, yticklabels=labels, ax=axes[0])
    axes[0].set_title('Heatmap: Matrix A (Dhaka Corr)')
    
    # Heatmap B: National
    sns.heatmap(B, annot=True, fmt=".2f", cmap='coolwarm', linewidths=0.5, linecolor='black',
                xticklabels=labels, yticklabels=labels, ax=axes[1])
    axes[1].set_title('Heatmap: Matrix B (National Corr)')
    
    # Heatmap Difference: A - B
    sns.heatmap(matrix_diff, annot=True, fmt=".2f", cmap='coolwarm', linewidths=0.5, linecolor='black',
                xticklabels=labels, yticklabels=labels, ax=axes[2])
    axes[2].set_title('Heatmap: Difference (A - B)')
    
    plt.tight_layout()
    f3 = FIGURES_DIR / "fig3_matrix_heatmaps.png"
    plt.savefig(f3, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[SAVE] Heatmaps saved: {f3}")

    # ----------------------------------------------------
    # Visual 4: Subplots (Matrix Addition, Subtraction, Multiplication)
    # ----------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    n_elem = len(matrix_sum.flatten())
    idx = range(1, n_elem + 1)
    
    # Sum
    axes[0].bar(idx, matrix_sum.flatten(), color='b')
    axes[0].set_title('Matrix Addition')
    axes[0].set_xlabel('Index')
    axes[0].set_ylabel('Value')
    axes[0].grid(axis='y', linestyle=':', alpha=0.7)
    
    # Difference
    axes[1].bar(idx, matrix_diff.flatten(), color='g')
    axes[1].set_title('Matrix Subtraction')
    axes[1].set_xlabel('Index')
    axes[1].set_ylabel('Value')
    axes[1].grid(axis='y', linestyle=':', alpha=0.7)
    
    # Product
    axes[2].bar(idx, matrix_prod.flatten(), color='r')
    axes[2].set_title('Matrix Multiplication')
    axes[2].set_xlabel('Index')
    axes[2].set_ylabel('Value')
    axes[2].grid(axis='y', linestyle=':', alpha=0.7)
    
    plt.tight_layout()
    f4 = FIGURES_DIR / "fig4_matrix_operations_subplots.png"
    plt.savefig(f4, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[SAVE] Subplots bar charts saved: {f4}")

    # ----------------------------------------------------
    # Visual 5: Commodity Surge Overview
    # ----------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=df_surges, x="commodity", y="surge", hue="series", errorbar=None, palette="muted", ax=ax)
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
    ax.set_title("Average Ramadan Price Surge by Commodity & Market Series")
    ax.set_ylabel("Surge (Fractional)")
    ax.set_xticks(range(len(COMMODITIES)))
    ax.set_xticklabels([COMMODITY_LABELS[c] for c in COMMODITIES], rotation=15)
    ax.grid(axis='y', linestyle=':', alpha=0.7)
    plt.tight_layout()
    f5 = FIGURES_DIR / "fig5_commodity_surge_bars.png"
    plt.savefig(f5, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[SAVE] Commodity surge overview saved: {f5}")


# ------------------------------------------------------------------------------
# Main Pipeline Routine
# ------------------------------------------------------------------------------
def main():
    print("*" * 80)
    print("STARTING DATA EXTRACTION, VECTOR & MATRIX PIPELINE (CSE 413 PROJECT)")
    print("*" * 80)
    
    # Step 1: Load data and logs
    df_prices, df_log, wide_dict = load_clean_data()
    
    # Step 2: Vector Analysis for each commodity across Dhaka and National series
    vector_results = []
    print("\n" + "=" * 80)
    print("2. VECTOR ANALYSIS (SIM_Lab_Day 1)")
    print("=" * 80)
    for s_name in SERIES_NAMES:
        wide_frame = wide_dict[s_name]
        for c in COMMODITIES:
            res = run_vector_analysis(s_name, c, wide_frame[c])
            vector_results.append(res)
            
    # Step 3: Compute Ramadan Surges
    cal = build_ramadan_calendar(2006, 2026)
    df_surges = calculate_ramadan_surges(wide_dict, cal)
    
    # Save surges to CSV for downstream simulation modules
    surges_out_csv = SCRIPT_DIR / "ramadan_surges_extracted.csv"
    df_surges.to_csv(surges_out_csv, index=False)
    print(f"\n[SAVE] Extracted surges saved to: {surges_out_csv}")
    
    # Step 4: Matrix Operations strictly following Day 2
    demonstrate_day2_matrix_types()
    
    # Construct 4x4 Commodity Price Change Correlation Matrices A (Dhaka) and B (National)
    dhaka_wide = wide_dict["Dhaka"].dropna()
    dhaka_returns = dhaka_wide.pct_change().dropna()
    A = dhaka_returns.corr().to_numpy()
    
    national_wide = wide_dict["National"].dropna()
    national_returns = national_wide.pct_change().dropna()
    B = national_returns.corr().to_numpy()
    
    # Linear algebra on Matrix A (Dhaka)
    res_A = run_matrix_linear_algebra(A, matrix_name="Matrix A (Dhaka Price Change Correlation)")
    
    # Linear algebra on Matrix B (National)
    res_B = run_matrix_linear_algebra(B, matrix_name="Matrix B (National Price Change Correlation)")
    
    # Matrix Arithmetic
    matrix_sum, matrix_diff, matrix_prod = perform_matrix_arithmetic(A, B)
    
    # Step 5: Visualizations
    generate_day2_visualizations(A, B, matrix_sum, matrix_diff, matrix_prod, df_surges)
    
    print("\n" + "*" * 80)
    print("PIPELINE EXECUTED SUCCESSFULLY WITH ZERO ERRORS!")
    print("*" * 80)


if __name__ == "__main__":
    main()
