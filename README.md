# End-to-End X-Ray ETL & Monte Carlo Detection Simulation Pipeline

An automated Python pipeline developed during undergraduate astrophysics research at the **University of Texas at Arlington** to process multi-observation Chandra X-ray Observatory datasets (`FITS`), remove background flares and contaminating sources, and run iterative Monte Carlo synthetic source simulations (`MARX` / `ISIS` / `CIAO`) to determine statistical detection thresholds.

## Overview & Business / Data Engineering Translation

In observational astrophysics—much like noisy industrial sensor analytics—distinguishing faint, true signals from background noise requires standardized data cleaning and synthetic injection testing. Prior to this script, reducing multiple telescope observations and running parameter sweeps required dozens of repetitive manual CLI steps per observation.

This pipeline automates the full workflow:
1. **Automated Ingestion & Normalization (ETL):** Unpacks raw observation archives, standardizes directory structures and permissions, and filters event tables by spatial coordinates and energy bands (`0.3–12.0 keV`).
2. **Anomaly & Background Filtering:** Identifies and masks contaminating point sources, extracts background light curves, and applies sigma-clipping (`lc_sigma_clip`) to strip temporal background flares via Good Time Intervals (GTIs).
3. **Multi-Observation Merging & Web Coordinate Parsing:** Reprojects and merges cleaned event files across multiple observation IDs (`reproject_obs`), extracts integrated spectra (`specextract`), and queries external astronomical coordinate services to convert sexagesimal coordinates into decimal degrees.
4. **Monte Carlo Synthetic Injection & Threshold Sweeps:** Iteratively injects simulated point sources (`Powerlaw` and `Blackbody` spectral models via `ISIS` and `MARX`) into real background fields across user-defined flux/temperature parameters and runs wavelet-based source detection (`wavdetect` across spatial scales `1, 2, 4, 8, 16`) to quantify detection significance ($\sigma$).

## Tech Stack
* **Language:** Python (2.7 legacy environment)
* **Scientific & Astronomy Tooling:** CIAO (`chandra_repro`, `dmcopy`, `dmextract`, `reproject_obs`, `specextract`, `wavdetect`), MARX (Monte Carlo ray-tracing), ISIS (Spectral modeling), DS9, FITS
* **Core Libraries:** `os`, `subprocess`, `tarfile`, `urllib`, `shutil`

## Repository Structure
* `multiple_marx_simulation.py` — Main interactive CLI pipeline orchestrating ingestion, filtering, merging, and iterative Monte Carlo simulation sweeps.

*Note: Execution requires a local installation of the Chandra Interactive Analysis of Observations (`CIAO`), `MARX`, and `ISIS` software suites along with raw Chandra observation archives.*
