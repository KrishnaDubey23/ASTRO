"""Display formatting for angles. Calculation code keeps full-precision degrees."""

from __future__ import annotations


def format_degree_in_sign(degree: float) -> str:
    total = int(round(degree * 3600))
    if total >= 30 * 3600:
        total = 30 * 3600 - 1
    if total < 0:
        total = 0
    degrees, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{degrees}° {minutes:02d}' {seconds:02d}\""


def format_angle(degrees: float) -> str:
    sign = "-" if degrees < 0 else ""
    total = int(round(abs(degrees) * 3600))
    whole, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{sign}{whole}° {minutes:02d}' {seconds:02d}\""
