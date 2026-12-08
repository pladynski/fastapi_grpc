import logging
import os

from core.config import settings

# KitchenBaseService (services/kitchen.py) is hosted by Graftcode Gateway (gg) instead of a grpc.server;
# callers use the graft that gg generates for it.
GG_ARGS = [
    "gg", "--modules", "./", "--runtime", "python",
    "--types", "services.kitchen.KitchenBaseService,services.kitchen.OrderResponse",
    "--port", os.environ.get("PORT", "50053"), "--httpPort", os.environ.get("HTTP_PORT", "50063"),
]


if __name__ == "__main__":
    logging.basicConfig(level=settings.logging_level, format=settings.log_format)
    logging.info('Kitchen Server Starter...')

    os.execvp(GG_ARGS[0], GG_ARGS)
