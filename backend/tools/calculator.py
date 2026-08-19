import math
import re

def calculate(expression: str) -> dict:
    """
    Safely evaluates mathematical expressions and natural language math queries.
    Supports arithmetic (+, -, *, /, %, **), percentages, sqrt, sin, cos, tan, log, factorial, etc.
    Handles division by zero and invalid input gracefully.
    """
    if not expression or not isinstance(expression, str):
        return {"error": "Expression must be a non-empty string."}
    
    expr_clean = expression.strip()

    # Preprocessing natural language math phrases
    # Replace word operators
    expr_clean = re.sub(r'\bplus\b', '+', expr_clean, flags=re.IGNORECASE)
    expr_clean = re.sub(r'\bminus\b', '-', expr_clean, flags=re.IGNORECASE)
    expr_clean = re.sub(r'\btimes\b|\bmultiplied\s+by\b', '*', expr_clean, flags=re.IGNORECASE)
    expr_clean = re.sub(r'\bdivided\s+by\b|\bover\b', '/', expr_clean, flags=re.IGNORECASE)
    expr_clean = re.sub(r'\bmodulo\b|\bmod\b', '%', expr_clean, flags=re.IGNORECASE)
    
    # Handle "X% of Y" -> (X / 100) * Y
    pct_of_match = re.search(r'([\d\.]+)\s*%\s*(?:of|\*)\s*([\d\.]+)', expr_clean, flags=re.IGNORECASE)
    if pct_of_match:
        pct_val = float(pct_of_match.group(1))
        base_val = float(pct_of_match.group(2))
        res = (pct_val / 100.0) * base_val
        formatted_res = int(res) if res.is_integer() else round(res, 4)
        return {
            "expression": expression,
            "result": formatted_res,
            "formatted": f"{pct_val}% of {base_val} = {formatted_res}"
        }

    # Remove commas in numbers (e.g. 1,000 -> 1000)
    expr_clean = re.sub(r'(?<=\d),(?=\d)', '', expr_clean)

    # Handle percentage standalone (e.g. 50%) -> (50/100)
    expr_clean = re.sub(r'([\d\.]+)%', r'(\1/100.0)', expr_clean)

    # Replace ^ with ** for power
    expr_clean = expr_clean.replace("^", "**")

    allowed_names = {
        "sqrt": math.sqrt,
        "pow": math.pow,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "exp": math.exp,
        "abs": abs,
        "round": round,
        "pi": math.pi,
        "e": math.e,
        "factorial": math.factorial
    }

    # Security check: only allow numbers, math operators, allowed function names, spaces, parentheses
    safe_pattern = r'^[0-9\+\-\*\/\%\.\(\)\,\s\w\*\*]+$'
    if not re.match(safe_pattern, expr_clean):
        return {"error": f"Invalid characters detected in expression: '{expression}'"}

    try:
        result = eval(expr_clean, {"__builtins__": {}}, allowed_names)
        if isinstance(result, (int, float)):
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            elif isinstance(result, float):
                result = round(result, 6)
        return {
            "expression": expression,
            "result": result,
            "formatted": f"{expression} = {result}"
        }
    except ZeroDivisionError:
        return {"error": "Division by zero is not allowed.", "expression": expression}
    except ValueError as e:
        return {"error": f"Value error in calculation: {str(e)}", "expression": expression}
    except Exception as e:
        return {"error": f"Failed to evaluate expression: {str(e)}", "expression": expression}
