# Check R7: bootstrap 95% interval of the R2 increase over BASE

1000 resamples of 404 files (seed 2018); final simplified formulas refit on each resample; apparent Nagelkerke R2.
Observed (apparent) R2: BASE 0.261, BSFC 0.305, BSAP 0.284.

| Comparison | Observed increase | 95% interval | Resamples with increase > 0 | Interval includes 0 |
|---|---:|---|---:|:-:|
| BSFC - BASE | +0.043 | [-0.002, +0.110] | 96.6% | yes |
| BSAP - BASE | +0.022 | [-0.017, +0.086] | 82.2% | yes |

Decision rule R7: if an interval includes 0, that Hibernate result is downgraded from Moderate to Weak.
