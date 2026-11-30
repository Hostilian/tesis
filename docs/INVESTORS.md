# Space-Based Economic Intelligence: Institutional Investor Briefing
**Project: Space-Based Economic Intelligence (SBEI) Platform**  
**Version:** 4.0.0 (Institutional Pitch Edition)  
**Classification:** Confidential — For Y Combinator & Investment Partner Review  

> **Synthetic demonstration.** This pitch was written for the old demo dashboard. Its figures and claims are not thesis results. See `evidence.html` for what is supported.

---

## 1. Executive Summary
The Space-Based Economic Intelligence (SBEI) platform is a high-frequency, satellite-driven decision support system that translates Earth Observation (EO) reflectance bands, SAR backscatter, and low-light night-time lights radiance into institutional alpha. By combining unsupervised machine learning (Isolation Forest models) with macroeconomic indices, SBEI bypasses delayed government statistics to provide trade signals, supply chain telemetry, and compliance validation.

---

## 2. Statistical Edge & Signal Efficacy (Withdrawn)
This section listed correlation and accuracy figures from the old demo. They cannot be traced to data, code or a labelled sample, so they have been removed.

---

## 3. Vanguard Asset Overlay & Allocation Rules
SBEI translates spatial anomalies directly into liquid equity positions by layering signals onto core Vanguard index funds and sector ETFs:
1.  **Fund Screener**: Automatically rates funds (e.g., `VOO`, `VGT`, `VTI`) based on the four Vanguard Principles:
    *   **Goals**: Clear investment objectives.
    *   **Balance**: Allocation diversification.
    *   **Costs**: Hard expense ratio ceiling of **$0.20\%$** (flags expensive vehicles).
    *   **Discipline**: Minimum 3-year track record.
2.  **Dynamic Overlays**: Positions in resource producers (e.g., Albemarle `ALB`, SQM, Freeport-McMoRan `FCX`) are dynamically adjusted based on anomaly-derived volume proxies.

---

## 4. Institutional Risk Limits (CRO Ceiling)
To protect institutional capital from outlier volatility, the SBEI Portfolio Allocator enforces a strict risk limit checked by the Chief Risk Officer (CRO) module:
*   **$50 Million Hard Cap**: No individual fund or overlay allocation may exceed a simulated capital exposure of **$50,000,000 USD**.
*   **Escalation Protocol**: If a simulated allocation exceeds the $50M limit, the system triggers a flashing CRO limit warning, blocks the transaction queue, and marks the record with a `OVER_LIMIT_50M` risk flag in the exported Compliance JSON.

---

## 5. Commercialization Path & Series A Roadmap
The platform is poised for rapid commercialization targeting three key verticals:
1.  **Hedge Funds & Commodity Desks**: Subscription-based API endpoints delivering raw index matrices (NDVI/NDWI) and nowcasted supply volumes.
2.  **Defense & Intelligence Applications**: Tracking troop movements, border fortifications, and sanctions evasion (oil storage volumes, port throughput) using multi-sensor radar-optical fusion.
3.  **ESG Compliance Auditing**: Corporate supply chain verification for international firms to ensure zero-deforestation compliance (e.g., EU Deforestation Regulation compliance).

**Funding Goals**: Initiating a $2.5M Seed round (YC demo day) to expand the automated Sentinel-1/2 ETL pipeline, secure sovereign GEE computing nodes, and obtain enterprise API keys for commercial UN COMTRADE and Fred databases.
