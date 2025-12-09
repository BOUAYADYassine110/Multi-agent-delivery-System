import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from api.models.order import Order

async def check_orders():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    await init_beanie(database=client.delivery_system, document_models=[Order])
    
    all_orders = await Order.find_all().to_list()
    print(f"\n=== Total Orders: {len(all_orders)} ===\n")
    
    for order in all_orders:
        print(f"ID: {order.id}")
        print(f"Tracking: {order.tracking_number}")
        print(f"Status: {order.status}")
        print(f"Sender: {order.sender_name}")
        print(f"Receiver: {order.receiver_name}")
        print("-" * 50)

if __name__ == "__main__":
    asyncio.run(check_orders())
