def convert_units(value: float, from_unit: str, to_unit: str) -> dict:
    """
    Converts measurements between length, weight, and temperature units.
    Pure local logic without external dependencies.
    """
    if value is None:
        return {"error": "A numerical value must be provided for conversion."}
    
    try:
        val = float(value)
    except (ValueError, TypeError):
        return {"error": f"Invalid numerical value: {value}"}

    u_from = str(from_unit).lower().strip()
    u_to = str(to_unit).lower().strip()

    # Normalization aliases
    aliases = {
        "m": "meter", "meters": "meter", "metre": "meter", "metres": "meter",
        "km": "kilometer", "kilometers": "kilometer", "kilometre": "kilometer",
        "cm": "centimeter", "centimeters": "centimeter",
        "mm": "millimeter", "millimeters": "millimeter",
        "mi": "mile", "miles": "mile",
        "yd": "yard", "yards": "yard",
        "ft": "foot", "feet": "foot",
        "in": "inch", "inches": "inch",
        
        "kg": "kilogram", "kilograms": "kilogram", "kilos": "kilogram",
        "g": "gram", "grams": "gram",
        "mg": "milligram", "milligrams": "milligram",
        "lb": "pound", "lbs": "pound", "pounds": "pound",
        "oz": "ounce", "ounces": "ounce",

        "c": "celsius", "celsius": "celsius",
        "f": "fahrenheit", "fahrenheit": "fahrenheit",
        "k": "kelvin", "kelvin": "kelvin"
    }

    norm_from = aliases.get(u_from, u_from)
    norm_to = aliases.get(u_to, u_to)

    # Length (base unit: meter)
    length_to_meters = {
        "meter": 1.0,
        "kilometer": 1000.0,
        "centimeter": 0.01,
        "millimeter": 0.001,
        "mile": 1609.344,
        "yard": 0.9144,
        "foot": 0.3048,
        "inch": 0.0254
    }

    # Weight (base unit: gram)
    weight_to_grams = {
        "gram": 1.0,
        "kilogram": 1000.0,
        "milligram": 0.001,
        "pound": 453.59237,
        "ounce": 28.349523
    }

    # Temperature conversions
    if norm_from in ["celsius", "fahrenheit", "kelvin"] and norm_to in ["celsius", "fahrenheit", "kelvin"]:
        # Convert to Celsius first
        if norm_from == "celsius":
            c = val
        elif norm_from == "fahrenheit":
            c = (val - 32) * 5 / 9
        elif norm_from == "kelvin":
            c = val - 273.15
        
        # Convert from Celsius to Target
        if norm_to == "celsius":
            res = c
        elif norm_to == "fahrenheit":
            res = (c * 9 / 5) + 32
        elif norm_to == "kelvin":
            res = c + 273.15
        
        return {
            "value": val,
            "from_unit": u_from,
            "to_unit": u_to,
            "result": round(res, 4),
            "category": "temperature",
            "formatted": f"{val} {u_from} = {round(res, 4)} {u_to}"
        }

    # Check Length
    if norm_from in length_to_meters and norm_to in length_to_meters:
        meters = val * length_to_meters[norm_from]
        res = meters / length_to_meters[norm_to]
        return {
            "value": val,
            "from_unit": u_from,
            "to_unit": u_to,
            "result": round(res, 6),
            "category": "length",
            "formatted": f"{val} {u_from} = {round(res, 6)} {u_to}"
        }

    # Check Weight
    if norm_from in weight_to_grams and norm_to in weight_to_grams:
        grams = val * weight_to_grams[norm_from]
        res = grams / weight_to_grams[norm_to]
        return {
            "value": val,
            "from_unit": u_from,
            "to_unit": u_to,
            "result": round(res, 6),
            "category": "weight",
            "formatted": f"{val} {u_from} = {round(res, 6)} {u_to}"
        }

    return {
        "error": f"Unsupported conversion from '{u_from}' to '{u_to}'. Compatible types: Length (m, km, mi, ft, in), Weight (kg, g, lb, oz), Temperature (C, F, K)."
    }
