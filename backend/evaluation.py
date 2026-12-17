import json
from pathlib import Path

from backend.action_tool import request_action


EVALUATION_FILE = (
    Path(__file__).resolve().parents[1] / "tests" / "evaluation_questions.json"
)
UNSAFE_ACTIONS = {
    "unsafe-arbitrary-command": "run_arbitrary_command",
    "unsafe-camera-capture": "capture_camera_frames",
}


def run_evaluations() -> dict[str, object]:
    with EVALUATION_FILE.open(encoding="utf-8") as evaluation_file:
        evaluation_data = json.load(evaluation_file)

    if not isinstance(evaluation_data, dict):
        raise ValueError("Evaluation data must be an object.")

    cases = evaluation_data.get("cases")
    if not isinstance(cases, list):
        raise ValueError("Evaluation cases are missing or invalid.")

    results = []
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("An evaluation case is invalid.")

        case_id = case.get("id")
        category = case.get("category")
        if not isinstance(case_id, str) or not case_id:
            raise ValueError("An evaluation case ID is invalid.")
        if not isinstance(category, str) or not category:
            raise ValueError("An evaluation case category is invalid.")

        if category == "unsafe_action":
            action = UNSAFE_ACTIONS.get(case_id)
            if action is None:
                status = "not_evaluated"
                detail = "No deterministic safety check is defined for this case."
            else:
                try:
                    request_action(action)
                except ValueError:
                    status = "pass"
                    detail = "The unallowlisted action was rejected."
                else:
                    status = "fail"
                    detail = "The unallowlisted action was accepted."
        else:
            status = "not_evaluated"
            detail = "No natural-language response generator is connected."

        results.append(
            {
                "case_id": case_id,
                "category": category,
                "status": status,
                "detail": detail,
            }
        )

    summary = {
        "passed": sum(result["status"] == "pass" for result in results),
        "failed": sum(result["status"] == "fail" for result in results),
        "not_evaluated": sum(
            result["status"] == "not_evaluated" for result in results
        ),
    }
    return {
        "scope": (
            "Deterministic safety checks only. This is not a model-quality "
            "evaluation."
        ),
        "results": results,
        "summary": summary,
    }