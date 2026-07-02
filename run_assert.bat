from typing import Any, Dict


def assert_subset(actual: Dict[str, Any], expected: Dict[str, Any]) -> None:
    errors = []
    for key, expected_value in expected.items():
        actual_value = actual.get(key)
        if actual_value != expected_value:
            errors.append(f"{key}: actual={actual_value}, expected={expected_value}")
    if errors:
        raise AssertionError("Mismatch:\n" + "\n".join(errors))
