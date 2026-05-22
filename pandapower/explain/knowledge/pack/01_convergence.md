# Convergence Failures

## Keywords
converged, convergence, loadflow, runpp, not converged, iterations, LoadflowNotConverged, diverge, singular, matrix, jacobian, newton, raphson

## What it means
`LoadflowNotConverged` means the Newton-Raphson solver could not balance power within the
allowed iterations. This is ALWAYS a network modelling problem — pandapower's solver is correct.
The network is either electrically infeasible, poorly initialised, or severely overloaded.

## Diagnostic — run this first
```python
pp.diagnostic(net)
# Returns a dict. Check these keys in priority order:
# "no_ext_grid"                   → missing slack bus (most common)
# "disconnected_elements"         → buses/lines not connected to ext_grid
# "overload"                      → load > line/transformer capacity
# "wrong_switch_configuration"    → open switches isolating part of network
# "invalid_values"                → NaN, negative indices, wrong types
# "nominal_voltages_mismatch"     → transformer voltage levels don't match buses
# "implausible_impedance_values"  → near-zero line impedance (causes singularity)
```

## Cause 1: No external grid (slack bus) — most common
Every network needs exactly one `ext_grid` to set the voltage reference and balance power.
```python
# Add to the highest-voltage bus (slack bus)
pp.create_ext_grid(net, bus=hv_bus, vm_pu=1.02, va_degree=0.0)
```

## Cause 2: Overloaded network
Total demanded power far exceeds what the transformer/lines can deliver.
Symptoms: `pp.diagnostic(net)` returns `"overload": True`.
Check: `net.load.p_mw.sum()` vs transformer `sn_mva`.
Fix: scale loads to realistic values, or upgrade the transformer std_type.
```python
# Scale all loads to 50% to confirm overload is the issue:
net.load['scaling'] = 0.5
pp.runpp(net)   # if this converges, overload was the cause
```

## Cause 3: Disconnected elements / network islands
A bus with no path to the ext_grid causes a singular Jacobian matrix.
Symptoms: warning "Matrix is exactly singular" or "invalid value encountered in divide".
```python
pp.diagnostic(net)  # → "disconnected_elements" lists affected buses
# Fix: connect the bus with a line, or remove the isolated element
```

## Cause 4: Wrong initialisation
Flat start (all voltages = 1∠0°) can fail for large or heavily-loaded networks.
Try DC pre-solve or previous-results init:
```python
pp.runpp(net, init="dc")          # use DC loadflow as starting point
pp.runpp(net, init="results")     # reuse last known solution
```

## Cause 5: Voltage angle calculation mismatch
For sub-70 kV networks pandapower ignores voltage angles by default.
For HV networks (>70 kV) it calculates them. Mixing causes divergence.
```python
pp.runpp(net, calculate_voltage_angles=True)   # force on for HV networks
pp.runpp(net, calculate_voltage_angles=False)  # force off for MV/LV
```

## Cause 6: Wrong units (kW instead of MW)
pandapower uses MW, MVar, kV. Entering kW values (e.g. `p_mw=5000` meaning 5 MW)
creates a 1000× overload.
```python
# Wrong: p_mw=5000  (5,000 MW — an entire power plant)
# Right: p_mw=5.0   (5 MW)
print(net.load.p_mw)  # sanity-check all load values
```

## Cause 7: Algorithm-specific robustness
Newton-Raphson ("nr") is fast but sensitive. For difficult networks:
```python
pp.runpp(net, algorithm="iwamoto_nr")  # damped NR — slower but more robust
pp.runpp(net, algorithm="bfsw")        # backward/forward sweep — best for radial networks
pp.runpp(net, algorithm="gs", max_iteration=1000)  # Gauss-Seidel — slow but robust
```

## Quick checklist
- [ ] `len(net.ext_grid) >= 1` — at least one slack bus
- [ ] `net.load.p_mw.sum() < transformer sn_mva * N` — load within capacity
- [ ] All buses reachable from ext_grid via closed switches/lines
- [ ] Load values are in MW (not kW): `net.load.p_mw.max() < 10000`
- [ ] No NaN: `net.load.p_mw.isna().any()` should be False
