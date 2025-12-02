from __future__ import annotations

from app.schemas.autocomplete import AutocompleteRequest, AutocompleteResponse

PYTHON_SUGGESTIONS = [
    ("def ", "def new_function():\n    \"\"\"Describe your function.\"\"\"\n    pass"),
    ("for ", "for item in iterable:\n    print(item)"),
    ("class ", "class MyClass:\n    def __init__(self) -> None:\n        pass"),
    ("if ", "if condition:\n    pass"),
]

GENERIC_SUGGESTION = "print('Hello from the AI helper!')"


def generate_suggestion(payload: AutocompleteRequest) -> AutocompleteResponse:
    """Return a lightweight rule-based suggestion for demo purposes."""

    lowered = payload.code.lower()
    for trigger, suggestion in PYTHON_SUGGESTIONS:
        if lowered.strip().endswith(trigger.strip()):
            return AutocompleteResponse(suggestion=suggestion)

    return AutocompleteResponse(suggestion=GENERIC_SUGGESTION)

