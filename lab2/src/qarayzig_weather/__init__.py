from .client import OpenWeatherClient
from .exceptions import OpenWeatherError, APIKeyError, CityNotFoundError, ServiceError

__all__ = [
    "OpenWeatherClient",
    "OpenWeatherError",
    "APIKeyError",
    "CityNotFoundError",
    "ServiceError",
]

__version__ = "0.1.0"
