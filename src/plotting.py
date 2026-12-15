"""Transfer-characteristic plot (matplotlib, headless-safe Agg backend)."""

from __future__ import annotations

from pathlib import Path

from .jfet_model import transfer_curve


def plot_transfer_curve(
    idss_ma: float,
    vp_v: float,
    output_path: str | Path,
    points: int = 201,
    q_point: tuple[float, float] | None = None,
    title: str = "N-channel JFET transfer characteristic",
    show: bool = False,
) -> Path:
    """Draw ID(mA) vs VGS(V), mark IDSS/VP, optionally mark the Q-point.

    ``q_point`` is ``(vgs_v, id_ma)``. ``show`` opens an interactive window;
    otherwise the matplotlib Agg backend is used so the PNG saves headlessly.
    Returns the path that was written.
    """
    import matplotlib

    if not show:
        matplotlib.use("Agg")  # save files without needing a display
    import matplotlib.pyplot as plt

    vgs_values, id_values = transfer_curve(idss_ma, vp_v, points=points)

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    figure, axes = plt.subplots(figsize=(8.0, 5.0))
    axes.plot(vgs_values, id_values, color="#07766e", linewidth=2.5,
              label="Shockley model")

    axes.axhline(idss_ma, color="#94b7c8", linestyle=":", linewidth=1.2)
    axes.text(0.0, idss_ma * 1.03, f"IDSS = {idss_ma:.3f} mA",
              color="#486275", fontsize=9, ha="right", va="bottom")
    axes.axvline(vp_v, color="#94b7c8", linestyle=":", linewidth=1.2)
    axes.text(vp_v, idss_ma * 0.06, " VP ", color="#486275", fontsize=9,
              ha="left", va="bottom", rotation=90)

    if q_point is not None:
        vgs_q, id_q = q_point
        axes.plot([vgs_q], [id_q], marker="o", markersize=8,
                  color="#a65a2c", markeredgecolor="white", zorder=5,
                  label="Q-point")
        axes.annotate(
            f"Q ({vgs_q:.3f} V, {id_q:.3f} mA)",
            xy=(vgs_q, id_q),
            xytext=(vgs_q + 0.35, id_q + idss_ma * 0.08),
            fontsize=10,
            color="#815025",
        )

    axes.set_xlim(vp_v - 0.2, 0.25)
    axes.set_ylim(-0.4, idss_ma * 1.18)
    axes.set_xlabel("VGS (V)")
    axes.set_ylabel("ID (mA)")
    axes.set_title(title)
    axes.grid(True, alpha=0.3)
    axes.legend(loc="lower right", frameon=False)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    if show:
        plt.show()
    plt.close(figure)
    return path
