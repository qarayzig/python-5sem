# Лабораторная работа №1

Удалённый импорт Python-пакета.

## Запуск

Установить библиотеку:

pip install -r requirements.txt

В первом терминале запустить сервер:

python -m http.server 8000 --directory rootserver

Во втором терминале:

python client/start_s_provodom.py

Результат:

Удалённый пакет: paket_na_provode
add(7, 5) = 12
multiply(7, 5) = 35