# Load and Generator Errors

## Keywords
load, generator, gen, sgen, power, reactive, p_mw, q_mvar, sign, reference, WrongReferenceSystem, overload, scaling, units, kw, mw, voltage, controlling, multiple

## What it means
These errors relate to how loads and generators are defined. pandapower uses the
**consumer convention**: positive `p_mw` means consuming power, positive `q_mvar`
means absorbing reactive power (underexcited). Getting the sign or units wrong is common.

## Diagnostic
```python
pp.diagnostic(net)
# → "wrong_reference_system":                  negative loads or wrong signs
# → "multiple_voltage_controlling_elements":   ext_grid + gen on same bus
# → "overload":                                total load > total generation capacity
```

## Cause 1: Wrong units — kW entered as MW (most common mistake)
pandapower uses MW and MVar. Entering a value in kW creates a 1000× overload.
```python
# Wrong: 5 kW load entered as MW
pp.create_load(net, bus=0, p_mw=5000)   # means 5,000 MW — a power station!

# Right:
pp.create_load(net, bus=0, p_mw=5.0)    # 5 MW
# Or convert:
pp.create_load(net, bus=0, p_mw=5000/1000)  # 5 kW → 5.0 MW
```

## Cause 2: Total load exceeds transformer/line capacity
If `net.load.p_mw.sum()` far exceeds the transformer's `sn_mva`, the solver diverges.
```python
print(f"Total load : {net.load.p_mw.sum():.2f} MW")
print(f"Trafo rated: {net.trafo.sn_mva.sum():.2f} MVA")
# Rule of thumb: load should be < 80% of transformer rating for stable operation
```

## Cause 3: Negative load (wrong sign convention)
Loads must have `p_mw >= 0`. A negative load is interpreted as generation.
Use `sgen` or `gen` for generating elements.
```python
# Wrong: negative load to represent a solar panel
pp.create_load(net, bus=0, p_mw=-1.5)   # treated as source — confuses solver

# Right:
pp.create_sgen(net, bus=0, p_mw=1.5, q_mvar=0.0)  # static generator (PQ)
pp.create_gen(net, bus=0, p_mw=1.5, vm_pu=1.0)     # generator with voltage control
```

## Cause 4: Multiple voltage-controlling elements at one bus
An `ext_grid` and a `gen` (or two `gen` elements) at the same bus both try to set
voltage. This causes a conflict: `multiple_voltage_controlling_elements_per_bus`.
```python
# Check:
pp.diagnostic(net)  # → "multiple_voltage_controlling_elements"

# Fix: replace gen with sgen (no voltage control) at that bus:
# Delete the gen and re-add as sgen:
net.gen.drop(conflict_idx, inplace=True)
pp.create_sgen(net, bus=bus_idx, p_mw=1.0, q_mvar=0.0)
```

## Cause 5: `scaling` factor set to zero
`net.load['scaling'] = 0` multiplies all loads by zero — network has no load,
which can cause unrealistic results (not a convergence failure, but misleading).
```python
# Check:
print(net.load[['p_mw', 'scaling']])
# Reset:
net.load['scaling'] = 1.0
```

## Quick checklist
- [ ] `net.load.p_mw.max() < 10_000` — no accidentally large MW values (check for kW/MW confusion)
- [ ] `(net.load.p_mw < 0).any()` → False (use sgen for generation)
- [ ] `net.load.p_mw.sum() < net.trafo.sn_mva.sum()` — load within transformer rating
- [ ] Only one voltage-controlling element (ext_grid or gen) per bus
- [ ] `net.load['scaling'].min() > 0` — scaling not accidentally zeroed
