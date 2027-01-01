"""Synthetic single-load comparison. AI implementation by OpenAI Codex."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Token = Annotated[str, Field(max_length=32)]
Cell = Annotated[list[Token], Field(max_length=8)]


class Cells(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    cmr_ref: Cell
    cases: Cell
    cargo: Cell
    ticket_ref: Cell
    gross: Cell
    tare: Cell
    net: Cell


class Check(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    status: Literal["consistent", "review"]
    original: Cells
    reasons: list[str]
    computed_net_kg: int | None
    computed_minus_printed_kg: int | None


def reconcile(original: Cells) -> Check:
    reasons = []
    values = {}
    for key, tokens in original.model_dump().items():
        if not tokens:
            reasons.append(key + ".missing")
        elif len(tokens) > 1:
            reasons.append(key + ".multiple")
        else:
            s = tokens[0]
            if not s.isascii() or not s.isdecimal() or len(s) > 12:
                reasons.append(key + ".format")
            elif key.endswith("_ref"):
                values[key] = s  # preserve leading zeroes
            elif not 0 < int(s) <= 999999:
                reasons.append(key + ".range")
            else:
                values[key] = int(s)

    if {"cmr_ref", "ticket_ref"} <= values.keys():
        if values["cmr_ref"] != values["ticket_ref"]:
            reasons.append("load.mismatch")
        elif {"cargo", "net"} <= values.keys() and values["cargo"] != values["net"]:
            reasons.append("cargo.net_mismatch")

    computed = delta = None
    if {"gross", "tare"} <= values.keys():
        if values["gross"] <= values["tare"]:
            reasons.append("weighing.order")
        else:
            computed = values["gross"] - values["tare"]
            if "net" in values:
                delta = computed - values["net"]
                if delta:
                    reasons.append("weighing.net_mismatch")

    return Check(status="review" if reasons else "consistent",
                 original=original, reasons=reasons, computed_net_kg=computed,
                 computed_minus_printed_kg=delta)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    print(reconcile(Cells.model_validate_json(Path(sys.argv[1]).read_bytes())).model_dump_json(indent=2))
