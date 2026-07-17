# Energy Optimization & Business Recommendations Report

## 1. Resolution of Target Leakage: CO₂ Emissions
During our complete project analysis, we identified that the `CO2(tCO2)` column has an almost perfect linear correlation with the target variable `Usage_kWh` (representing a constant conversion scalar of carbon emissions per kilowatt-hour consumed). 

* **The Leakage Threat**: In a real-world setting, carbon emissions are calculated *post-consumption* based on the electricity consumed. If `CO2(tCO2)` is passed as an input feature to forecast electricity usage, the model is effectively "cheating" by using a proxy of the target itself. In production, this would cause severe errors since CO₂ is not known in advance.
* **The Resolution**: We built a **leakage-free Production Pipeline** that drops `CO2(tCO2)` entirely. The model trains and forecasts using only real-world, forward-looking variables.
* **Business Impact**: This guarantees that our energy forecasts represent actual physical projections, preventing false assumptions and operational plan failures.

---

## 2. Memory-Constrained Edge Deployment Recommendation
For deployment on factory-floor edge gateways, IoT sensors, or microcontrollers:

1. **Model Compression via PCA**: 
   - Deploying our **95% Variance PCA Model (10 components)** reduces input storage size by **44.4%**.
   - This represents a massive saving in RAM utilization on embedded devices.
2. **Unified Pipeline Caching**:
   - The entire preprocessing, scaling, PCA, and model regression steps are compiled into a single `production_model.joblib` file.
   - This prevents preprocessing code replication on the edge device, eliminating source-of-truth discrepancies.
3. **Recommendation**: We recommend using the **10-Component PCA Production Pipeline** on edge devices. It saves memory space and processing steps while preserving an $R^2$ of **98.6%** (only a minor decrease from the baseline model).

---

## 3. Operational Energy Management Strategies
Based on our EDA findings (e.g. energy usage by hour and load type), we recommend the following load-shifting and peak-shaving strategies for the steel plant:

1. **Peak Demand Shifting**:
   - **EDA Pattern**: Energy usage spikes heavily during morning operational hours (peaking around **10:00 AM** at an average of ~60 kWh) and remains elevated throughout the midday shift.
   - **Strategy**: Shift heavy, non-time-sensitive melting or thermal cycles to off-peak hours (e.g., between **10:00 PM and 6:00 AM** when demand is at its lowest). This reduces grid peak surcharges.
2. **Reactive Power Correction (Power Factor)**:
   - **EDA Pattern**: PCA loading analysis shows that plant power factors (`Lagging_Current_Power_Factor` and `Leading_Current_Power_Factor`) contribute heavily to PC2. Low power factors cause high reactive currents, resulting in grid penalties.
   - **Strategy**: Install automated capacitor banks or active harmonic filters to stabilize power factor ratios above 0.95 during maximum load cycles, avoiding utility power factor penalties.
3. **Load Type Operations Scheduling**:
   - **EDA Pattern**: Max Load cycles consume over **3 times** more energy on average than Light Load cycles.
   - **Strategy**: Coordinate production scheduling so that Maximum Load tasks are run in batches rather than spread out continuously, maximizing heat retention in ovens and minimizing startup energy overhead.
