# Week 10 Debugging Record

| Case | Problem | Cause | Correction |
|---|---|---|---|
| E3 Leakage | Validation information influences preprocessing | Scaler fitted before CV on all development rows, or on the entire dataset | Put StandardScaler inside the pipeline; fit on each CV training fold only |
| E4 Unfair comparison | Scores use different evidence | Different partitions/folds for candidates, or test scores used for selection | Reuse the fixed development partition, fold indices and scoring; reserve test for the final choice |
| E5 Metric meaning | Precision/recall or errors interpreted for the wrong class | Incorrect positive-label assumption | Document 0=legitimate and 1=spam; FP flags legitimate mail, FN misses spam |
| E6 Schema mismatch | Missing or reordered input features | New data do not follow training column names/order | Validate required features, align to saved order, restore missing real data rather than inventing values |
