from fastapi import HTTPException, status

class DeliveryException(HTTPException):
    """Base exception for delivery system"""
    def __init__(self, detail: str, status_code: int = 500):
        super().__init__(status_code=status_code, detail=detail)

class OrderNotFoundException(DeliveryException):
    def __init__(self, order_id: str):
        super().__init__(f"Order {order_id} not found", status.HTTP_404_NOT_FOUND)

class CourierNotFoundException(DeliveryException):
    def __init__(self, courier_id: str):
        super().__init__(f"Courier {courier_id} not found", status.HTTP_404_NOT_FOUND)

class InvalidOrderStateException(DeliveryException):
    def __init__(self, current_state: str, required_state: str):
        super().__init__(
            f"Invalid order state. Current: {current_state}, Required: {required_state}",
            status.HTTP_400_BAD_REQUEST
        )

class ExternalAPIException(DeliveryException):
    def __init__(self, api_name: str, error: str):
        super().__init__(f"{api_name} API error: {error}", status.HTTP_503_SERVICE_UNAVAILABLE)

class DatabaseException(DeliveryException):
    def __init__(self, operation: str, error: str):
        super().__init__(f"Database {operation} failed: {error}", status.HTTP_500_INTERNAL_SERVER_ERROR)
