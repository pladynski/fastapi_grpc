import logging
import os

from core.config import settings

# BakeryBaseService (services/bakery.py) is hosted by Graftcode Gateway (gg) instead of a grpc.server;
# callers use the graft that gg generates for it.
GG_ARGS = [
    "gg", "--modules", "./", "--runtime", "python",
    "--types", "services.bakery.BakeryBaseService,services.bakery.OrderResponse",
    "--port", os.environ.get("PORT", "50051"), "--httpPort", os.environ.get("HTTP_PORT", "50061"),
]


if __name__ == "__main__":
    logging.basicConfig(level=settings.logging_level, format=settings.log_format)
    logging.info('Bakery Server Starter...')

    os.execvp(GG_ARGS[0], GG_ARGS)
