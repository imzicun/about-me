import math

from engimind.schemas.chat import ToolResult


def voltage_divider(v_in: float, r_top: float, r_bottom: float) -> ToolResult:
    if not all(math.isfinite(value) for value in (v_in, r_top, r_bottom)):
        raise ValueError("Inputs must be finite")
    if r_top <= 0 or r_bottom <= 0:
        raise ValueError("Resistances must be positive")
    voltage = v_in * r_bottom / (r_top + r_bottom)
    return ToolResult(
        tool_name="voltage_divider",
        inputs={"input_voltage_v": v_in, "r_top_ohm": r_top, "r_bottom_ohm": r_bottom},
        outputs={"voltage_out_v": voltage},
        assumptions=["Ideal resistors", "No load connected to the output"],
        units={
            "input_voltage_v": "V",
            "r_top_ohm": "ohm",
            "r_bottom_ohm": "ohm",
            "voltage_out_v": "V",
        },
    )
