"""
CSE 413: Simulation and Modeling
Final Project: Forecasting and Risk Assessment of Ramadan-Driven Price Surges in Bangladesh

Monte Carlo Simulation and 3D Animation Simulation Specialist Script
Strictly follows project notebooks:
  1. SIMLAB_Day_3.ipynb:
     - Random sampling and seed control (np.random.seed(5), demonstrate with/without seed as in Cell 21).
     - Standard Normal (SNormalValues = np.random.randn(N)) and fitted Normal (np.random.normal(mean, std, N)).
     - Histograms with bins=50, alpha=0.75, color='blue', edgecolor='black' (both real frequency and normalized density=True).
  2. Day_4_Monte_Carlo_Simulation.ipynb:
     - Monte Carlo simulation function: simulate_ramadan_surge(num_points, mean_surge, std_surge, threshold=0.10)
     - Inside/total counter loop estimating probability P(surge > threshold).
     - Convergence testing across exact Day 4 sample sizes: 1000, 5000, 10000, 50000.
     - Convergence curve plotting showing Monte Carlo stabilization towards theoretical exact value.
  3. SIM_Day_8.ipynb:
     - 3D animation simulation using mpl_toolkits.mplot3d.Axes3D and matplotlib.animation.FuncAnimation.
     - Simulate 3D price surge trajectory across iterations for 3 key staples: Rice (X), Lentils (Y), Palm Oil (Z).
     - update_plot(i) clearing, plotting dynamic path and current position sphere (scatter red dot s=100).
     - Axis labels, limits, view angles, and saving animation and 3D visual frames.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # 3D plotting within Matplotlib
import matplotlib.animation as animation  # Creating animations from plots

# Configure paths
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
FIGURES_DIR = PROJECT_DIR / "outputs" / "figures"
OUTPUTS_DIR = PROJECT_DIR / "outputs"
DATA_FILE = PROJECT_DIR / "data" / "ramadan_surges_extracted.csv"
BACKUP_DATA_FILE = PROJECT_DIR / "data" / "clean" / "prices_monthly.csv"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("CSE 413: SIMULATION AND MODELING FINAL PROJECT - MONTE CARLO & 3D SIMULATION")
print("RAMADAN COMMODITY PRICE SURGE RISK ASSESSMENT")
print("=" * 80)

# ==============================================================================
# SECTION 1: LOAD EMPIRICAL SURGE DATA AND FIT DISTRIBUTIONS
# ==============================================================================
print("\n[SECTION 1] Loading Empirical Ramadan Surge Data...")

if DATA_FILE.exists():
    surges_df = pd.read_csv(DATA_FILE)
    print(f"Loaded extracted surges from {DATA_FILE.name}: {len(surges_df)} records.")
else:
    raise FileNotFoundError(f"Surge data not found at {DATA_FILE}")

# Filter for National series (or use all available series if National not separated)
if "series" in surges_df.columns and "National" in surges_df["series"].values:
    nat_surges = surges_df[surges_df["series"] == "National"].copy()
else:
    nat_surges = surges_df.copy()

# Fit Normal distribution parameters for key staples
commodities = ["rice", "lentils", "palm_oil", "wheat_flour"]
param_dict = {}

print("\nEmpirical Surge Statistics & Fitted Normal Distribution Parameters:")
print("-" * 75)
print(f"{'Commodity':<15} | {'N':<6} | {'Mean Surge':<12} | {'Std Dev':<12} | {'Min':<10} | {'Max':<10}")
print("-" * 75)

for c in commodities:
    c_data = nat_surges.loc[nat_surges["commodity"] == c, "surge"].dropna().to_numpy()
    if len(c_data) == 0:
        c_data = surges_df.loc[surges_df["commodity"] == c, "surge"].dropna().to_numpy()
    
    mu = float(np.mean(c_data))
    sigma = float(np.std(c_data, ddof=1)) if len(c_data) > 1 else float(np.std(c_data))
    param_dict[c] = {"mean": mu, "std": sigma, "n": len(c_data), "data": c_data}
    print(f"{c:<15} | {len(c_data):<6} | {mu*100:>10.2f}% | {sigma*100:>10.2f}% | {np.min(c_data)*100:>8.2f}% | {np.max(c_data)*100:>8.2f}%")

# Pooled surges for general distribution analysis
pooled_surges = nat_surges["surge"].dropna().to_numpy()
pooled_mean = float(np.mean(pooled_surges))
pooled_std = float(np.std(pooled_surges, ddof=1))
print("-" * 75)
print(f"{'Pooled':<15} | {len(pooled_surges):<6} | {pooled_mean*100:>10.2f}% | {pooled_std*100:>10.2f}% | {np.min(pooled_surges)*100:>8.2f}% | {np.max(pooled_surges)*100:>8.2f}%")
print("-" * 75)

# ==============================================================================

# ==============================================================================
print("\n[SECTION 2] Random Sampling and Seed Control (SIMLAB_Day_3.ipynb)...")


print("\n--- Demonstration of With and Without np.random.seed (Cell 21) ---")
# With Seed
np.random.seed(5)  # Setting seed to 5
seeded_matrix = np.random.randint(1, 51, (3, 3))
print("Seeded Random Matrix (Seed = 5):\n", seeded_matrix)

# Without Seed
np.random.seed(None)  # No seed, generates different values each time
non_seeded_matrix = np.random.randint(1, 51, (3, 3))
print("\nNon-Seeded Random Matrix:\n", non_seeded_matrix)

# Re-verify reproducibility with Seed 5
np.random.seed(5)
seeded_matrix_verify = np.random.randint(1, 51, (3, 3))
assert np.array_equal(seeded_matrix, seeded_matrix_verify), "Seed reproducibility check failed!"
print("\nSeed Reproducibility Verified: identical matrix regenerated with np.random.seed(5).")

# 2. Standard Normal and Fitted Normal Generation (Cells 13 & 14)
print("\n--- Standard Normal and Fitted Normal Draws (Cells 13 & 14) ---")
np.random.seed(5)
SNormalValues = np.random.randn(100000)  # mean=0, standard deviation=1
print(f"Standard Normal (SNormalValues, N=100,000):")
print(f"  Sample Mean: {np.mean(SNormalValues):.5f} (Theoretical: 0.0)")
print(f"  Sample Std:  {np.std(SNormalValues):.5f} (Theoretical: 1.0)")

# Generate fitted surge values for Rice using np.random.normal(mean, std, N)
N_HIST = 100000
rice_mean = param_dict["rice"]["mean"]
rice_std = param_dict["rice"]["std"]
NormalSurges_Rice = np.random.normal(rice_mean, rice_std, N_HIST)
print(f"\nFitted Normal Draws for Rice Surges (N={N_HIST:,}):")
print(f"  Sample Mean: {np.mean(NormalSurges_Rice):.5f} (Target: {rice_mean:.5f})")
print(f"  Sample Std:  {np.std(NormalSurges_Rice):.5f} (Target: {rice_std:.5f})")

# 3. Plotting Histograms: Real Frequency and Normalized Density (Cells 8 & 10)
print("\n--- Plotting Histograms with bins=50, alpha=0.75, color='blue', edgecolor='black' ---")

# (A) Real Frequency Histogram (Cell 8 formatting)
plt.figure(figsize=(8, 5))
plt.hist(NormalSurges_Rice * 100, bins=50, alpha=0.75, color='blue', edgecolor='black')
plt.xlabel('Ramadan Price Surge (%)', fontsize=11)
plt.ylabel('Frequency', fontsize=11)
plt.title('Histogram of Simulated Rice Ramadan Price Surges (Real Frequency)', fontsize=12, fontweight='bold')
plt.grid(True, linestyle='--', alpha=0.6)
plt.axvline(rice_mean * 100, color='red', linestyle='--', linewidth=2, label=f'Mean Surge: {rice_mean*100:.2f}%')
plt.axvline(10.0, color='orange', linestyle=':', linewidth=2, label='Risk Threshold: +10%')
plt.legend(frameon=True)
plt.tight_layout()
fig_real_freq_path = FIGURES_DIR / "surge_histogram_real_freq.png"
plt.savefig(fig_real_freq_path, dpi=200)
plt.close()
print(f"  Saved Real Frequency Histogram to: {fig_real_freq_path.name}")

# (B) Normalized Density Histogram (Cell 10 formatting)
plt.figure(figsize=(8, 5))
count, bins, ignored = plt.hist(NormalSurges_Rice * 100, density=True, bins=50, alpha=0.75, color='blue', edgecolor='black', label='Simulated Sample Density')
# Overlay analytical normal curve
x_grid = np.linspace(bins.min(), bins.max(), 300)
pdf_grid = stats.norm.pdf(x_grid, rice_mean * 100, rice_std * 100)
plt.plot(x_grid, pdf_grid, color='darkred', linewidth=2.5, label=f'Fitted N({rice_mean*100:.2f}%, {rice_std*100:.2f}%)')
plt.xlabel('Ramadan Price Surge (%)', fontsize=11)
plt.ylabel('Density', fontsize=11)
plt.title('Histogram of Simulated Rice Price Surges (Normalized Density)', fontsize=12, fontweight='bold')
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(frameon=True)
plt.tight_layout()
fig_density_path = FIGURES_DIR / "surge_histogram_density.png"
plt.savefig(fig_density_path, dpi=200)
plt.close()
print(f"  Saved Normalized Density Histogram to: {fig_density_path.name}")


# ==============================================================================

# ==============================================================================
print("\n[SECTION 3] Monte Carlo Simulation Function (Day_4_Monte_Carlo_Simulation.ipynb)...")

def simulate_ramadan_surge(num_points: int, mean_surge: float, std_surge: float, threshold: float = 0.10) -> float:
    """Simulates Ramadan price surges to estimate P(surge > threshold).
    
    Strictly follows Day_4_Monte_Carlo_Simulation.ipynb inside/num_points structure:
      inside = 0
      for _ in range(num_points):
          ...
      p = inside / num_points
    """
    inside = 0  # how many points exceed threshold
    for _ in range(num_points):
        val = np.random.normal(mean_surge, std_surge)
        if val > threshold:
            inside += 1
            
    p = inside / num_points
    print("Estimated probability of surge > threshold for", num_points, "points is:", p)
    return p

# Run convergence testing matching Day 4 sample sizes: 1000, 5000, 10000, 50000
np.random.seed(5)
day4_sample_sizes = [1000, 5000, 10000, 50000]
threshold_val = 0.10  # 10% surge threshold
exact_rice_p = float(1.0 - stats.norm.cdf(threshold_val, rice_mean, rice_std))

print(f"\nExact Theoretical Probability for Rice (Surge > {threshold_val*100:.0f}%): {exact_rice_p:.5f}")
print("Running simulate_ramadan_surge() across Day 4 sample sizes:")
day4_results = []
for n_pts in day4_sample_sizes:
    est_p = simulate_ramadan_surge(n_pts, rice_mean, rice_std, threshold=threshold_val)
    abs_err = abs(est_p - exact_rice_p)
    day4_results.append({"N": n_pts, "Estimated_P": est_p, "Exact_P": exact_rice_p, "Abs_Error": abs_err})

# Comprehensive Convergence Testing & Curve
print("\n--- Generating Multi-Size Monte Carlo Convergence Curve ---")
np.random.seed(5)
convergence_sizes = [100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000]
mc_estimates = []

for n in convergence_sizes:
    p_hat = simulate_ramadan_surge(n, rice_mean, rice_std, threshold=threshold_val)
    mc_estimates.append(p_hat)

# Plot convergence curve
plt.figure(figsize=(9, 5.5))
plt.plot(convergence_sizes, mc_estimates, marker='o', linewidth=2, color='tab:blue', label='Monte Carlo Estimate')
plt.axhline(exact_rice_p, color='tab:red', linestyle='--', linewidth=2, label=f'Exact Theoretical Value ({exact_rice_p:.4f})')

# Highlight Day 4 sample sizes
day4_pts = [mc_estimates[convergence_sizes.index(s)] for s in day4_sample_sizes]
plt.scatter(day4_sample_sizes, day4_pts, color='darkorange', s=90, zorder=5, label='Day 4 Points (1k, 5k, 10k, 50k)')

# Add error margins (+/- 1.96 * SE)
ses = [np.sqrt(exact_rice_p * (1 - exact_rice_p) / n) for n in convergence_sizes]
lower_ci = [exact_rice_p - 1.96 * se for se in ses]
upper_ci = [exact_rice_p + 1.96 * se for se in ses]
plt.fill_between(convergence_sizes, lower_ci, upper_ci, color='tab:blue', alpha=0.15, label='95% Sampling Error Band')

plt.xscale('log')
plt.xlabel('Number of Simulation Draws N (log scale)', fontsize=11)
plt.ylabel('P(Rice Surge > 10%)', fontsize=11)
plt.title('Monte Carlo Convergence: Stabilization with Increasing N (Day 4)', fontsize=12, fontweight='bold')
plt.grid(True, which='both', linestyle='--', alpha=0.5)
plt.legend(frameon=True, loc='best')
plt.tight_layout()
fig_conv_path = FIGURES_DIR / "mc_convergence_curve.png"
plt.savefig(fig_conv_path, dpi=200)
plt.close()
print(f"  Saved Convergence Curve to: {fig_conv_path.name}")

# Also compute probabilities for all three key staples
print("\nMulti-Commodity Monte Carlo Risk Assessment (N=50,000):")
print("-" * 65)
print(f"{'Commodity':<15} | {'Mean Surge':<12} | {'Std Dev':<10} | {'P(Surge > 10%)':<15}")
print("-" * 65)
np.random.seed(5)
commodity_risk = {}
for c in ["rice", "lentils", "palm_oil", "wheat_flour"]:
    mu = param_dict[c]["mean"]
    sigma = param_dict[c]["std"]
    p_mc = simulate_ramadan_surge(50000, mu, sigma, threshold=0.10)
    p_th = 1.0 - stats.norm.cdf(0.10, mu, sigma)
    commodity_risk[c] = {"MC": p_mc, "Exact": p_th}
    print(f"{c:<15} | {mu*100:>10.2f}% | {sigma*100:>8.2f}% | {p_mc*100:>12.2f}% (exact: {p_th*100:.2f}%)")
print("-" * 65)


# ==============================================================================

# ==============================================================================
print("\n[SECTION 4] 3D Animation Simulation (SIM_Day_8.ipynb)...")


# fig = plt.figure()
# ax = fig.add_subplot(111, projection='3d')
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

# Generate 3D trajectory data across simulation iterations
# Commodity axes: X = Rice Surge, Y = Lentils Surge, Z = Palm Oil Surge
N_FRAMES = 100
np.random.seed(5)

# Simulate correlated random walk trajectory around the empirical mean surges
mu_x, sig_x = param_dict["rice"]["mean"], param_dict["rice"]["std"]
mu_y, sig_y = param_dict["lentils"]["mean"], param_dict["lentils"]["std"]
mu_z, sig_z = param_dict["palm_oil"]["mean"], param_dict["palm_oil"]["std"]


t_steps = np.linspace(0, 4 * np.pi, N_FRAMES)
# Incorporate realistic random innovation with sinusoidal oscillatory dynamics
x_traj = (mu_x + 0.04 * np.sin(t_steps) + np.random.normal(0, sig_x * 0.25, N_FRAMES).cumsum() * 0.3) * 100
y_traj = (mu_y + 0.035 * np.cos(t_steps) + np.random.normal(0, sig_y * 0.25, N_FRAMES).cumsum() * 0.3) * 100
z_traj = (mu_z + 0.03 * np.sin(2 * t_steps) + np.random.normal(0, sig_z * 0.25, N_FRAMES).cumsum() * 0.3) * 100

# Fixed axis limits for steady 3D viewing
x_min, x_max = min(x_traj.min() - 3, -12), max(x_traj.max() + 3, 16)
y_min, y_max = min(y_traj.min() - 3, -10), max(y_traj.max() + 3, 16)
z_min, z_max = min(z_traj.min() - 3, -15), max(z_traj.max() + 3, 12)

def update_plot(i):
    """Function to update the 3D plot during each frame of the animation.
    
    Clears previous frame, draws continuous trajectory line, and highlights
    current position with a prominent scatter sphere (s=100, red).
    """
    ax.clear()
    
    # 1. Plot historical trajectory up to frame i
    if i > 0:
        ax.plot(x_traj[:i+1], y_traj[:i+1], z_traj[:i+1], 
                color='royalblue', linewidth=2.0, alpha=0.85, label="Surge Trajectory")
        
    # 2. Add moving sphere at the current position (red dot, s=100) exactly as in Cell 9
    ax.scatter(x_traj[i], y_traj[i], z_traj[i], color='red', s=100, label=f"Current State (Iter {i+1})")
    
    # 3. Add origin reference point (0, 0, 0)
    ax.scatter([0], [0], [0], color='black', marker='x', s=60, label="Baseline (0,0,0)")
    
    # 4. Set labels, limits, and title
    ax.set_title(f"3D Animation Simulation: Ramadan Commodity Surges (Frame {i+1}/{N_FRAMES})", fontsize=11, fontweight='bold')
    ax.set_xlabel('Rice Surge (%)', fontsize=10, labelpad=8)
    ax.set_ylabel('Lentils Surge (%)', fontsize=10, labelpad=8)
    ax.set_zlabel('Palm Oil Surge (%)', fontsize=10, labelpad=8)
    
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_zlim(z_min, z_max)
    
    # 5. Dynamic smooth camera rotation for visual depth
    ax.view_init(elev=22, azim=45 + i * 2.2)
    ax.legend(loc='upper left', fontsize=8)

print(f"Creating FuncAnimation with {N_FRAMES} frames, interval=100ms...")
ani = animation.FuncAnimation(fig, update_plot, frames=N_FRAMES, interval=100)

# Save animation as GIF using Pillow writer
anim_gif_path = FIGURES_DIR / "ramadan_surge_3d_animation.gif"
print(f"Saving 3D animation to: {anim_gif_path.name}...")
ani.save(anim_gif_path, writer='pillow', fps=12)
print("3D Animation GIF successfully saved!")

# Also save a static high-resolution frame of the complete trajectory
fig_static = plt.figure(figsize=(10, 8))
ax_static = fig_static.add_subplot(111, projection='3d')
ax_static.plot(x_traj, y_traj, z_traj, color='royalblue', linewidth=2.2, alpha=0.85, label="Full 3D Simulation Trajectory")
ax_static.scatter(x_traj[0], y_traj[0], z_traj[0], color='green', s=120, marker='o', label="Start Point")
ax_static.scatter(x_traj[-1], y_traj[-1], z_traj[-1], color='red', s=130, marker='*', label="End Point")
ax_static.scatter([0], [0], [0], color='black', marker='x', s=80, label="Zero Surge Baseline")

# Draw 10% risk threshold reference planes
xx, yy = np.meshgrid(np.linspace(x_min, x_max, 10), np.linspace(y_min, y_max, 10))
ax_static.plot_surface(xx, yy, np.full_like(xx, 10.0), alpha=0.15, color='orange')

ax_static.set_title("3D Trajectory Simulation: Ramadan Commodity Price Surges\n(Rice vs. Lentils vs. Palm Oil)", fontsize=12, fontweight='bold')
ax_static.set_xlabel('Rice Surge (%)', fontsize=10, labelpad=8)
ax_static.set_ylabel('Lentils Surge (%)', fontsize=10, labelpad=8)
ax_static.set_zlabel('Palm Oil Surge (%)', fontsize=10, labelpad=8)
ax_static.set_xlim(x_min, x_max)
ax_static.set_ylim(y_min, y_max)
ax_static.set_zlim(z_min, z_max)
ax_static.view_init(elev=24, azim=55)
ax_static.legend(loc='upper left', fontsize=9)
plt.tight_layout()

static_frame_path = FIGURES_DIR / "ramadan_surge_3d_simulation_frame.png"
fig_static.savefig(static_frame_path, dpi=250)
plt.close(fig_static)
plt.close(fig)
print(f"Saved Static 3D Simulation Frame to: {static_frame_path.name}")


# ==============================================================================
# SECTION 5: SAVE SUMMARY METRICS AND RESULTS CSV
# ==============================================================================
summary_df = pd.DataFrame(day4_results)
summary_csv_path = OUTPUTS_DIR / "monte_carlo_convergence_summary.csv"
summary_df.to_csv(summary_csv_path, index=False)
print(f"\nSaved Convergence Summary to: {summary_csv_path.name}")

print("\n" + "=" * 80)
print("MONTE CARLO AND 3D SIMULATION EXECUTION COMPLETED SUCCESSFULLY!")
print(f"Generated Artifacts:")
print(f"  1. {fig_real_freq_path}")
print(f"  2. {fig_density_path}")
print(f"  3. {fig_conv_path}")
print(f"  4. {anim_gif_path}")
print(f"  5. {static_frame_path}")
print(f"  6. {summary_csv_path}")
print("=" * 80)
