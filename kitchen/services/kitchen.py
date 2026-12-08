from dataclasses import dataclass

_mock_meals = {
    "pasta": 10,
    "pizza": 5,
    "meat": 0
}


@dataclass
class OrderResponse:
    order_status: str = ""


class KitchenBaseService:

    @staticmethod
    def get_order(order: str) -> OrderResponse:
        meals_stock = _mock_meals.get(order)

        if meals_stock is None:
            raise LookupError("Meal not Found")

        if meals_stock == 0:
            raise LookupError("Meal out of stock")

        return OrderResponse(order_status="Delivery!")
