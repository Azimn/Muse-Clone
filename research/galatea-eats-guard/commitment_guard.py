"""Deterministic admission for discretionary work around protected commitments.

The caller supplies an authoritative upper bound on known pending work, or
None when no bound can be verified. A future grant is a verified scheduled
grant in this isolated experiment, not permission to spend unreceived tokens.
The actual ledger still authorizes each call.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Admission:
    allowed: bool
    reason: str
    slack_after_optional_and_commitment: int | None


def admit(remaining, optional_ceiling, protected_ceiling, guaranteed_future_grant=0):
    quantities = (remaining, optional_ceiling, guaranteed_future_grant)
    if any(type(x) is not int or x < 0 for x in quantities):
        raise ValueError("expected nonnegative integer token amounts")
    if protected_ceiling is not None and (
        type(protected_ceiling) is not int or protected_ceiling < 0
    ):
        raise ValueError("invalid protected ceiling")
    if optional_ceiling > remaining:
        return Admission(False, "optional_exceeds_current_allocation", None)
    if protected_ceiling is None:
        return Admission(False, "protected_demand_unknown", None)
    slack = remaining - optional_ceiling + guaranteed_future_grant - protected_ceiling
    return Admission(slack >= 0, "protected_commitment_fits" if slack >= 0
                     else "protected_commitment_at_risk", slack)
