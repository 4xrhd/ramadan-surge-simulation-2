# CSE 413: Simulation and Modeling - Final Project
## Simulation and Modeling of Ramadan Price Surges in Bangladesh Staples

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/4xrhd/ramadan-surge-simulation-2/blob/main/colab/CSE413_Final_Project_Ramadan_Surge_Simulation.ipynb)

**Course Code:** CSE 413  
**Academic Level/Term:** 4/1  
**Credit Hour:** 3  
**Course Teachers:**  
- Audity Ghosh, Lecturer, Department of Computer Science and Engineering, University of Information Technology and Sciences (UITS)  
- Afroja Ahmed Smrity, Lecturer, Department of Computer Science and Engineering, University of Information Technology and Sciences (UITS)  

---

## 1. Project Overview

This project models and simulates the retail price dynamics of staple food commodities (Coarse Rice, Masur Lentils, Palm Oil, and Wheat Flour) in Bangladesh around the lunar month of Ramadan. Using 20 years of monthly market records from the United Nations World Food Programme (2006–2026), the study examines seasonal volatility, conducts hypothesis testing on price surges, tests statistical distributions, models risk via Monte Carlo simulations, and visualizes multi-commodity phase trajectories in 3D space.

---

## 2. Core Methodology and Mathematical Framework

| Methodological Area | Theoretical Concepts | Implementation Details |
| :--- | :--- | :--- |
| **Vector & Time Series Analysis** | Scalar functions (`sin`, `cos`, `exp`, `log`, `abs`, `sqrt`, `round`), Vector operations (`max`, `min`, `mean`, `median`, `std`, `sum`, `prod`, `sort`, `len`, `argmax`, `argmin`) | Applied to 20-year monthly retail price series (Dhaka & National) to compute central tendencies, maximum historical surges, and logarithmic price changes. |
| **Multi-Commodity Matrix Operations** | Matrix types (`eye`, `zeros`, `ones`, `diag`, `fliplr`, `triu`, `tril`), Linear algebra (`shape`, `det`, `inv`, `rank`, `eig`, `poly`, `roots`), Matrix arithmetic (`+`, `-`, `dot`), Line graphs, Scatter plots, Heatmaps (`sns.heatmap`), 1x3 subplots bar charts | Evaluates 4x4 commodity return correlation matrices $A$ (Dhaka) and $B$ (National); verifies positive definiteness, eigenvalues, and characteristic polynomials; plots correlation heatmaps and matrix operation subplots. |
| **Probability Distributions** | Random number generation, Seed control (`seed(5)` vs non-seeded), Standard normal (`randn`), Parameterized normal (`normal(mean, std, N)`), Uniform distribution (`rand`), Real vs normalized frequency histograms | Demonstrates reproducibility via fixed seeds; fits empirical normal parameters to commodity surges; plots real frequency and normalized density histograms with black edge borders. |
| **Monte Carlo Risk Simulation** | Monte Carlo loop structure (`inside += 1`), ratio calculation (`p = inside / num_points`), Convergence testing ($N \in [1000, 5000, 10000, 50000]$) | Simulates future Ramadan surge exceedance risk ($P(\text{Surge} > 10\%)$); tracks empirical convergence toward the analytical normal probability across increasing sample sizes. |
| **One-Sample Hypothesis Testing** | Hypothesized mean ($H_0: \mu = 0$), `stats.ttest_1samp`, $\alpha = 0.05$ threshold, Bar plot with sample mean, error bar (`std`), and horizontal hypothesized line (`axhline`) | Tests whether average Ramadan price surge across commodities is significantly greater than zero ($t = 0.82, p = 0.4133 \implies \text{Fail to reject } H_0$). |
| **Two-Sample Hypothesis Testing** | `stats.ttest_ind(equal_var=True)`, Pooled variance ($s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}$), standard error, $df = n_1+n_2-2$, $95\%$ CI via `stats.t.interval`, Bar visualization (`capsize=5`) | Compares price returns during Ramadan flag months ($n_1 = 84$) against non-Ramadan months ($n_2 = 868$) ($t = -1.71, p = 0.0876 \implies \text{Fail to reject } H_0$). |
| **Goodness-of-Fit Testing** | Observed frequencies, Expected frequencies, $\chi^2 = \sum \frac{(O_i - E_i)^2}{E_i}$, $df = \text{len}(O) - 1$, critical value (`chi2.ppf`), p-value (`chi2.cdf`), Side-by-side bar plots (`width=0.4`) | Tests commodity surges against Normal and Uniform distributions ($\alpha = 0.05$). All 4 staples fail to reject the normal distribution ($p > 0.05$); all reject the uniform distribution ($p < 0.005$). |
| **3D Dynamic Phase Simulation** | `Axes3D`, `projection='3d'`, `FuncAnimation`, dynamic trajectory tracing, moving sphere indicator (`color='r', s=100`) | Animates joint multi-commodity price surge trajectory (Rice vs Lentils vs Palm Oil) in 3D phase space across simulation frames. |

