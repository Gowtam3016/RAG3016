"""
Query rewriting: turns a free-text customer requirement into structured
technical intent.

Uses rule-based extraction when USE_MOCK_LLM=True.
"""

import re
from app.core.config import settings
from app.models.schemas import QueryAnalysis

DOMAIN_KEYWORDS = {
    "industrial machinery": ["industrial", "machinery", "factory", "plant", "manufacturing"],
    "automotive": ["automotive", "vehicle", "car", "engine"],
    "aerospace": ["aerospace", "aircraft", "flight"],
    "energy": ["wind turbine", "energy", "power grid", "turbine"],
}

HARDWARE_KEYWORDS = [
    "sensor", "daq", "data acquisition",
    "accelerometer", "logger",
    "chassis", "module", "hardware"
]

SOFTWARE_KEYWORDS = [
    "labview", "software",
    "analysis platform",
    "dashboard", "application"
]

CONSTRAINT_PATTERNS = {
    "high-temperature": [
        "high temperature",
        "high-temperature",
        "extreme heat",
        "hot environment"
    ],
    "real-time": [
        "real-time",
        "real time",
        "low latency"
    ],
    "wireless": [
        "wireless",
        "no wiring",
        "standalone"
    ],
    "long battery life": [
        "battery life",
        "long-duration",
        "autonomous"
    ],
    "predictive maintenance": [
        "predictive maintenance",
        "condition monitoring",
        "condition-based"
    ],
}

FEATURE_KEYWORDS = [
    "vibration monitoring",
    "real-time acquisition",
    "predictive maintenance",
    "high-temperature operation",
    "wireless logging",
    "cloud sync",
    "continuous monitoring",
    "triaxial accelerometer",
    "signal processing",
]


def analyze_query(query: str) -> QueryAnalysis:

    q_lower = query.lower()

    domain = None

    for d, kws in DOMAIN_KEYWORDS.items():
        if any(k in q_lower for k in kws):
            domain = d
            break

    hardware_need = (
        "DAQ/sensor hardware"
        if any(k in q_lower for k in HARDWARE_KEYWORDS)
        else None
    )

    software_need = (
        "Analysis/monitoring software"
        if any(k in q_lower for k in SOFTWARE_KEYWORDS)
        else None
    )

    constraints = [
        name
        for name, pats in CONSTRAINT_PATTERNS.items()
        if any(p in q_lower for p in pats)
    ]

    required_features = [
        f for f in FEATURE_KEYWORDS
        if any(tok in q_lower for tok in f.split())
    ]

    if not required_features:
        required_features = list(
            set(re.findall(r"[a-z]{4,}", q_lower))
        )[:5]

    technical_intent = (
        f"Customer requires a solution for "
        f"{domain or 'an industrial application'} "
        f"involving "
        f"{', '.join(constraints) if constraints else 'general monitoring'}."
    )

    return QueryAnalysis(
        original_query=query,
        technical_intent=technical_intent,
        required_features=required_features,
        industry_domain=domain,
        hardware_need=hardware_need,
        software_need=software_need,
        constraints=constraints,
    )