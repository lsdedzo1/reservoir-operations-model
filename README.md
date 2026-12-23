# Reservoir operations model

A reproducible daily water-balance and allocation-policy experiment inspired by environmental systems engineering.

## Decision question
How do municipal-first and proportional shortage sharing compare under normal and drought inflows?

## Model
All flows and storage are in million cubic meters (Mm³); timestep = one day. Synthetic inputs represent seasonal inflow and irrigation demand. Storage balance:

`S[t+1] = S[t] + I[t] - E[t] - R_m[t] - R_i[t] - spill[t]`

The model starts at 90 Mm³, with 120 Mm³ capacity and a 20 Mm³ operating reserve. Evaporation can draw storage below the reserve; discretionary releases cannot. Both policies use the same inflow and demand series.

- **Priority:** meet municipal demand first.
- **Proportional:** share available water in proportion to demand.

Metrics include daily full-demand reliability, volumetric supply fraction and cumulative shortage. Daily mass balance is tested.

## Run
Python 3.10+; no external dependencies.

```sh
python model.py
python model.py --csv drought_daily.csv
python -m unittest -v
```

## Interpretation
Compare reliability and volumetric supply together: a sector can experience frequent small deficits but still receive a large share of its demand. The policy determines who bears shortages; it does not create new water.

## Example results

In the dry scenario, municipal-first delivery supplies 80.4% of municipal demand and 23.8% of irrigation demand by volume. Proportional sharing supplies 57.1% and 55.3%, respectively. Total shortages are essentially unchanged (~319 Mm³), but their distribution changes.

## Limitations
Synthetic illustrative data, not an actual reservoir or operating recommendation. No calibrated hydrology, forecast uncertainty, environmental release constraint, or interannual storage carryover. A real study would add these constraints and test multiple inflow sequences.
