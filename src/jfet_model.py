"""N-channel JFET DC transfer model (Shockley equation, saturation region).

Units used everywhere in this project:
    current  -> mA
    voltage  -> V
    resistor -> kOhm   (1 mA * 1 kOhm = 1 V)

Model:
    ID = IDSS * (1 - VGS / VP)^2      for  VP <= VGS <= 0
    ID = 0                            for  VGS <= VP   (cutoff)
    VGS > 0                           outside this lab's model (gate junction)
"""

from __future__ import annotations

import math


class JfetParameterError(ValueError):
    """A JFET/circuit parameter breaks the assumptions of the model."""


class ModelRangeError(ValueError):
    """VGS is outside the range this model is allowed to describe."""


def validate_parameters(idss_ma: float, vp_v: float) -> None:
    """Check IDSS > 0 mA and VP < 0 V (N-channel convention used in Lab 05)."""
    if not math.isfinite(idss_ma) or not math.isfinite(vp_v):
        raise JfetParameterError("IDSS and VP must be finite numbers.")
    if idss_ma <= 0.0:
        raise JfetParameterError(
            f"IDSS must be greater than 0 mA (got {idss_ma:g} mA)."
        )
    if vp_v >= 0.0:
        raise JfetParameterError(
            f"VP must be negative for an N-channel JFET (got {vp_v:g} V). "
            "Use VP = VGS(off) < 0."
        )


def drain_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return ID in mA for one gate-source voltage.

    Raises:
        JfetParameterError: IDSS/VP are not physical for an N-JFET.
        ModelRangeError: VGS > 0 V, i.e. forward-biased gate junction,
            which this lab does not model.
    """
    validate_parameters(idss_ma, vp_v)
    if not math.isfinite(vgs_v):
        raise ModelRangeError("VGS must be a finite number.")

    if vgs_v <= vp_v:
        return 0.0  # cutoff

    if vgs_v > 0.0:
        raise ModelRangeError(
            f"VGS = {vgs_v:g} V is above 0 V. The Shockley saturation model in "
            "Lab 05 is only valid for VP <= VGS <= 0 V."
        )

    ratio = 1.0 - vgs_v / vp_v
    return idss_ma * ratio * ratio


def transfer_curve(
    idss_ma: float,
    vp_v: float,
    points: int = 201,
    vgs_start: float | None = None,
    vgs_stop: float = 0.0,
) -> tuple[list[float], list[float]]:
    """Sample ID(VGS) from VGS = VP to VGS = 0 (inclusive).

    Returns:
        (vgs_values, id_values) as two lists with ``points`` entries.
    """
    validate_parameters(idss_ma, vp_v)
    if points < 2:
        raise JfetParameterError("At least 2 curve points are required.")

    start = vp_v if vgs_start is None else max(vgs_start, vp_v)
    stop = min(vgs_stop, 0.0)
    if start > stop:
        raise ModelRangeError(
            "The transfer-curve range must satisfy VP <= VGS <= 0 V."
        )

    step = (stop - start) / (points - 1)
    vgs_values = [start + i * step for i in range(points)]
    id_values = [drain_current(idss_ma, vp_v, vgs) for vgs in vgs_values]
    return vgs_values, id_values
