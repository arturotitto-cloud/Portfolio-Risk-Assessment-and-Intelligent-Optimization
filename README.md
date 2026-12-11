# Portfolio Risk Lab

**Quantitative portfolio evaluation, risk analytics and evidence-based allocation in Mexican pesos.**

A Python/Google Colab research project that translates an investment mandate into measurable risk constraints, evaluates a portfolio using quantitative and fundamental evidence, and compares candidate allocations with chronological validation. Designed as a decision-support tool, not an automated trading system.

## Study overview

| Reporting currency | Illustrative universe | Historical sample | Walk-forward test |
|---|---:|---:|---:|
| MXN | 14 USD-quoted positions | 449 daily returns | 284 sessions |

Reference valuation: **9 December 2026**. The public demonstration uses arbitrary whole-share quantities and an illustrative capital of MXN 147,381.68; it does not contain personal share quantities. SPY is the benchmark, converted to MXN.

## Analysis workflow

| Module | Client purpose | Main outputs |
|---|---|---|
| 01 · Investment mandate & data engineering | Translate preferences into constraints; value positions consistently in MXN. | Data coverage, holdings, returns and audit |
| 02 · Risk and risk-free benchmark | Quantify losses, performance, concentration and model calibration. | CAGR, Sharpe, Sortino, VaR/ES, EWMA/GARCH, Christoffersen |
| 03 · Fundamental analysis | Compare company quality and valuation against illustrative peers. | Current ratios, factor scores and coverage |
| 04 · Macro and geopolitical exposure | Estimate historical associations with market and economic variables. | HAC regressions, Holm-adjusted p-values, stress sensitivities |
| 05 · Allocation optimization | Generate whole-share candidates under financial and operational constraints. | Ledoit–Wolf, minimum variance, risk parity, fundamental objective |
| 06 · Scenario simulation | Assess horizon-specific terminal and drawdown risks. | Block bootstrap, three explicit drift/volatility assumptions, Monte Carlo intervals |
| 07 · Walk-forward validation | Test quantitative allocation rules on later observations. | Net wealth curves, weights, trading costs and temporal audit |
| 08 · Decision dashboard | Explain what the evidence supports and what it does not. | Six-panel dashboard, dynamic conclusions, ZIP of results |

[Open the self-contained notebook](Portfolio_Risk_Lab_MXN.ipynb). An optional ML experiment is disabled by default; it does not feed operational decisions.

## Selected findings

Illustrative public allocation, recalculated from the real observations and current fundamental score snapshot of the prior live run. All historical portfolio figures use retrospective constant weights, not realized account returns.

| Indicator | Starting allocation | Integrated candidate |
|---|---:|---:|
| Annual shrinkage volatility | 27.02% | 22.90% |
| Daily VaR (95%) | 2.52% | 2.12% |
| Daily Expected Shortfall (95%) | 4.01% | 3.40% |
| Historical maximum drawdown | −23.30% | −19.02% |
| Heuristic fundamental signal (0–100) | 59.42 | 60.40 |
| Base-case probability of terminal loss >15% | 14.93% | 10.20% |
| Base-case probability of drawdown >25% | 27.70% | 13.77% |

The integrated candidate reduces estimated risk and improves the score, but **neither allocation passes both base-case risk limits** (10% per event, one year). The result is conditional on assumed scenario drifts and volatility, not a forecast. No automatic execution is justified.

### Walk-forward validation

| Strategy | Cumulative return (MXN) | Annual volatility | Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| Equal-weight buy and hold | 22.77% | 49.37% | 0.476 | −44.98% |
| Equal weight, rebalanced | 21.54% | 28.19% | 0.513 | −24.26% |
| **SPY** | 18.00% | 17.31% | **0.540** | −9.90% |
| Risk parity | 6.69% | 23.05% | 0.067 | −19.26% |
| Minimum variance | −5.65% | 20.13% | −0.497 | −18.47% |

SPY had the highest observed Sharpe on 284 out-of-sample sessions (23 October 2025–9 December 2026). Quantitative allocation rules use 126-session rolling training, 21-session rebalancing, a one-session execution lag and illustrative 20 bps per purchase or sale. This comparison uses fractional theoretical holdings and excludes current fundamentals from historical decisions. It does not validate the integrated fundamental candidate.

![Walk-forward results](reference_results/walk_forward_wealth.png)

### Client dashboard

![Six-panel dashboard](reference_results/dashboard_final.png)

[Read the automatic conclusions (Spanish)](reference_results/conclusiones.md) · [Reference tables and audit](reference_results/)

### Presentation

[Download the editable 25-slide results presentation (PowerPoint)](presentation/Portfolio_Risk_Lab.pptx). It introduces the business problem, methodology, findings, operational constraints and model-validation limitations for a technical or general audience.

