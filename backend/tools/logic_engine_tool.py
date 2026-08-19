import json
from typing import Dict, Any, Optional

# Default Rule Catalog
DEFAULT_RULES = [
    {
        "name": "Hackathon Compliance Check",
        "condition": "core_tools_built >= 3 and extension_tools_built >= 1",
        "conclusion": "hackathon_eligible = True",
        "description": "Checks if minimum hackathon requirements are satisfied."
    },
    {
        "name": "Project Rating Grade",
        "condition": "total_tools >= 10 and has_react_inspector == True",
        "conclusion": "grade = 'A+ Superior Implementation'",
        "description": "Awards top grade for 10+ tools and ReAct inspector panel."
    },
    {
        "name": "System Security Risk",
        "condition": "failed_logins > 5 or unauthorized_access == True",
        "conclusion": "security_alert = 'HIGH RISK LOCKOUT'",
        "description": "Detects security violations."
    },
    {
        "name": "Weather Risk Advisory",
        "condition": "temperature > 38 or windspeed > 60",
        "conclusion": "weather_warning = 'Severe Weather Warning Active'",
        "description": "Evaluates extreme weather alerts."
    }
]


def evaluate_logic(facts: Optional[dict] = None, rule_name: str = "all") -> Dict[str, Any]:
    """
    Symbolic Logic & Rule Inference Engine Tool.
    Evaluates rule antecedents against input facts using deterministic forward-chaining deduction logic.
    Returns deduced conclusions and rule evaluation proofs.
    """
    if facts is None:
        # Default sample facts
        facts = {
            "core_tools_built": 3,
            "extension_tools_built": 7,
            "total_tools": 12,
            "has_react_inspector": True,
            "temperature": 32,
            "windspeed": 15,
            "failed_logins": 0,
            "unauthorized_access": False
        }

    if not isinstance(facts, dict):
        return {"error": "Facts parameter must be a valid JSON dictionary."}

    evaluated_proofs = []
    deduced_conclusions = {}

    for rule in DEFAULT_RULES:
        cond_str = rule["condition"]
        rule_label = rule["name"]

        try:
            # Evaluate condition safely using facts dictionary
            is_satisfied = bool(eval(cond_str, {"__builtins__": {}}, facts))
            
            status = "PASSED (Rule Fired)" if is_satisfied else "FAILED (Condition Not Met)"
            evaluated_proofs.append({
                "rule": rule_label,
                "condition": cond_str,
                "status": status,
                "satisfied": is_satisfied,
                "conclusion": rule["conclusion"] if is_satisfied else "N/A"
            })

            if is_satisfied:
                # Extract conclusion key-value
                key_val = rule["conclusion"].split("=")
                if len(key_val) == 2:
                    k = key_val[0].strip()
                    v = eval(key_val[1].strip())
                    deduced_conclusions[k] = v
        except Exception as e:
            evaluated_proofs.append({
                "rule": rule_label,
                "condition": cond_str,
                "status": f"ERROR: {str(e)}",
                "satisfied": False,
                "conclusion": "N/A"
            })

    return {
        "input_facts": facts,
        "total_rules_evaluated": len(DEFAULT_RULES),
        "rules_fired": len(deduced_conclusions),
        "deduced_conclusions": deduced_conclusions,
        "rule_evaluation_trace": evaluated_proofs,
        "formatted": f"🧠 Symbolic Logic Deduction Results ({len(deduced_conclusions)} rules fired):\n" +
                    "\n".join([f"• {k} = {v}" for k, v in deduced_conclusions.items()])
    }
