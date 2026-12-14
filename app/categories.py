"""Canonical ScopeRadar categories for BriefReady Sigma.

Single source of truth shared by the analysis engine, AI validation, output
builder, ClarifyLoop, frontend contract docs, and tests.

Round 3 uses eight business decision categories. Each category carries a
weight so the overall coverage number is explainable: it is the weighted
mean of category scores, not a flat average.
"""

from typing import Dict, List

SCOPERADAR_CATEGORIES: List[str] = [
    "Objective & Business Goals",
    "Target Users",
    "Functional Requirements",
    "UI/UX",
    "Technical & Integrations",
    "Data, Security & Privacy",
    "Deliverables & Acceptance",
    "Timeline, Budget & Constraints",
]

# Weights sum to 100 so overall_score is a true weighted percentage.
CATEGORY_WEIGHTS: Dict[str, int] = {
    "Objective & Business Goals": 15,
    "Target Users": 10,
    "Functional Requirements": 20,
    "UI/UX": 10,
    "Technical & Integrations": 10,
    "Data, Security & Privacy": 10,
    "Deliverables & Acceptance": 15,
    "Timeline, Budget & Constraints": 10,
}

# Categories whose gaps block a confident estimate.
CRITICAL_CATEGORIES: List[str] = [
    "Objective & Business Goals",
    "Target Users",
    "Functional Requirements",
    "Deliverables & Acceptance",
    "Timeline, Budget & Constraints",
]

# Default brief field a category writes into. Merged categories are resolved
# more precisely by the output builder and ClarifyLoop using finding titles
# and the linked question text.
CATEGORY_TO_BRIEF_FIELD: Dict[str, str] = {
    "Objective & Business Goals": "objective",
    "Target Users": "target_users",
    "Functional Requirements": "functional_requirements",
    "UI/UX": "ui_ux",
    "Technical & Integrations": "technical_requirements",
    "Data, Security & Privacy": "data_security",
    "Deliverables & Acceptance": "acceptance_criteria",
    "Timeline, Budget & Constraints": "constraints",
}

# Backward-compatible aliases for the Round 2 product categories.
LEGACY_CATEGORY_ALIASES: Dict[str, str] = {
    "Project Type & Objective": "Objective & Business Goals",
    "Features & Scope": "Functional Requirements",
    "Design & References": "UI/UX",
    "Budget": "Timeline, Budget & Constraints",
    "Timeline": "Timeline, Budget & Constraints",
    "Content & Responsibilities": "Deliverables & Acceptance",
    "Exclusions & Constraints": "Timeline, Budget & Constraints",
    "Acceptance Criteria": "Deliverables & Acceptance",
}


def normalize_category(raw: object) -> str:
    """Map free-form or legacy category labels onto the canonical eight."""
    if not isinstance(raw, str):
        return "Functional Requirements"
    cleaned = raw.strip()
    if not cleaned:
        return "Functional Requirements"
    for cat in SCOPERADAR_CATEGORIES:
        if cat.lower() == cleaned.lower():
            return cat
    for alias, cat in LEGACY_CATEGORY_ALIASES.items():
        if alias.lower() == cleaned.lower():
            return cat
    return "Functional Requirements"


def weight_for(category: str) -> int:
    return CATEGORY_WEIGHTS.get(normalize_category(category), 0)


_WHY_IT_MATTERS_BASE: Dict[str, str] = {
    "Objective & Business Goals": "Defines the core deliverable and keeps scope, architecture, and estimates aligned.",
    "Target Users": "Identifies who will use the product, shaping workflows, tone, and onboarding needs.",
    "Functional Requirements": "Specifies exact capabilities, user flows, and boundaries before estimating effort.",
    "UI/UX": "Turns subjective design adjectives into concrete visual references and prevents rework.",
    "Technical & Integrations": "Uncovers stack, hosting, and third-party API dependencies that affect cost and timeline.",
    "Data, Security & Privacy": "Clarifies data storage, access control, and compliance obligations early.",
    "Deliverables & Acceptance": "Establishes content ownership, handoff formats, and sign-off criteria to avoid disputes.",
    "Timeline, Budget & Constraints": "Sets commercial feasibility, milestones, and explicit exclusions before work begins.",
}

