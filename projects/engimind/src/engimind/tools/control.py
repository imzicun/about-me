import math

import numpy as np

from engimind.schemas.chat import ToolResult


def analyse_first_order_system(
    gain: float, time_constant: float, duration: float, samples: int = 200
) -> ToolResult:
    values = (gain, time_constant, duration)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Inputs must be finite")
    if time_constant <= 0 or duration <= 0:
        raise ValueError("time_constant and duration must be positive")
    if not 2 <= samples <= 5000:
        raise ValueError("samples must be between 2 and 5000")
    time = np.linspace(0.0, duration, samples)
    response = gain * (1.0 - np.exp(-time / time_constant))
    return ToolResult(
        tool_name="first_order_step_response",
        inputs={"gain": gain, "time_constant_s": time_constant, "duration_s": duration},
        outputs={
            "time_s": time.tolist(),
            "response": response.tolist(),
            "steady_state_value": float(gain),
            "time_constant_s": float(time_constant),
        },
        assumptions=[
            "Continuous-time first-order system",
            "Zero initial condition",
            "Unit-step input",
        ],
        units={"time_s": "s", "time_constant_s": "s"},
    )