---

## 3. Directory Layout

The repository is structured into focused directories separating execution environments, scripts, datasets, and generated outputs:

```
Simulation/
├── colab/                                                     # Google Colab environment
│   └── CSE413_Final_Project_Ramadan_Surge_Simulation.ipynb    # Interactive master notebook
│
├── other_files/                                               # Standalone Python scripts & tools
│   ├── data_pipeline.py                                       # Vector/matrix operations & surge extraction
│   ├── hypothesis_tests.py                                    # One-sample & two-sample t-tests
│   ├── chi_square_tests.py                                    # Chi-square goodness-of-fit testing
│   ├── monte_carlo_simulation.py                              # Monte Carlo simulation & 3D trajectory visualizer
│   └── generate_theory_pdf.py                                 # PDF guide builder script
│
├── data/                                                      # Datasets
│   ├── ramadan_surges_extracted.csv                           # Extracted empirical surge dataset (2006–2026)
│   ├── clean/                                                 # Cleaned monthly price series & imputation logs
│   └── raw/                                                   # Raw WFP Bangladesh market price records
│
├── outputs/                                                   # Generated deliverables & outputs
│   ├── CSE413_Theory_and_Concepts_Guide.pdf                   # Theoretical guide & formula reference
│   ├── chi_square_summary.csv                                 # Goodness-of-fit results table
│   ├── monte_carlo_convergence_summary.csv                    # Monte Carlo sample size convergence table
│   ├── one_sample_t_test.png                                  # One-sample t-test visualization
│   ├── two_sample_t_test.png                                  # Two-sample t-test visualization
│   └── figures/                                               # Generated plots, heatmaps, and 3D animation GIF
│
├── requirements.txt                                           # Python dependencies
├── README.md                                                  # Project documentation
└── .gitignore                                                 # Git exclusion rules
```

---

## 4. How to Run

### Option 1: Run in Google Colab (Zero Local Setup - 1 Click)
Click the badge below to open and run the notebook directly in Google Colab:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/4xrhd/ramadan-surge-simulation-2/blob/main/colab/CSE413_Final_Project_Ramadan_Surge_Simulation.ipynb)

In Colab, simply click **Runtime** > **Run all** (`Ctrl + F9`). The notebook automatically fetches the required datasets and runs seamlessly without requiring any external package installations.

### Option 2: Run the Interactive Master Notebook Locally
Open [`colab/CSE413_Final_Project_Ramadan_Surge_Simulation.ipynb`](colab/CSE413_Final_Project_Ramadan_Surge_Simulation.ipynb) in VS Code or Jupyter Notebook, select your Python kernel, and run all cells sequentially.

### Option 3: Run Individual Module Scripts
From the project root terminal:
```bash
# 1. Run Data Extraction & Matrix Pipeline
python other_files/data_pipeline.py

# 2. Run One-Sample & Two-Sample t-Tests
python other_files/hypothesis_tests.py

# 3. Run Chi-Square Goodness-of-Fit Tests
python other_files/chi_square_tests.py

# 4. Run Monte Carlo Simulation & 3D Visualizer
python other_files/monte_carlo_simulation.py

# 5. Build Theoretical Foundations & Concepts PDF Guide
python other_files/generate_theory_pdf.py
```
