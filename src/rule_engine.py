
import re

SCAM_PATTERNS = {
    "Government impersonation": [
        r"\bcbi\b",
        r"\bpolice\b",
        r"\bcourt\b",
        r"\bdigital arrest\b",
        r"\bcrime branch\b"
    ],

    "Urgency and threats": [
        r"\bimmediately\b",
        r"\burgent\b",
        r"\baccount will be blocked\b",
        r"\bdon't disconnect\b",
        r"\bdo not disconnect\b",
        r"\barrest\b"
    ],

    "Financial manipulation": [
        r"\btransfer funds\b",
        r"\bverification account\b",
        r"\bsend money\b",
        r"\bpay immediately\b",
        r"\brefund processing fee\b"
    ],

    "Sensitive information requests": [
        r"\botp\b",
        r"\bpin\b",
        r"\bpassword\b",
        r"\bbank details\b"
    ]
}


def detect_scam_patterns(message):

    detected = []

    text = message.lower()

    for category, patterns in SCAM_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, text):

                detected.append(category)
                break

    return detected


def calculate_rule_score(detected):

    weights = {
        "Government impersonation": 30,
        "Urgency and threats": 25,
        "Financial manipulation": 35,
        "Sensitive information requests": 20
    }

    score = sum(weights[item] for item in detected)

    return min(score, 100)
