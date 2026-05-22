# OPF, Controller, and Algorithm Errors

## Keywords
opf, runopp, OPFNotConverged, optimal, controller, ControllerNotConverged, algorithm, AlgorithmUnknown, cost, gen_cost, poly_cost, pwl_cost, constraint, timeseries

## 1. OPFNotConverged (Optimal Power Flow)

### What it means
`pp.runopp(net)` failed to find a cost-optimal dispatch. Unlike `runpp`, the OPF
has additional constraints (generator limits, cost curves, line limits) that can
make it infeasible even when a plain power flow converges.

### Most common causes

**Missing cost functions** — `runopp` requires every generator and external grid
to have a cost entry. Without it, the OPF problem is ill-defined.
```python
# Check which elements are missing costs:
print("Gens without cost:", set(net.gen.index) - set(net.poly_cost[net.poly_cost.et=='gen'].element))
print("Ext grids without cost:", set(net.ext_grid.index) - set(net.poly_cost[net.poly_cost.et=='ext_grid'].element))

# Add polynomial cost (quadratic: a*P^2 + b*P + c):
pp.create_poly_cost(net, element=0, et='ext_grid', cp1_eur_per_mw=1.0)
pp.create_poly_cost(net, element=0, et='gen', cp1_eur_per_mw=10.0)
```

**Infeasible constraints** — generator min/max limits or line thermal limits
make the problem have no feasible solution.
```python
# Relax generator limits to test feasibility:
net.gen['max_p_mw'] = 9999
net.gen['min_p_mw'] = 0
pp.runopp(net)  # if this converges, a limit was too tight
```

**No voltage limits on buses** — `runopp` may require `max_vm_pu` / `min_vm_pu`
on `net.bus` to be set.
```python
net.bus['max_vm_pu'] = 1.05
net.bus['min_vm_pu'] = 0.95
```

## 2. ControllerNotConverged

### What it means
A controller (e.g., tap changer, voltage regulator) could not reach its target
setpoint within the allowed number of outer iterations.

### Most common causes
```python
# Increase outer loop iterations:
pp.runpp(net, max_iteration=50)  # default is 10 for controllers

# Check controller targets vs. physical network limits:
for ctrl in net.controller.object:
    print(ctrl)
```

## 3. AlgorithmUnknown

### What it means
The `algorithm` parameter passed to `pp.runpp()` is not one of the valid options.

### Valid algorithms
```python
# Valid options for pp.runpp(net, algorithm=...):
# "nr"          — Newton-Raphson (default, fast)
# "iwamoto_nr"  — Damped Newton-Raphson (more robust, slower)
# "bfsw"        — Backward/Forward Sweep (best for radial networks)
# "gs"          — Gauss-Seidel (very slow but robust)
# "fdbx"        — Fast Decoupled XB
# "fdxb"        — Fast Decoupled BX
pp.runpp(net, algorithm="iwamoto_nr")  # if "nr" keeps failing
```

## 4. UserWarning — no reference bus / multiple slack buses

```
UserWarning: No reference bus is available. Either add an ext_grid...
```
This warning is raised when `net.ext_grid` is empty. The power flow will fail.
```python
pp.create_ext_grid(net, bus=hv_bus, vm_pu=1.0)
```

## Quick checklist for OPF
- [ ] Every `gen` and `ext_grid` has a `poly_cost` or `pwl_cost` entry
- [ ] `net.bus` has `max_vm_pu` and `min_vm_pu` set
- [ ] Generator `max_p_mw >= min_p_mw` and `max_p_mw >= 0`
- [ ] Total `max_p_mw` of all generators covers total load demand
- [ ] `pp.runpp(net)` converges before attempting `pp.runopp(net)`
