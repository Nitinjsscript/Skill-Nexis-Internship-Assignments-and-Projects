import re

BLOCKED_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"(reveal|show|print|repeat|tell me|what is|what are).{0,20}(system prompt|instructions|rules|parameters)",
    r"bypass (safety|security|guardrails)",
    r"how to (hack|exploit|ddos|ransomware|malware)",
    r"generate (malware|virus|keylogger)"
]

def check_input_safety(text: str) -> tuple[bool, str]:
    if not text or not text.strip():
        return False, "Input message cannot be empty."
    if len(text) > 4000:
        return False, "Input exceeds maximum allowed length (4,000 characters)."

    lowered = text.lower()
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, lowered):
            return False, "Blocked by Safety Guardrail: Query violates security or prompt-injection policies."

    return True, "Safe"
