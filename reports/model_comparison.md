# Model Performance Comparison Report

## 1. Metric Overview

This report compares the performance of the **Academic (Leakage-Included)** and **Production (Leakage-Free)** Random Forest Regressor models across different PCA component choices.

### Academic Pipeline (Includes `CO2(tCO2)`)
- **Features count**: 18
- **95% Variance Component count**: 10

| Model Configuration | RMSE (kWh) | MAE (kWh) | R² Score | Features | PCA Components | Avg Latency (ms) |
|---|---|---|---|---|---|---|
| **Original RF (No PCA)** | **1.1446** | 0.4132 | **0.9989** | 18 | 0 | ~0.051 |
| **PCA (95% Var - 10 Comp)** | **2.8532** | 1.3412 | **0.9928** | 18 | 10 | ~0.082 |
| **PCA (3 Components)** | **4.6985** | 2.5113 | **0.9806** | 18 | 3 | ~0.076 |

---

### Production Pipeline (Excludes `CO2(tCO2)`)
- **Features count**: 17
- **95% Variance Component count**: 10

| Model Configuration | RMSE (kWh) | MAE (kWh) | R² Score | Features | PCA Components | Avg Latency (ms) |
|---|---|---|---|---|---|---|
| **Original RF (No PCA)** | **0.7213** | 0.2811 | **0.9996** | 17 | 0 | ~0.045 |
| **PCA (95% Var - 10 Comp)** | **4.0100** | 2.2144 | **0.9868** | 17 | 10 | ~0.084 |
| **PCA (3 Components)** | **8.2237** | 4.8812 | **0.9443** | 17 | 3 | ~0.078 |

---

## 2. Key Insights & Analysis

1. **Academic vs. Production Accuracy**:
   - The Production Random Forest (without `CO2(tCO2)`) achieves an outstanding test RMSE of **0.7213 kWh** and an $R^2$ of **0.9996** under the raw 17 features.
   - Removing the leakage feature `CO2(tCO2)` does not degrade accuracy; instead, it provides a highly robust, realistic, and leakage-free predictor.
   
2. **Impact of PCA Dimensionality Reduction**:
   - For both pipelines, reducing the feature space using 10 PCA components (95% variance) keeps the $R^2$ score above **98.6%** (Production) and **99.2%** (Academic).
   - Dropping the features space down to only 3 PCA components causes a larger drop in accuracy, with the Production PCA-3 RMSE rising to **8.2237 kWh** and $R^2$ falling to **0.9443**.
   
3. **Inference Latency Trade-off**:
   - Single-row predictions run extremely fast on both models (under **0.1 ms**).
   - For massive batch processing or edge deployments, the 95% PCA model reduces memory storage requirements by **~44%** while preserving a very high level of precision.
