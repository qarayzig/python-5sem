import requests

from .exceptions import APIKeyError, CityNotFoundError, ServiceError


class OpenWeatherClient:
    API_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self, api_key, units="metric", language="ru", timeout=10):
        if not api_key:
            raise APIKeyError("Укажите API-ключ OpenWeather.")
        self.api_key = api_key
        self.units = units
        self.language = language
        self.timeout = timeout

    def current_weather(self, city):
        if not city or not city.strip():
            raise ValueError("Название города не должно быть пустым.")

        params = {
            "q": city,
            "appid": self.api_key,
            "units": self.units,
            "lang": self.language,
        }

        try:
            response = requests.get(self.API_URL, params=params, timeout=self.timeout)
        except requests.RequestException as error:
            raise ServiceError(f"Ошибка соединения с OpenWeather: {error}") from error

        if response.status_code == 401:
            raise APIKeyError("Неверный API-ключ OpenWeather.")
        if response.status_code == 404:
            raise CityNotFoundError(f"Город «{city}» не найден.")
        if response.status_code != 200:
            raise ServiceError(f"Ошибка OpenWeather: HTTP {response.status_code}.")

        try:
            data = response.json()
            return {
                "city": data["name"],
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "description": data["weather"][0]["description"],
                "wind_speed": data.get("wind", {}).get("speed"),
            }
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise ServiceError("Неожиданный формат ответа OpenWeather.") from error
