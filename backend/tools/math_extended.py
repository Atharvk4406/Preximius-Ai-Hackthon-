def check_prime_fibonacci(operation: str = "check_prime", number: int = 17) -> dict:
    """
    Logic-based mathematical tool for Prime checking and Fibonacci calculation.
    Operations: 'check_prime', 'fibonacci_nth', 'fibonacci_sequence'.
    """
    if number is None:
        return {"error": "A valid integer 'number' is required."}

    try:
        n = int(number)
    except (ValueError, TypeError):
        return {"error": f"Invalid integer: {number}"}

    op = operation.lower().strip() if operation else "check_prime"

    if op == "check_prime":
        if n < 2:
            return {"number": n, "is_prime": False, "reason": "Numbers less than 2 are not prime."}
        
        is_prime = True
        factors = []
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0:
                is_prime = False
                factors.append(i)
                factors.append(n // i)
                break
        
        return {
            "number": n,
            "is_prime": is_prime,
            "operation": "check_prime",
            "message": f"{n} is {'a PRIME' if is_prime else 'NOT a prime'} number."
        }

    elif op == "fibonacci_nth":
        if n < 0:
            return {"error": "Fibonacci index must be a non-negative integer."}
        if n > 1000:
            return {"error": "Fibonacci index too large (max 1000)."}

        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b

        return {
            "n": n,
            "fibonacci_value": a,
            "operation": "fibonacci_nth",
            "message": f"The {n}-th Fibonacci number is {a}."
        }

    elif op == "fibonacci_sequence":
        if n < 1 or n > 50:
            return {"error": "Sequence length must be between 1 and 50."}

        seq = []
        a, b = 0, 1
        for _ in range(n):
            seq.append(a)
            a, b = b, a + b

        return {
            "count": n,
            "sequence": seq,
            "operation": "fibonacci_sequence",
            "message": f"First {n} Fibonacci numbers: {seq}"
        }

    return {"error": f"Unsupported operation '{operation}'. Choose 'check_prime', 'fibonacci_nth', or 'fibonacci_sequence'."}
