"""Replay license evidence scope; decisions here are review states, never use approvals."""

from datetime import date
import re


NEON_TRANSITION_DATE = date(2026, 6, 30)
NEON_DOIS = {"RELEASE-2025": "10.48443/3nka-yg96", "RELEASE-2026": "10.48443/v6hs-mx57"}
INBO_RELEASE = ("1.7", "10.15468/wwrgcd")
REUSE_ACTIONS = {"training", "redistribution", "output_publication"}


def document_copy(case):
    evidence = case.get("copy_evidence") or {}
    if ((evidence.get("release"), evidence.get("doi")) != (case["release"], case["doi"])
            or evidence.get("scope") != "actual_acquired_copy"
            or evidence.get("authorized_channel") is not True
            or re.fullmatch(r"[a-f0-9]{64}", evidence.get("sha256", "")) is None
            or not evidence.get("receipt_id")):
        return None
    try:
        return date.fromisoformat(evidence.get("acquired_date", ""))
    except (TypeError, ValueError):
        return None


def replay(case):
    release, doi, action = (case[key] for key in ("release", "doi", "action"))
    if case["publisher"] == "NEON":
        if release not in NEON_DOIS or NEON_DOIS[release] != doi:
            return "unresolved_release_identity"
        acquired = document_copy(case)
        if action in REUSE_ACTIONS and acquired:
            if acquired < NEON_TRANSITION_DATE:
                return "historical_cc0_scope_review"
            if acquired > NEON_TRANSITION_DATE:
                return "current_cc_by_scope_review"
        if action == "new_acquisition":
            return "current_authenticated_cc_by_terms"
        return "unresolved_copy_terms"

    if case["publisher"] == "INBO" and (release, doi) == INBO_RELEASE:
        return "unresolved_conflicting_release_declarations"
    return "unresolved_release_identity"
