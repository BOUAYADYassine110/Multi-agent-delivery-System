import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_test_drivers():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client.delivery_system
    
    drivers = [
        {
            "email": "driver1@delivery.com",
            "password": "driver123",
            "name": "John Driver",
            "phone": "+1234567890",
            "vehicle_type": "motorcycle",
            "vehicle_number": "ABC-123"
        },
        {
            "email": "driver2@delivery.com",
            "password": "driver123",
            "name": "Sarah Courier",
            "phone": "+1234567891",
            "vehicle_type": "car",
            "vehicle_number": "XYZ-456"
        },
        {
            "email": "driver3@delivery.com",
            "password": "driver123",
            "name": "Mike Express",
            "phone": "+1234567892",
            "vehicle_type": "van",
            "vehicle_number": "DEF-789"
        }
    ]
    
    for driver_data in drivers:
        existing = await db.couriers.find_one({"email": driver_data["email"]})
        if existing:
            print(f"✓ {driver_data['name']} already exists")
            continue
        
        driver = {
            "email": driver_data["email"],
            "password_hash": pwd_context.hash(driver_data["password"]),
            "name": driver_data["name"],
            "phone": driver_data["phone"],
            "vehicle_type": driver_data["vehicle_type"],
            "vehicle_number": driver_data["vehicle_number"],
            "status": "available",
            "current_lat": None,
            "current_lng": None,
            "assigned_order_id": None,
            "rating": 5.0,
            "total_deliveries": 0,
            "created_at": datetime.utcnow()
        }
        
        result = await db.couriers.insert_one(driver)
        print(f"✓ Created {driver_data['name']} (ID: {result.inserted_id})")
    
    print("\n=== Test Driver Accounts ===")
    print("Email: driver1@delivery.com | Password: driver123")
    print("Email: driver2@delivery.com | Password: driver123")
    print("Email: driver3@delivery.com | Password: driver123")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(create_test_drivers())
