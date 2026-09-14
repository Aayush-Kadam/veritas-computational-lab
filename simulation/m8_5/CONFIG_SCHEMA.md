# Configuration schema

Required domains are enforced by `MarketConfig.validate()`. Seeds and counts are positive;
`pi` lies strictly inside the unit interval; cost is nonnegative; capacity is positive;
mode, technology, distributions, and behavior names are enumerated. Distribution parameter
pairs mean `(low,high)`, `(log-mean,log-sd)`, `(shape,scale)`, or `(alpha,beta)` according
to the selected family. `initial_x` selects a static root or initializes adaptive dynamics.

The canonical machine-readable example is `configs/baseline.json`. The full serialized
dataclass is the run configuration and its sorted JSON hash is the reproducibility ID.
