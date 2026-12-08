from hypertube.utils.exception.HypertubeException import HypertubeException
from websockets.exceptions import WebSocketException

from core.config import settings
from graft_pypi_kitchen_4h2d8c import GraftConfig
from graft_pypi_kitchen_4h2d8c.services.kitchen import KitchenBaseService

# graft of the Kitchen service hosted by Graftcode Gateway (gg) in the kitchen process
GraftConfig.host = f"ws://{settings.grpc_kitchen}/ws"
GraftConfig.stateless = True


class KitchenClient(object):
    def __init__(self):
        self.stub = KitchenBaseService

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
