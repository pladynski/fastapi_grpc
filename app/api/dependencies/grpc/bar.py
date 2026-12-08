from hypertube.utils.exception.HypertubeException import HypertubeException
from websockets.exceptions import WebSocketException

from core.config import settings
from graft_pypi_bar_6yfak4 import GraftConfig
from graft_pypi_bar_6yfak4.services.bar import BarBaseService

# graft of the Bar service hosted by Graftcode Gateway (gg) in the bar process
GraftConfig.host = f"ws://{settings.grpc_bar}/ws"
GraftConfig.stateless = True


class BarClient(object):
    def __init__(self):
        self.stub = BarBaseService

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
