"""N-channel JFET self-bias solver and operating-region check.

Circuit: gate grounded through RG (IG ~ 0), source resistor RS, drain resistor RD.

    VG  = 0 V
    VS  = ID * RS
    VGS = -ID * RS
    VD  = VDD - ID * RD
    VDS = VDD - ID * (RD + RS)

Substituting VGS = -ID*RS into Shockley gives the bias equation. Instead of
picking a root of that quadratic, this module solves the monotonic function

    G(VGS) = IDSS * (1 - VGS/VP)^2 + VGS/RS = 0

by bisection on VP <= VGS <= 0. G(VP) = VP/RS < 0 and G(0) = IDSS > 0, and
G is strictly increasing on that interval, so the root is unique and always
the physical one.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .jfet_model import JfetParameterError, validate_parameters


@dataclass
class BiasResult:
    """Everything the analyzer reports about one DC bias point."""

    id_ma: float
    vgs_v: float
    vds_v: float
    vd_v: float
    vs_v: float
    region: str
    model_valid: bool
    iterations: int
    warnings: list[str] = field(default_factory=list)


def _validate_circuit(
    vdd_v: float, rd_kohm: float, rs_kohm: float
) -> None:
    for name, value in (("VDD", vdd_v), ("RD", rd_kohm), ("RS", rs_kohm)):
        if not math.isfinite(value):
            raise JfetParameterError(f"{name} must be a finite number.")
    if vdd_v <= 0.0:
        raise JfetParameterError(f"VDD must be greater than 0 V (got {vdd_v:g} V).")
    if rd_kohm < 0.0:
        raise JfetParameterError(f"RD cannot be negative (got {rd_kohm:g} kOhm).")
    if rs_kohm <= 0.0:
        raise JfetParameterError(
            f"RS must be greater than 0 kOhm for self-bias (got {rs_kohm:g} kOhm)."
        )


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
    tolerance_v: float = 1e-10,
    max_iterations: int = 200,
) -> BiasResult:
    """Solve the DC self-bias point and classify the operating region."""
    validate_parameters(idss_ma, vp_v)
    _validate_circuit(vdd_v, rd_kohm, rs_kohm)

    def bias_equation(vgs_v: float) -> float:
        """G(VGS) = Shockley current + VGS/RS; zero at the Q-point."""
        ratio = 1.0 - vgs_v / vp_v
        return idss_ma * ratio * ratio + vgs_v / rs_kohm

    low, high = vp_v, 0.0
    iterations = 0
    while (high - low) > tolerance_v and iterations < max_iterations:
        middle = 0.5 * (low + high)
        if bias_equation(middle) < 0.0:
            low = middle
        else:
            high = middle
        iterations += 1

    vgs_q = 0.5 * (low + high)
    id_q = -vgs_q / rs_kohm
    if id_q < 0.0 and id_q > -1e-12:  # numerical noise near cutoff
        id_q = 0.0

    vd_v = vdd_v - id_q * rd_kohm
    vs_v = id_q * rs_kohm
    vds_v = vdd_v - id_q * (rd_kohm + rs_kohm)
    if abs(vds_v) < 1e-9:  # remove floating-point noise around 0 V
        vds_v = 0.0

    epsilon = 1e-9
    warnings: list[str] = []
    if vds_v < -epsilon:
        region = "device off (VDS < 0 V)"
        model_valid = False
        warnings.append(
            "VDS is negative: this bias point cannot exist. The Shockley "
            "saturation model is NOT applicable."
        )
    elif vds_v < (vgs_q - vp_v) - epsilon:
        region = "triode / ohmic (VDS < VGS - VP)"
        model_valid = False
        warnings.append(
            f"VDS = {vds_v:.3f} V is below VGS - VP = {vgs_q - vp_v:.3f} V. "
            "The JFET is not in saturation, so the Shockley saturation model "
            "is NOT applicable. Do not report this Q-point as valid."
        )
    else:
        region = "saturation (VDS >= VGS - VP)"
        model_valid = True

    if not model_valid:
        warnings.append(
            "Q-point is a mathematical result only. Re-design VDD/RD/RS or "
            "use a model that covers the triode region."
        )

    return BiasResult(
        id_ma=id_q,
        vgs_v=vgs_q,
        vds_v=vds_v,
        vd_v=vd_v,
        vs_v=vs_v,
        region=region,
        model_valid=model_valid,
        iterations=iterations,
        warnings=warnings,
    )
