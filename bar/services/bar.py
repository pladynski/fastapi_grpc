from dataclasses import dataclass

_mock_drinks = {
    "coffee": 10,
    "soda": 5,
    "beer": 0
}


@dataclass
class OrderResponse:
    order_status: str = ""


class BarBaseService:

    @staticmethod
    def get_order(order: str) -> OrderResponse:
        drinks_stock = _mock_drinks.get(order)

        if drinks_stock is None:
            raise LookupError("Drink not Found")

        if drinks_stock == 0:
            raise LookupError("Drink out of stock")

        return OrderResponse(order_status="Delivery!")
