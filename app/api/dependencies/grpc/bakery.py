from hypertube.utils.exception.HypertubeException import HypertubeException
from websockets.exceptions import WebSocketException

from core.config import settings
from graft_pypi_bakery_exhmcx import GraftConfig
from graft_pypi_bakery_exhmcx.services.bakery import BakeryBaseService

# graft of the Bakery service hosted by Graftcode Gateway (gg) in the bakery process
GraftConfig.host = f"ws://{settings.grpc_bakery}/ws"
GraftConfig.stateless = True


class BakeryClient(object):
    def __init__(self):
        self.stub = BakeryBaseService

    def get_order(self, order):
        try:
            stub = self.stub.get_order(order)

            return {
                "order_status": stub.order_status
            }

        except HypertubeException as rpc_error:
            return {
                "order_status": rpc_error.args[1]
            }

        except (OSError, WebSocketException) as error:
            return {
                "order_status": str(error)
            }
