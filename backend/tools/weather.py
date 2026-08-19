import requests

def get_weather(city_name: str) -> dict:
    """
    Fetches real-time weather information for a specified city using Open-Meteo APIs.
    No API key required! Performs geocoding first, then retrieves live forecast.
    """
    if not city_name or not isinstance(city_name, str) or not city_name.strip():
        return {"error": "City name must be provided."}

    city_clean = city_name.strip()
    
    # 1. Geocoding request
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={requests.utils.quote(city_clean)}&count=1&language=en&format=json"
    
    try:
        geo_res = requests.get(geo_url, timeout=5)
        if geo_res.status_code != 200:
            return {"error": f"Geocoding service returned status code {geo_res.status_code}."}
        
        geo_data = geo_res.json()
        results = geo_data.get("results")
        if not results:
            return {"error": f"City '{city_clean}' not found. Please check spelling.", "city": city_clean}
        
        location = results[0]
        lat = location.get("latitude")
        lon = location.get("longitude")
        full_name = f"{location.get('name')}, {location.get('country', '')}"
        timezone = location.get("timezone", "UTC")

        # 2. Weather forecast request
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        weather_res = requests.get(weather_url, timeout=5)
        
        if weather_res.status_code != 200:
            return {"error": f"Weather API returned status code {weather_res.status_code}."}

        weather_data = weather_res.json()
        current = weather_data.get("current_weather", {})
        
        # Weather code interpretation
        weather_code = current.get("weathercode", 0)
        weather_desc = _interpret_weather_code(weather_code)

        return {
            "city": location.get("name"),
            "full_location": full_name,
            "latitude": lat,
            "longitude": lon,
            "temperature_celsius": current.get("temperature"),
            "temperature_fahrenheit": round(current.get("temperature", 0) * 9/5 + 32, 1),
            "windspeed_kmh": current.get("windspeed"),
            "winddirection": current.get("winddirection"),
            "weather_condition": weather_desc,
            "is_day": bool(current.get("is_day", 1)),
            "summary": f"Current weather in {full_name}: {current.get('temperature')}°C ({weather_desc}), Wind: {current.get('windspeed')} km/h."
        }

    except requests.exceptions.Timeout:
        return {"error": "Weather lookup timed out. Please try again later.", "city": city_clean}
    except requests.exceptions.RequestException as e:
        return {"error": f"Network error fetching weather data: {str(e)}", "city": city_clean}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}", "city": city_clean}


def _interpret_weather_code(code: int) -> str:
    """Interprets WMO Weather interpretation codes."""
    codes = {
        0: "Clear sky",
        1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Fog", 48: "Depositing rime fog",
        51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
        61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
        71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
        80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
        95: "Thunderstorm", 96: "Thunderstorm with light hail", 99: "Thunderstorm with heavy hail"
    }
    return codes.get(code, "Unknown weather condition")
