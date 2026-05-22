# Invalid Values and NaN

## Keywords
invalid, nan, none, negative, index, dtype, type, value, zero, infinite, inf, missing, undefined, InvalidValues

## What it means
`pp.diagnostic()` → `"invalid_values"` means one or more network elements have parameters
that violate pandapower's type or range constraints. This can silently produce NaN results
or cause the solver to fail with a cryptic error.

## Diagnostic
```python
diag = pp.diagnostic(net, report_style='detailed')
# The returned dict key "invalid_values" contains violating elements.
```

## Cause 1: NaN in p_mw, q_mvar, or vn_kv
NaN propagates through the Jacobian and the solver diverges immediately.
```python
# Find NaN loads:
print(net.load[net.load['p_mw'].isna()])

# Fix: fill with zero or remove the element
net.load['p_mw'] = net.load['p_mw'].fillna(0.0)
```

## Cause 2: Negative active power on a load
pandapower uses consumer convention: loads must have `p_mw >= 0`.
A negative load means generation — use `sgen` instead.
```python
# Wrong: load with p_mw = -5 (means generating 5 MW)
# Right:
pp.create_sgen(net, bus=0, p_mw=5.0)   # static generator
```

## Cause 3: Non-existent bus index
Connecting an element to a bus index that does not exist causes a MissingBusIndices error.
```python
# Check for dangling bus references:
all_bus_idx = set(net.bus.index)
for table in ['load', 'trafo', 'ext_grid', 'gen', 'sgen']:
    df = getattr(net, table)
    if df.empty:
        continue
    bus_cols = [c for c in df.columns if 'bus' in c]
    for col in bus_cols:
        bad = df[~df[col].isin(all_bus_idx)]
        if not bad.empty:
            print(f"net.{table}['{col}'] references missing buses:", bad.index.tolist())
```

## Cause 4: Zero or near-zero line impedance (singular Jacobian)
A line with `r_ohm_per_km=0` and `x_ohm_per_km=0` creates a short-circuit
that makes the Jacobian matrix singular.
```python
# Check:
print(net.line[(net.line.r_ohm_per_km == 0) & (net.line.x_ohm_per_km == 0)])
# Fix: use a non-zero std_type or add minimal impedance:
net.line.at[bad_idx, 'r_ohm_per_km'] = 0.001
```

## Cause 5: Wrong reference system (WrongReferenceSystem)
`pp.diagnostic()` → `"wrong_reference_system"` means loads, sgens, or gens use
the wrong sign convention. All values should be in the consumer system (positive = consuming).
```python
# Quick check:
print("Loads with negative p_mw:", net.load[net.load.p_mw < 0])
print("Sgens with negative p_mw:", net.sgen[net.sgen.p_mw < 0])
```

## Quick checklist
- [ ] `net.load.p_mw.isna().any()` → False
- [ ] `(net.load.p_mw < 0).any()` → False (use sgen for generation)
- [ ] `(net.line.r_ohm_per_km == 0).any()` → False
- [ ] All bus indices in `net.load.bus`, `net.line.from_bus`, etc. exist in `net.bus.index`
- [ ] `net.bus.vn_kv.min() > 0` → all voltage levels positive


Rememebr dont do this 

