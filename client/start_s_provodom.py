from url_sledopyt import add_remote_path

# Адрес, по которому запущен сервер.
REMOTE_ROOT = "http://127.0.0.1:8000"
add_remote_path(REMOTE_ROOT)

import paket_na_provode
from paket_na_provode.schetovod import add, multiply

print("Удалённый пакет:", paket_na_provode.PACKAGE_NAME)
print("add(7, 5) =", add(7, 5))
print("multiply(7, 5) =", multiply(7, 5))
