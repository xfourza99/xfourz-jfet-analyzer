"""Reference-case validation for the JFET Analyzer (Lab 05, Step 7).

Run from the repository root:

    python scripts/run_validation.py

Cases J1-J3 check the transfer model, J4-J5 check self-bias and the
operating-region check, J6 checks input/model-range validation.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.jfet_model import (  # noqa: E402
    JfetParameterError,
    ModelRangeError,
    drain_current,
)
from src.self_bias import solve_self_bias  # noqa: E402

TOLERANCE = 1e-6
IDSS_MA = 8.0
VP_V = -4.0


def close(observed: float, expected: float) -> bool:
    return abs(observed - expected) <= TOLERANCE


def main() -> int:
    rows: list[tuple[str, str, str, str, bool]] = []

    def add(name: str, condition: str, expected: str, observed: str, ok: bool) -> None:
        rows.append((name, condition, expected, observed, ok))

    # J1: VGS = 0 must give ID = IDSS.
    observed = drain_current(IDSS_MA, VP_V, 0.0)
    add("J1", "IDSS=8 mA, VP=-4 V, VGS=0 V", "ID=8.000 mA",
        f"ID={observed:.3f} mA", close(observed, 8.0))

    # J2: VGS = VP must be cutoff (ID ~ 0).
    observed = drain_current(IDSS_MA, VP_V, VP_V)
    add("J2", "VGS=VP=-4 V", "ID=0.000 mA (cutoff)",
        f"ID={observed:.3f} mA", close(observed, 0.0))

    # J3: Shockley by hand: 8*(1-(-2)/(-4))^2 = 2 mA.
    observed = drain_current(IDSS_MA, VP_V, -2.0)
    add("J3", "VGS=-2 V", "ID=2.000 mA",
        f"ID={observed:.3f} mA", close(observed, 2.0))

    # J4: normal self-bias point, saturation.
    result = solve_self_bias(15.0, 2.0, 1.0, IDSS_MA, VP_V)
    ok = (close(result.id_ma, 2.0) and close(result.vgs_v, -2.0)
          and close(result.vds_v, 9.0) and result.model_valid)
    add("J4", "VDD=15 V, RD=2 kOhm, RS=1 kOhm",
        "IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V, saturation",
        f"IDQ={result.id_ma:.3f} mA, VGSQ={result.vgs_v:.3f} V, "
        f"VDSQ={result.vds_v:.3f} V, {result.region}", ok)

    # J5: VDD lowered to 6 V -> VDS=0 V, model must warn.
    result = solve_self_bias(6.0, 2.0, 1.0, IDSS_MA, VP_V)
    ok = (close(result.vds_v, 0.0) and not result.model_valid
          and len(result.warnings) > 0)
    add("J5", "J4 with VDD=6 V",
        "VDSQ=0.000 V, WARNING (not saturation)",
        f"VDSQ={result.vds_v:.3f} V, {result.region}", ok)

    # J6a: VP >= 0 must be rejected.
    rejected = False
    try:
        drain_current(IDSS_MA, 4.0, 0.0)
    except JfetParameterError:
        rejected = True
    add("J6a", "VP=+4 V", "Parameter error (VP must be < 0)",
        "rejected" if rejected else "accepted (bug!)", rejected)

    # J6b: VGS > 0 must be rejected.
    rejected = False
    try:
        drain_current(IDSS_MA, VP_V, 1.0)
    except ModelRangeError:
        rejected = True
    add("J6b", "VGS=+1 V", "Model-range error (VP <= VGS <= 0)",
        "rejected" if rejected else "accepted (bug!)", rejected)

    print("JFET Analyzer - reference case validation")
    print("=" * 78)
    all_pass = True
    for name, condition, expected, observed, ok in rows:
        all_pass = all_pass and ok
        print(f"{name:<4} [{'PASS' if ok else 'FAIL'}]  {condition}")
        print(f"     expected: {expected}")
        print(f"     observed: {observed}")
    print("=" * 78)
    passed = sum(1 for row in rows if row[4])
    print(f"Overall: {'ALL PASS' if all_pass else 'FAILURES PRESENT'} "
          f"({passed}/{len(rows)} cases)")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
