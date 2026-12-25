# qarayzig-weather

Небольшая библиотека для получения текущей погоды через OpenWeather API.

## Установка

```bash
pip install qarayzig-weather
```

## Использование

Получите API-ключ на https://openweathermap.org/api и задайте его в переменной окружения `OPENWEATHER_API_KEY`.

```python
import os
from qarayzig_weather import OpenWeatherClient

weather = OpenWeatherClient(os.environ["OPENWEATHER_API_KEY"])
data = weather.current_weather("Saint Petersburg")

print(data["city"])
print(data["temperature"])
print(data["description"])
```

Температура возвращается в градусах Цельсия. Метод возвращает город, температуру, ощущаемую температуру, влажность, давление, описание и скорость ветра.

## Тесты

```bash
python -m unittest discover -s tests -v
```

## Репозиторий

https://github.com/qarayzig/python-5sem
