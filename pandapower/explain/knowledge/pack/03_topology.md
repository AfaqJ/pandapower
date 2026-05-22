# Topology Errors

## Keywords
topology, disconnected, isolated, island, bus, switch, open, closed, connected, ext_grid, path, network, subnet, missing, NoExtGrid

## What it means
Topology errors mean the network graph has buses not connected to an external grid.
Every bus needs a path to the slack bus (`ext_grid`) via closed switches, lines, and
transformers. An isolated bus has no current path and causes a singular Jacobian.

## Diagnostic
```python
pp.diagnostic(net)
# → "disconnected_elements": {'buses': [3, 7], 'lines': [2]}
#    Lists every bus and element with no path to the ext_grid.
# → "no_ext_grid": True — missing slack bus entirely
# → "wrong_switch_configuration": True — open switches isolate sections
```

## Cause 1: Bus created but not connected
The most common mistake: calling `pp.create_bus()` without adding a line/trafo to it.
```python
# Wrong: orphan bus
bus = pp.create_bus(net, vn_kv=20.0, name="MV Bus")
# (no line connecting it to anything)

# Right: connect it immediately
bus = pp.create_bus(net, vn_kv=20.0, name="MV Bus")
pp.create_line(net, from_bus=existing_bus, to_bus=bus, length_km=2.0,
               std_type="NA2XS2Y 1x240 RM/25 12/20 kV")
```

## Cause 2: Open switch isolating a section
A bus-bus switch with `closed=False` cuts a section off from the grid.
```python
# Check for open switches:
print(net.switch[~net.switch.closed])

# Close all switches temporarily to test convergence:
net.switch['closed'] = True
pp.runpp(net)  # if this converges, a switch state was the problem
```

## Cause 3: Missing transformer between voltage levels
Without a transformer, HV and MV buses are electrically disconnected.
```python
# Every voltage-level boundary needs a trafo:
pp.create_transformer(net, hv_bus=hv_bus, lv_bus=mv_bus,
                      std_type="40 MVA 110/20 kV")
```

## Cause 4: Line connected to non-existent bus
If `from_bus` or `to_bus` references a bus index that doesn't exist,
the line is silently ignored, leaving the downstream bus disconnected.
```python
all_buses = set(net.bus.index)
bad_lines = net.line[
    ~net.line.from_bus.isin(all_buses) | ~net.line.to_bus.isin(all_buses)
]
print("Lines with missing bus references:", bad_lines)
```

## Cause 5: No external grid at all
```python
# Fix — connect to the highest-voltage bus:
pp.create_ext_grid(net, bus=hv_bus, vm_pu=1.02, va_degree=0.0)
```

## Quick checklist
- [ ] `len(net.ext_grid) >= 1` — at least one slack bus exists
- [ ] Every bus with a load is reachable from an ext_grid via lines/trafos
- [ ] All switches that should be closed have `closed=True`
- [ ] `pp.diagnostic(net).get("disconnected_elements")` returns empty
- [ ] Every voltage level transition has a transformer
