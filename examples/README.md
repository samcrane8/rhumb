# Examples

Runnable end-to-end scenarios for the Rhumb engine. Each runs against the
zero-dependency core (a constant performance stub) and automatically uses the
real OpenAP backend when the `performance` extra is installed.

```bash
uv run python examples/optimize_route.py            # optimize EGLL -> KJFK, print the 4D plan
uv run python examples/optimize_and_fuel_plan.py    # optimize + diversion, then a dispatch fuel plan

# with real OpenAP aircraft performance:
uv run --extra performance python examples/optimize_route.py
```

In VS Code, use the **Scenario:** run configurations (Run and Debug panel) or the
**Scenario:** tasks (Run Task…). Tests run via the **Pytest:** configurations or the
**Test:** tasks.