## Mathematical approach

- Portfolio variance: `w.T @ Sigma @ w`, with Ledoit–Wolf covariance regularization; relative variance contribution `w_i * (Sigma @ w)_i / variance`.
- Fundamental objective: minimize `variance(w)/variance(w_current) - gamma * dot(w, F)` where `F` is a centered, coverage-aware score. Gamma is a sensitivity parameter, not a fitted expected return.
- Whole-share local search enforces budget, fees, turnover, cash and individual caps; local optimality is not global optimality.
- VaR and Expected Shortfall describe tail risk; binomial and Christoffersen tests assess VaR forecasts. Scenario paths use centered block-resampled log returns with explicit drift assumptions.
- HAC regressions and Holm correction control inference limitations; associations do not establish causation.

## Reproduce the analysis

### Google Colab

Open `Portfolio_Risk_Lab_MXN.ipynb` in Colab (File → Upload notebook, or File → Open notebook → GitHub once this repository is published). Select Runtime → Run all. The first code cell installs live-data dependencies. Edit `CANTIDADES`, `HORIZONTE`, loss thresholds, and optional `MINIMUM_SHARES` to specify another supported portfolio. The benchmark SPY and FX ticker must be separate from the holdings. No historical ZIP or Excel upload is required. Internet access is needed. Generated reports are downloaded as a ZIP.

### Local Jupyter

Use Python 3.11 or 3.12:

```bash
python -m pip install -r requirements.txt
jupyter lab Portfolio_Risk_Lab_MXN.ipynb
```

Run all cells sequentially. The notebook is also usable in a local Jupyter kernel without Colab; the output ZIP is written to the working directory. To run offline computational tests:

```bash
python -m pytest -q
```

The GitHub Actions workflow runs unit tests without contacting financial providers. Live availability, vendor terms and data revisions are separate concerns. For Banxico, optionally store a token as the `BANXICO_TOKEN` environment variable or Colab secret. No credentials are needed for the FRED fallback.

## Data sources and methods

- [Yahoo Finance](https://finance.yahoo.com/) via [yfinance](https://github.com/ranaroussi/yfinance): prices, FX, current company fundamentals and peers; provider snapshots are not independently audited. Raw market histories are not redistributed.
- [FRED](https://fred.stlouisfed.org/): DGS10, VIXCLS, CPIAUCSL, UNRATE, DCOILWTICO, DEXMXUS and [INTGSTMXM193N](https://fred.stlouisfed.org/series/INTGSTMXM193N), monthly government yield proxy.
- [Banxico SIE API](https://www.banxico.org.mx/SieAPIRest/swagger/index.html): SF43936 (28-day CETES); optional token.
- Caldara, D. & Iacoviello, M. (2022). Measuring Geopolitical Risk. *American Economic Review*, 112(4), 1194–1225. [DOI: 10.1257/aer.20191823](https://doi.org/10.1257/aer.20191823) · [GPR data](https://www.matteoiacoviello.com/gpr.htm).
- Markowitz, H. (1952). Portfolio Selection. *Journal of Finance*, 7(1), 77–91. [DOI: 10.1111/j.1540-6261.1952.tb01525.x](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x).
- Ledoit, O. & Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. *Journal of Multivariate Analysis*, 88(2), 365–411. [DOI: 10.1016/S0047-259X(03)00096-4](https://doi.org/10.1016/S0047-259X(03)00096-4).
- Christoffersen, P. F. (1998). Evaluating interval forecasts. *International Economic Review*, 39(4), 841–862. [DOI: 10.2307/2527341](https://doi.org/10.2307/2527341).

## Project structure

```text
Portfolio-Risk-Lab/
├── Portfolio_Risk_Lab_MXN.ipynb
├── requirements.txt
├── tests/test_notebook.py
├── .github/workflows/tests.yml
├── presentation/Portfolio_Risk_Lab.pptx
├── reference_results/
├── README.md
└── .gitignore
```

## Scope and limitations

Research and portfolio demonstration, not financial advice or a validated trading strategy. Current holdings are selected retrospectively; walk-forward uses fractional positions and hypothetical costs, with no taxes or actual spreads. The integrated score uses current, heuristic, provider-based fundamentals: no point-in-time validation or look-through ETF analysis. GPR and macro regressions are descriptive. Scenario returns are assumptions and long horizons extrapolate a short sample. FRED rate coverage is not confirmation of precise CETES returns or historical release vintages. The reference run reuses frozen real observations and peer scores, not new API calls; GARCH is implemented but was not re-estimated in this local reference run. The optional ML experiment is disabled and does not influence allocation.