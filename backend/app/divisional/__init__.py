"""Load the sixty varga modules. Each module owns one division's rule."""

from __future__ import annotations

from functools import lru_cache
from importlib import import_module

from app.divisional.base import VargaSpec


@lru_cache(maxsize=1)
def all_vargas() -> tuple[VargaSpec, ...]:
    loaded: list[VargaSpec] = []
    for number in range(1, 61):
        module = import_module(f"app.divisional.d{number}")
        spec = module.VARGA
        if not isinstance(spec, VargaSpec):
            raise TypeError(f"d{number}.py does not export a VargaSpec.")
        if spec.number != number:
            raise RuntimeError(f"d{number}.py declares division {spec.number}.")
        loaded.append(spec)
    return tuple(loaded)


def get_varga(number: int) -> VargaSpec:
    if number < 1 or number > 60:
        raise KeyError(number)
    return all_vargas()[number - 1]
