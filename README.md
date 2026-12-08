# fastapi_grpc
FastAPI with gRPC Servers

# Graftcode version

This fork replaces the gRPC calls from the FastAPI `app` to the `bakery`, `bar` and `kitchen` services with [Graftcode](https://www.graftcode.com). The topology stays the same: each of the three services is still its own process (now hosted by Graftcode Gateway `gg` on ports 50051, 50052 and 50053) and keeps its own stock data. `app` is still the FastAPI service on port 8000, and it calls the three services over the network through grafts that Graftcode generated from their Python code. The HTTP API of `app` (`POST /api/restaurants`, status codes, JSON bodies) is unchanged.

## What changed

- `bakery|bar|kitchen/services/*.py`: the gRPC servicer is replaced in place by a plain class with a static, type-hinted method, `get_order(order: str) -> OrderResponse`, where `OrderResponse` is a dataclass with `order_status` (it replaces the protobuf message). Where the servicer raised a gRPC `NOT_FOUND` with `"... not Found"` or `"... out of stock"`, the method raises `LookupError` with the same text. The stock dictionaries are prefixed with `_` so they are not exposed through the graft.
- `bakery|bar|kitchen/main.py`: the `grpc.server` bootstrap is replaced by `os.execvp` of `gg`, so `python main.py` still starts the service. The port can be overridden with `PORT` and `HTTP_PORT`.
- `bakery|bar|kitchen/pyproject.toml`: a `[project]` table (name, version, `requires-python`) that `gg` reads, and the `grpcio`, `grpcio-tools` and `grpc-interceptor` dependencies are removed.
- `app/api/dependencies/grpc/*.py`: `BakeryClient`, `BarClient` and `KitchenClient` keep their names and `get_order(order)` signatures. They now call the generated graft instead of a gRPC stub. As before, they return `{"order_status": ...}`, and a service-side error becomes its message text, as `rpc_error.details()` did. `business_logic/restaurants.py` and the routes are unchanged.
- `app/core/config.py`: the service addresses include the port and can be set with `GRPC_BAKERY`, `GRPC_BAR` and `GRPC_KITCHEN` (defaults `bakery:50051`, `bar:50052`, `kitchen:50053`). `app/pyproject.toml` replaces `grpcio`/`grpcio-tools` with the three graft packages.
- Deleted: the three `.proto` files and all committed `pb/*_pb2*.py` stubs (4 copies). There is nothing to compile any more.
- `.gitignore`: `.graftcode/` (binaries that `gg` extracts at startup).
- Not converted: `docker-compose.yaml` and the Dockerfiles are unchanged. They still describe the gRPC setup, the images do not contain `gg`, and they were not tested with this version. Use the local run below.

The graft package names contain a short hash (for example `graft-pypi-bakery-hashid-exhmcx`) because `gg` is started with `--types` so that only the service class and its DTO are exposed. The name stayed the same across gateway restarts.

## Diff vs. upstream `4e2b63b` (`git diff --numstat -M`, README excluded)

| Scope | Files | Added | Removed |
|---|---:|---:|---:|
| Caller `app`: three clients, `config.py`, `pyproject.toml` | 5 | 66 | 50 |
| Producers `bakery`, `bar`, `kitchen`: `services/*.py`, `main.py`, `pyproject.toml` | 9 | 81 | 123 |
| Python code only (`*.py`, without the deleted `pb` stubs) | 10 | 129 | 162 |
| Everything except README, `.proto` and `pb` stubs (incl. `.gitignore`) | 15 | 150 | 173 |
| Deleted `.proto` files and generated `pb` stubs | 19 | 0 | 621 |
| Everything except README | 34 | 150 | 794 |

## How to run locally

Requirements: Python ≥ 3.10 and `gg` ([install](https://github.com/grft-dev/graftcode)). If `gg` does not find libpython, set `HYPERTUBE_PYTHON_RUNTIME_PATH=/path/to/libpython3.12.so`.

```bash
# 1. the three services, each its own process hosted by Graftcode Gateway (start them one after another)
python3.12 -m venv .venv-svc && .venv-svc/bin/pip install "pydantic>=2.6.4" "python-dotenv>=1.0.1"
(cd bakery  && ../.venv-svc/bin/python main.py) &   # ws://localhost:50051/ws, Vision UI http://localhost:50051
(cd bar     && ../.venv-svc/bin/python main.py) &   # ws://localhost:50052/ws
(cd kitchen && ../.venv-svc/bin/python main.py) &   # ws://localhost:50053/ws
# each gg prints: pip install --extra-index-url https://grft.dev/simple/<key>__free graft-pypi-<service>-hashid-<id>==0.1.0

# 2. app: the same FastAPI service, calling the three services through the grafts
python3.12 -m venv .venv-app && .venv-app/bin/pip install \
  --extra-index-url <bakery index URL> --extra-index-url <bar index URL> --extra-index-url <kitchen index URL> \
  "fastapi>=0.110.1,<0.111" "uvicorn>=0.29.0,<0.30" "pydantic-settings>=2.2.1" "python-dotenv>=1.0.1" \
  graft-pypi-bakery-hashid-exhmcx==0.1.0 graft-pypi-bar-hashid-6yfak4==0.1.0 graft-pypi-kitchen-hashid-4h2d8c==0.1.0
cd app && TITLE="FastAPI gRPC" GRPC_BAKERY=localhost:50051 GRPC_BAR=localhost:50052 GRPC_KITCHEN=localhost:50053 \
  ../.venv-app/bin/uvicorn main:app --port 8000

curl -X POST localhost:8000/api/restaurants -H 'content-type: application/json' \
  -d '{"drink":"coffee","meal":"fish","dessert":"gelato"}'
# {"order_id":"...","drink":"Delivery!","meal":"Meal not Found","dessert":"Dessert out of stock"}
```

`TITLE` is required by FastAPI's OpenAPI setup. Upstream reads it from `app/.env`, which is not in the repository.

Calling a service from any other Python process works the same way:

```python
from graft_pypi_kitchen_4h2d8c import GraftConfig
from graft_pypi_kitchen_4h2d8c.services.kitchen import KitchenBaseService
GraftConfig.host = "ws://localhost:50053/ws"
GraftConfig.stateless = True
print(KitchenBaseService.get_order("pizza").order_status)   # Delivery!
```

## Smoke test (2026-12-08, fresh clone of this fork, real processes)

- Upstream `4e2b63b` (three `grpc.server` processes plus the FastAPI app with gRPC stubs, April 2024 dependency versions) and this version ran with the same 9 HTTP requests to `app`: `GET /`, orders where everything is available, out of stock, not found, mixed, one without `order_id`, and two that fail validation (422). The status codes and response bodies were identical. The only difference is the randomly generated default `order_id`, which was masked in the comparison. Both runs used fastapi 0.110.1 and pydantic 2.6.4.
- `bakery`, `bar` and `kitchen` (each a `gg` process) and `app` (uvicorn) ran as four separate processes. During the run, the only established TCP client of the three gateway ports was the `app` process, with one connection per service.
- With `kitchen` stopped, the order still returned 201 and the `meal` field carried the connection error ("WebSocket connection to ws://localhost:50053/ws failed: [Errno 111] Connection refused ..."). Upstream behaves the same way and returns the gRPC error text ("failed to connect to all addresses ... Connection refused"). After `kitchen` was restarted, the same `app` process got `Delivery!` again. The same check was done for `bar`.
- In this run `bar` used port 50054 in both versions, because 50052 was taken by another process on the test machine. The code defaults are unchanged.
- The upstream repo has no automated tests.

Links: [graftcode.com](https://www.graftcode.com), [gRPC vs. Graftcode](https://www.graftcode.com/compare/grpc), [Python quick start: expose a backend](https://docs.graftcode.com/quick-start/expose-backend/python), [connect microservices (Python)](https://docs.graftcode.com/quick-start/connect-microservices/python). Graftcode is free to use; only the Enterprise plan is paid.
