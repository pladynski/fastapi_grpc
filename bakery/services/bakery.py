from dataclasses import dataclass

_mock_desserts = {
    "cookie": 10,
    "donut": 5,
    "gelato": 0
}


@dataclass
class OrderResponse:
    order_status: str = ""


class BakeryBaseService:

    @staticmethod
    def get_order(order: str) -> OrderResponse:
        desserts_stock = _mock_desserts.get(order)

        if desserts_stock is None:
            raise LookupError("Dessert not Found")

        if desserts_stock == 0:
            raise LookupError("Dessert out of stock")

        return OrderResponse(order_status="Delivery!")
