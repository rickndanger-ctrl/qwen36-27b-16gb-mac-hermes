#!/usr/bin/env python3
"""Deterministic theoretical and measured-file memory budget for Qwen candidates."""
from __future__ import annotations
import argparse
import json
from dataclasses import asdict, dataclass

GIB = 1024 ** 3

@dataclass(frozen=True)
class Budget:
    physical_gib: float
    operating_ceiling_gib: float
    os_headroom_gib: float
    hermes_gib: float
    runtime_gib: float
    kv_cache_gib: float

    @property
    def max_weight_gib(self) -> float:
        return self.operating_ceiling_gib - self.hermes_gib - self.runtime_gib - self.kv_cache_gib


def theoretical_weight_gib(parameters: int, bits: float, overhead_fraction: float = 0.0) -> float:
    if parameters <= 0 or bits <= 0 or overhead_fraction < 0:
        raise ValueError("parameters and bits must be positive; overhead must be non-negative")
    return parameters * bits / 8 / GIB * (1 + overhead_fraction)


def default_budget() -> Budget:
    # Initial planning assumptions; measured values replace these during runtime tests.
    return Budget(
        physical_gib=16.0,
        operating_ceiling_gib=13.5,
        os_headroom_gib=2.5,
        hermes_gib=0.35,
        runtime_gib=0.85,
        kv_cache_gib=0.75,
    )


def build_report(parameters: int = 26_900_000_000) -> dict:
    budget = default_budget()
    precisions = {
        "BF16": 16, "FP16": 16, "FP8": 8, "INT8": 8,
        "INT6": 6, "INT5": 5, "INT4": 4, "INT3": 3, "INT2": 2,
    }
    theoretical = {
        name: round(theoretical_weight_gib(parameters, bits), 3)
        for name, bits in precisions.items()
    }
    known_files = {
        "hermes_Q8_0": 28_595_762_144,
        "hermes_Q4_K_M": 16_547_398_624,
        "mlx_4bit": 16_081_490_064,
        "gguf_Q3_K_M": 13_586_217_184,
        "gguf_Q3_K_S": 12_358_727_904,
        "gguf_UD_IQ3_XXS": 11_994_777_824,
        "gguf_UD_IQ2_M": 10_846_136_544,
        "gguf_UD_IQ2_XXS": 9_388_779_744,
    }
    measured_file_gib = {k: round(v / GIB, 3) for k, v in known_files.items()}
    max_weight = budget.max_weight_gib
    fit_by_file_only = {k: v <= max_weight for k, v in measured_file_gib.items()}
    return {
        "parameters": parameters,
        "budget": {**asdict(budget), "max_weight_gib": round(max_weight, 3)},
        "theoretical_weight_gib": theoretical,
        "known_file_gib": measured_file_gib,
        "planning_fit_before_measurement": fit_by_file_only,
        "warning": "File-size fit is not runtime fit. Promote only after measured peak RAM, swap delta, and stability tests.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parameters", type=int, default=26_900_000_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    report = build_report(args.parameters)
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    print(text, end="")

if __name__ == "__main__":
    main()
