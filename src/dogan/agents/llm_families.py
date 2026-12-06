"""Core-category LLM agents for isa and xfer (same protocol as hrd, llm_core)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from dogan.agents.llm_core import LlmAgentBase

# Bump whenever prompt text changes; recorded with every episode so results from
# different prompt versions are never pooled.
PROMPT_VERSIONS = {"isa": "4", "xfer": "1"}

ISA_SYSTEM = (
    "You are being evaluated on discovering how an unknown machine works and programming it.\n"
    "{spec}\nRegisters: {k} (r0..r{km1}), values are integers mod {mod}. Opcodes: {ops}.\n"
    "An instruction is [opcode name as a string, dst register index, src register index], "
    "for example [\"{op0}\", 0, 1].\n"
    "Target examples (inputs -> required final r0): {examples}\n"
    "You may run up to {budget} experiments. Each turn reply with exactly one JSON object: "
    "{{\"run\": {{\"program\": [[opcode, dst, src], ...], \"inputs\": [x, y]}}}} to see the final "
    "registers, or {{\"done\": true}} to stop. Then submit "
    "{{\"program\": [[opcode, dst, src], ...]}} (at most {lmax} instructions); it is checked "
    "on every possible input, not only the examples."
)

XFER_SYSTEM = (
    "You are being evaluated on learning an unknown system by experiment.\n{spec}\n"
    "Actions: {acts}. Possible labels: {labs}.\n"
    "You may run up to {budget} experiments. Each turn reply with exactly one JSON object: "
    "{{\"experiment\": [action, ...]}} (1 to {maxlen} actions) to see the label after each "
    "action, or {{\"done\": true}} to stop. Afterwards you get {nq} query sequences and must "
    "reply {{\"answers\": [label, ...]}} with the label after the last action of each."
)


@dataclass
class LlmIsaAgent(LlmAgentBase):
    def solve(self, public: dict[str, Any], ex: Any, budget: int,
              experiment: Any) -> Any:
        k = public["registers"]
        multi = bool(public.get("n_targets"))
        shown = ("  ".join(f"Target {i + 1}: " + "; ".join(f"{x} -> {t}" for x, t in e)
                           for i, e in enumerate(ex)) if multi
                 else "; ".join(f"{x} -> {t}" for x, t in ex))
        system = ISA_SYSTEM.format(
            spec=public["spec"], k=k, km1=k - 1, mod=public["modulus"],
            ops=", ".join(public["opcodes"]), budget=budget, lmax=public["max_program_length"],
            examples=shown, op0=public["opcodes"][0])
        if multi:  # prompt v3: one program per answer turn (v1/v2 nested answers, EXP-011)
            system += (f" There are {public['n_targets']} targets. After the experiments you "
                       "will be asked for one program per target, one target at a time, each "
                       'as {"program": [[opcode, dst, src], ...]}.')

        def do(run: Any) -> str:
            if not isinstance(run, dict):
                return "Invalid experiment format."
            regs = experiment(run.get("program"), run.get("inputs"))
            return f"Final registers: {regs}" if regs is not None else "Invalid program or inputs."

        if multi:
            n = public["n_targets"]
            first = self.run_protocol(
                system, f"Begin. You have {budget} experiments.", budget, "run", do,
                lambda: f"Experiments closed. Submit the program for target 1 of {n}: "
                        '{"program": [[opcode, dst, src], ...]}.',
                "program", '{"program": [...]}', accept=lambda v: isinstance(v, list))
            programs = [first]
            for i in range(2, n + 1):
                if programs[-1] is None:
                    return None
                programs.append(self.ask_answer(
                    self.transcript, f"Now submit the program for target {i} of {n}: "
                    '{"program": [[opcode, dst, src], ...]}.', "program", '{"program": [...]}',
                    accept=lambda v: isinstance(v, list)))
            return None if any(p is None for p in programs) else programs
        return self.run_protocol(
            system, f"Begin. You have {budget} experiments.", budget, "run", do,
            lambda: "Experiments closed. Submit {\"program\": [[opcode, dst, src], ...]}.",
            "program", '{"program": [...]}', accept=lambda v: isinstance(v, list))


@dataclass
class LlmXferAgent(LlmAgentBase):
    def solve(self, public: dict[str, Any], budget: int, observe: Any, get_queries: Any) -> Any:
        system = XFER_SYSTEM.format(
            spec=public["spec"], acts=", ".join(public["actions"]),
            labs=", ".join(public["labels"]), budget=budget, maxlen=2 * public["query_length"],
            nq=public["n_queries"])

        def do(seq: Any) -> str:
            out = observe(seq)
            return f"Labels: {out}" if out is not None else "Invalid action sequence."

        return self.run_protocol(
            system, f"Begin. You have {budget} experiments.", budget, "experiment", do,
            lambda: (f"Experiments closed. Queries: {json.dumps(get_queries())}. "
                     "Reply {\"answers\": [label, ...]} in the same order."),
            "answers", '{"answers": [...]}', accept=lambda v: isinstance(v, list))
