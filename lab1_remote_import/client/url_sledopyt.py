import sys
from urllib.parse import urljoin, urlparse

import requests
from importlib.abc import Loader, PathEntryFinder
from importlib.util import spec_from_loader


class URLLoader(Loader):
    def create_module(self, spec):
        return None

    def exec_module(self, module):
        url = module.__spec__.origin
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
        except requests.RequestException as error:
            raise ImportError(f"Не удалось загрузить {url}: {error}") from error

        code = compile(response.content, url, "exec")
        exec(code, module.__dict__)


class URLFinder(PathEntryFinder):
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/") + "/"

    def file_exists(self, url):
        try:
            response = requests.get(url, timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def find_spec(self, fullname, target=None):
        name = fullname.rsplit(".", 1)[-1]
        loader = URLLoader()

        # Сначала смотрим, нет ли там пакета.
        package_url = urljoin(self.base_url, name + "/__init__.py")
        if self.file_exists(package_url):
            spec = spec_from_loader(
                fullname, loader, origin=package_url, is_package=True
            )
            spec.submodule_search_locations = [
                urljoin(self.base_url, name + "/")
            ]
            return spec

        # Если пакета нет, ищем обычный .py файл.
        module_url = urljoin(self.base_url, name + ".py")
        if self.file_exists(module_url):
            return spec_from_loader(fullname, loader, origin=module_url)

        return None


def url_hook(path_entry):
    parsed = urlparse(path_entry)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ImportError
    return URLFinder(path_entry)


if url_hook not in sys.path_hooks:
    sys.path_hooks.append(url_hook)

sys.path_importer_cache.clear()


def add_remote_path(url):
    if url not in sys.path:
        sys.path.append(url)
    sys.path_importer_cache.pop(url, None)
