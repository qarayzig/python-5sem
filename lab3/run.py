import os
import subprocess
import sys
import time
from pathlib import Path

import grpc
import requests

ms = Path(__file__).resolve().parent / "microservices"
python = sys.executable
base = "http://127.0.0.1:8000"
api = base + "/api/v1/recommendations?user_id=1"
env = dict(os.environ, RECOMMENDATIONS_HOST="127.0.0.1", RECOMMENDATIONS_PORT="50051",
           PORT="50051", MARKETPLACE_URL=base, PYTHONUTF8="1")


def generate(folder, schema):
    subprocess.run([python, "-m", "grpc_tools.protoc", "-I", str(schema.parent),
                    "--python_out=.", "--pyi_out=.", "--grpc_python_out=.", str(schema)],
                   cwd=ms / folder, check=True)


def check(url, expected):
    response = requests.get(url, timeout=5)
    print(response.status_code, response.text, flush=True)
    assert response.status_code == expected


def main():
    children = []
    schema = ms / "protos/recommendations.proto"
    for folder in ("recommendations", "marketplace"):
        generate(folder, schema)
    try:
        rec = subprocess.Popen([python, "recommendations.py"], cwd=ms / "recommendations", env=env)
        children.append(rec)
        with grpc.insecure_channel("127.0.0.1:50051") as channel:
            grpc.channel_ready_future(channel).result(timeout=10)
        web = subprocess.Popen([python, "-m", "uvicorn", "marketplace:app", "--port", "8000"],
                               cwd=ms / "marketplace", env=env)
        children.append(web)
        for _ in range(60):
            if any(p.poll() is not None for p in children):
                raise RuntimeError("Проверь, свободны ли порты 50051 и 8000")
            try:
                if requests.get(base + "/openapi.json", timeout=1).ok:
                    break
            except requests.ConnectionError:
                pass
            time.sleep(0.25)
        else:
            raise TimeoutError("Marketplace не запустился")
        print(base + "/docs", flush=True)
        if "--check" in sys.argv:
            for folder in ("recommendations", "marketplace"):
                subprocess.run([python, "-m", "pytest", "-q"], cwd=ms / folder, env=env, check=True)
            check(api + "&category=science_fiction&max_results=2", 200)
            check(api + "&max_results=50", 422)
            rec.terminate()
            rec.wait()
            check(api, 503)
        else:
            print("Остановка: Ctrl+C", flush=True)
            while all(p.poll() is None for p in children):
                time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        for p in reversed(children):
            if p.poll() is None:
                p.terminate()
                p.wait()


if __name__ == "__main__":
    main()
