"""Command-line interface for the JFET Analyzer.

Run from the repository root:

    python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
"""

from __future__ import annotations

import argparse
import sys

from .jfet_model import (
    JfetParameterError,
    ModelRangeError,
    drain_current,
    transfer_curve,
    validate_parameters,
)
from .plotting import plot_transfer_curve
from .self_bias import BiasResult, solve_self_bias


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jfet-analyzer",
        description=(
            "N-channel JFET DC analyzer: Shockley transfer curve + self-bias "
            "Q-point with an operating-region check. Units: mA, V, kOhm."
        ),
    )
    parser.add_argument("--idss", type=float, default=8.0,
                        help="saturation drain current IDSS in mA (default 8)")
    parser.add_argument("--vp", type=float, default=-4.0,
                        help="pinch-off voltage VP in V, must be < 0 (default -4)")
    parser.add_argument("--vdd", type=float, default=15.0,
                        help="supply voltage VDD in V (default 15)")
    parser.add_argument("--rd", type=float, default=2.0,
                        help="drain resistor RD in kOhm (default 2)")
    parser.add_argument("--rs", type=float, default=1.0,
                        help="source resistor RS in kOhm, must be > 0 (default 1)")
    parser.add_argument("--points", type=int, default=201,
                        help="number of transfer-curve samples (default 201)")
    parser.add_argument("--vgs", type=float, default=None,
                        help="also evaluate ID at this VGS value in V")
    parser.add_argument("--plot", default="outputs/transfer_curve.png",
                        help="output PNG path (default outputs/transfer_curve.png)")
    parser.add_argument("--no-plot", action="store_true",
                        help="skip writing the PNG (useful on a headless machine)")
    parser.add_argument("--show", action="store_true",
                        help="open an interactive plot window after saving")
    return parser


def _build_report(args: argparse.Namespace, result: BiasResult) -> str:
    """Return the whole report as one string (nothing printed on error)."""
    id_at_zero = drain_current(args.idss, args.vp, 0.0)
    id_at_vp = drain_current(args.idss, args.vp, args.vp)
    id_at_half = drain_current(args.idss, args.vp, args.vp / 2.0)
    id_at_vgs = (None if args.vgs is None
                 else drain_current(args.idss, args.vp, args.vgs))

    line = "-" * 62
    lines = [
        "JFET Analyzer - N-channel JFET, Shockley DC model",
        "Units: ID in mA, voltages in V, resistances in kOhm",
        line,
        "[1] Inputs",
        f"  IDSS : {args.idss:9.3f} mA",
        f"  VP   : {args.vp:9.3f} V",
        f"  VDD  : {args.vdd:9.3f} V",
        f"  RD   : {args.rd:9.3f} kOhm",
        f"  RS   : {args.rs:9.3f} kOhm",
        line,
        "[2] Transfer characteristic (VP <= VGS <= 0 V)",
        f"  ID(VGS = 0 V)      = {id_at_zero:8.3f} mA   (= IDSS)",
        f"  ID(VGS = VP)       = {id_at_vp:8.3f} mA   (cutoff)",
        f"  ID(VGS = VP/2)     = {id_at_half:8.3f} mA",
    ]
    if id_at_vgs is not None:
        lines.append(f"  ID(VGS = {args.vgs:6.3f} V) = {id_at_vgs:8.3f} mA")

    lines += [
        line,
        "[3] Self-bias Q-point",
        f"  IDQ  : {result.id_ma:9.3f} mA",
        f"  VGSQ : {result.vgs_v:9.3f} V",
        f"  VDSQ : {result.vds_v:9.3f} V",
        f"  VD   : {result.vd_v:9.3f} V",
        f"  VS   : {result.vs_v:9.3f} V",
        f"  solver iterations: {result.iterations}",
        line,
        "[4] Model check",
        f"  VGS - VP = {result.vgs_v - args.vp:8.3f} V",
        f"  VDS      = {result.vds_v:8.3f} V",
        f"  Region   : {result.region}",
        "  Status   : "
        + ("VALID (saturation)" if result.model_valid
           else "WARNING (model not applicable)"),
    ]
    for warning in result.warnings:
        lines.append(f"  WARNING: {warning}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        validate_parameters(args.idss, args.vp)
        # Fail before any output if the curve range or --vgs is out of model.
        transfer_curve(args.idss, args.vp, points=args.points)
        if args.vgs is not None:
            drain_current(args.idss, args.vp, args.vgs)

        result = solve_self_bias(
            vdd_v=args.vdd,
            rd_kohm=args.rd,
            rs_kohm=args.rs,
            idss_ma=args.idss,
            vp_v=args.vp,
        )
        print(_build_report(args, result))

        if not args.no_plot:
            path = plot_transfer_curve(
                idss_ma=args.idss,
                vp_v=args.vp,
                output_path=args.plot,
                points=args.points,
                q_point=(result.vgs_v, result.id_ma),
                show=args.show,
            )
            print("-" * 62)
            print(f"[5] Plot saved: {path}")
    except (JfetParameterError, ModelRangeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
