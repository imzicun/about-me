# Engineering tools

All functions are deterministic and return structured ToolResult objects with inputs, outputs, assumptions and units.

| Tool | Purpose | Key limitation |
|---|---|---|
| voltage_divider | Ideal unloaded resistor divider | Does not model loading, tolerance, temperature or power rating |
| first_order_step_response | Continuous-time first-order unit-step response | Not a general transfer-function solver |
| signal_analysis | RMS, mean, peak-to-peak and dominant FFT frequency | Assumes uniform sampling; Hann window used |
| describe_numeric_data | Basic descriptive statistics | Does not infer physical units or causality |

The API exposes these through an allowlisted endpoint. Arbitrary code execution is not supported. Validate every result independently before applying it to a real design.
