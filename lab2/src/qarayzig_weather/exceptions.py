class OpenWeatherError(Exception):
    pass


class APIKeyError(OpenWeatherError):
    pass


class CityNotFoundError(OpenWeatherError):
    pass


class ServiceError(OpenWeatherError):
    pass
