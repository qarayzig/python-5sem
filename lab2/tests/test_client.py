import unittest
from unittest.mock import Mock, patch
import requests

from qarayzig_weather import (
    OpenWeatherClient, APIKeyError, CityNotFoundError, ServiceError
)


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.client = OpenWeatherClient("test-key")

    @patch("qarayzig_weather.client.requests.get")
    def test_weather_data(self, get):
        response = Mock(status_code=200)
        response.json.return_value = {
            "name": "Saint Petersburg",
            "main": {"temp": 18.5, "feels_like": 17, "humidity": 60, "pressure": 1005},
            "weather": [{"description": "облачно"}],
            "wind": {"speed": 3.2},
        }
        get.return_value = response
        result = self.client.current_weather("Saint Petersburg")
        self.assertEqual(result["city"], "Saint Petersburg")
        self.assertEqual(result["temperature"], 18.5)

    @patch("qarayzig_weather.client.requests.get")
    def test_bad_key(self, get):
        get.return_value = Mock(status_code=401)
        with self.assertRaises(APIKeyError):
            self.client.current_weather("Saint Petersburg")

    @patch("qarayzig_weather.client.requests.get")
    def test_city_not_found(self, get):
        get.return_value = Mock(status_code=404)
        with self.assertRaises(CityNotFoundError):
            self.client.current_weather("NoSuchCity")

    @patch("qarayzig_weather.client.requests.get")
    def test_connection_error(self, get):
        get.side_effect = requests.ConnectionError("offline")
        with self.assertRaises(ServiceError):
            self.client.current_weather("Saint Petersburg")

    def test_empty_city(self):
        with self.assertRaises(ValueError):
            self.client.current_weather(" ")


if __name__ == "__main__":
    unittest.main()