_WHY_IT_MATTERS_BY_TYPE: Dict[str, Dict[str, str]] = {
    "website": {
        "Functional Requirements": "Determines exact website pages, booking/contact flows, and CMS needs before quoting.",
        "UI/UX": "Aligns website layout, brand colors, and reference sites before design work starts.",
        "Deliverables & Acceptance": "Clarifies who supplies copy/photos and what hosting or browser sign-off counts as done.",
    },
    "application": {
        "Functional Requirements": "Determines platforms (iOS/Android/Web), user roles, permissions, and core app workflows.",
        "Technical & Integrations": "Clarifies app stack, backend APIs, push services, and third-party SDKs.",
        "Data, Security & Privacy": "Defines account security, personal data protection, and role-based access rules.",
        "Deliverables & Acceptance": "Clarifies app store release, test builds, and acceptance sign-off criteria.",
    },
    "logo_design": {
        "UI/UX": "Prevents subjective style mismatches by locking brand references, colors, and typography direction.",
        "Deliverables & Acceptance": "Confirms required file formats (SVG/PNG/source), revision rounds, and brand asset ownership.",
    },
    "mixed": {
        "Objective & Business Goals": "Aligns how creative/design deliverables and software/web deliverables fit together.",
        "Deliverables & Acceptance": "Defines handoff order, asset responsibilities, and sign-off across both tracks.",
    },
}


def category_why_it_matters(category: str, project_type: str = "unknown") -> str:
    """Return a concise, project-context explanation for why a category matters."""
    typed = _WHY_IT_MATTERS_BY_TYPE.get(project_type, {})
    return typed.get(category) or _WHY_IT_MATTERS_BASE.get(
        category, "Clarifying this category reduces ambiguity before estimating."
    )


def score_category(
    category: str,
    confirmed: int,
    unclear: int,
    missing: int,
    excluded: int = 0,
    resolved: int = 0,
    project_type: str = "unknown",
):
    """Deterministic, monotonic, and explainable ScopeRadar category scoring.

    Returns (status_str, score_int, score_reason_str, why_it_matters_str).
    Empty categories (0 confirmed, 0 resolved, 0 unclear, 0 missing, 0 excluded)
    always score 0 ('missing') and are never marked 100% complete.
    """
    covered = (confirmed + resolved) > 0
    open_gaps = unclear + missing

    if covered and open_gaps == 0:
        status = "complete"
        score = 100
        parts = []
        if confirmed:
            parts.append(f"{confirmed} confirmed")
        if resolved:
            parts.append(f"{resolved} clarified")
        if excluded:
            parts.append(f"{excluded} excluded")
        reason = f"{', '.join(parts)} with 0 unresolved gaps → 100% complete."
    elif covered:
        status = "partial"
        if open_gaps == 1:
            score = 75
        elif open_gaps == 2:
            score = 50
        elif open_gaps == 3:
            score = 35
        elif open_gaps == 4:
            score = 25
        else:
            score = max(15, 25 - 5 * (open_gaps - 4))
        cov_label = f"{confirmed} confirmed" + (f" + {resolved} clarified" if resolved else "")
        reason = (
            f"{cov_label} with {open_gaps} unresolved gap{'s' if open_gaps != 1 else ''} "
            f"({unclear} unclear, {missing} missing) → {score}% partial."
        )
    elif unclear > 0:
        status = "partial"
        if missing == 0:
            score = 40 if unclear == 1 else max(20, 40 - 10 * (unclear - 1))
        else:
            score = max(10, 35 - 5 * open_gaps)
        reason = (
            f"No confirmed items yet, {unclear} unclear and {missing} missing "
            f"→ {score}% partial (needs confirmation)."
        )
    elif excluded > 0 and open_gaps == 0:
        status = "complete"
        score = 100
        reason = f"{excluded} explicit exclusion{'s' if excluded != 1 else ''} recorded and 0 unresolved gaps → 100% complete."
    elif excluded > 0:
        status = "partial"
        score = max(15, 50 - 15 * (open_gaps - 1))
        reason = (
            f"{excluded} explicit exclusion{'s' if excluded != 1 else ''} recorded, "
            f"but {open_gaps} decision{'s' if open_gaps != 1 else ''} still open → {score}% partial."
        )
    else:
        status = "missing"
        score = 0
        if missing > 0:
            reason = f"0 confirmed items and {missing} unstated decision{'s' if missing != 1 else ''} → 0% missing."
        else:
            reason = "No stated evidence in this category yet → 0% missing."

    return status, score, reason, category_why_it_matters(category, project_type)
