"""Small shared engine for overlay-system-chat.

Wraps skeleton_motor.check so callers share one measurement shape.
The engine only measures; a human decides.
"""

from skeleton_motor import check

HUMAN_REVIEW = "HUMAN_REVIEW"


def measure(text, overlay):
    """Measure text against an overlay via skeleton_motor.check.

    Returns the motor's flags and inverse_hits, a deviation bool
    (True when either is non-empty), and decision HUMAN_REVIEW.
    """
    result = check(text, overlay)
    flags = result.get("flags", [])
    inverse_hits = result.get("inverse_hits", [])
    return {
        "flags": flags,
        "inverse_hits": inverse_hits,
        "deviation": bool(flags or inverse_hits),
        "decision": HUMAN_REVIEW,
    }


__all__ = ["measure", "HUMAN_REVIEW"]
