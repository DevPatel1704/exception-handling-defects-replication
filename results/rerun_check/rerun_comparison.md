# Check R8: fresh-clone rerun vs. committed results

Models compared: 45; max |Δ optimism-reduced R²| = 0.0000; max |Δ apparent R²| = 0.0000; identical final formulas: 45/45; identical significant predictors: 45/45.
Rule R8 (tolerance ±0.005 R²): **0 result(s) flagged**.

| Model set | Models | max Δ R² (opt.-reduced) | max Δ R² (apparent) | Same formulas | Status |
|---|---:|---:|---:|---:|---|
| Reproduction (authors' data) | 9 | 0.0000 | 0.0000 | 9/9 | OK |
| hibernate-5.1 as released | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| hibernate-5.1 S1 | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| hibernate-5.1 strict labels | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.6.0 as released | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.6.0 S1 | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.6.0 strict labels | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.7.0 as released | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.7.0 S1 | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.7.0 strict labels | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.9.0 as released | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.9.0 S1 | 3 | 0.0000 | 0.0000 | 3/3 | OK |
| zookeeper-release-3.9.0 strict labels | 3 | 0.0000 | 0.0000 | 3/3 | OK |

| Other check | max abs. difference | Status |
|---|---:|---|
| R7 bootstrap BSFC - BASE | 0.0000 | OK |
| R7 bootstrap BSAP - BASE | 0.0000 | OK |
| RQ3 ZooKeeper 3.7.0 (12 learner x feature-set means) | 0.0000 | OK |
