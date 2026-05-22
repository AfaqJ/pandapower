# Transformer Errors

## Keywords
trafo, transformer, hv, lv, voltage, kv, winding, tap, ratio, nominal, mismatch, std_type, sn_mva, vk_percent, vkr_percent, deviation, overloaded

## What it means
Transformer errors involve: voltage level mismatches, swapped HV/LV buses,
unknown std_type names, invalid tap positions, or the transformer being overloaded.
`pp.diagnostic()` catches most of these under `"nominal_voltages_mismatch"` and
`"deviation_from_std_type"`.

## Diagnostic
```python
pp.diagnostic(net)
# → "nominal_voltages_mismatch": transformer vn_hv_kv/vn_lv_kv doesn't match connected buses
# → "deviation_from_std_type":   parameters differ from the library std_type
```

## Cause 1: HV and LV buses swapped
`hv_bus` must be the HIGH voltage bus, `lv_bus` the LOW voltage bus. Swapping them
is the most common transformer mistake and causes incorrect ratio calculations.
```python
# Wrong:
pp.create_transformer(net, hv_bus=mv_bus, lv_bus=hv_bus, std_type="40 MVA 110/20 kV")

# Right: hv_bus connects to 110 kV side, lv_bus to 20 kV side
pp.create_transformer(net, hv_bus=hv_bus, lv_bus=mv_bus, std_type="40 MVA 110/20 kV")
```

## Cause 2: Bus voltage doesn't match std_type
The bus `vn_kv` must match the transformer's rated voltage on that side.
A `"40 MVA 110/20 kV"` transformer must connect to a ~110 kV bus on HV and ~20 kV on LV.
```python
# Check voltage match:
trafo = net.trafo.iloc[0]
hv_vn = net.bus.at[trafo.hv_bus, 'vn_kv']
lv_vn = net.bus.at[trafo.lv_bus, 'vn_kv']
print(f"Trafo: {trafo.vn_hv_kv}/{trafo.vn_lv_kv} kV | Buses: {hv_vn}/{lv_vn} kV")
# These pairs should match (within ~10%)
```

## Cause 3: Unknown or misspelled std_type
pandapower has a built-in transformer library. Misspelling crashes with a KeyError.
```python
# List all available transformer types:
pp.available_std_types(net, element='trafo')

# Common types for 110/20 kV:
# "40 MVA 110/20 kV", "25 MVA 110/20 kV", "63 MVA 110/20 kV"
# Common types for 20/0.4 kV (distribution):
# "0.25 MVA 20/0.4 kV", "0.4 MVA 20/0.4 kV", "0.63 MVA 20/0.4 kV"
```

## Cause 4: Transformer overloaded
If the load exceeds the transformer's `sn_mva` rating, the solver may diverge
or results will show loading > 100% in `net.res_trafo.loading_percent`.
```python
# Check transformer loading after successful run:
print(net.res_trafo[['loading_percent']])
# loading_percent > 100 means the transformer is overloaded

# Check: is total load within transformer rating?
print(f"Total load: {net.load.p_mw.sum():.1f} MW, Trafo rated: {net.trafo.sn_mva.sum():.1f} MVA")
```

## Cause 5: Invalid tap position
`tap_pos` must be within `[tap_min, tap_max]` of the std_type. Out-of-range tap
positions produce incorrect voltages and may cause divergence.
```python
# Reset to neutral tap:
net.trafo['tap_pos'] = net.trafo['tap_neutral']
```

## Quick checklist
- [ ] `hv_bus` has higher `vn_kv` than `lv_bus`
- [ ] Bus `vn_kv` matches transformer `vn_hv_kv` / `vn_lv_kv` (within ~10%)
- [ ] `std_type` name is in `pp.available_std_types(net, element='trafo')`
- [ ] `tap_min <= tap_pos <= tap_max`
- [ ] `net.load.p_mw.sum() < net.trafo.sn_mva.sum()` (load within transformer capacity)
