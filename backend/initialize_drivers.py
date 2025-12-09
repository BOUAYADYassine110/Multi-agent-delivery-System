import asyncio
import random
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from api.models.courier import Courier

# Casablanca area bounds
CASABLANCA_BOUNDS = {
    'lat_min': 33.52,
    'lat_max': 33.62,
    'lng_min': -7.70,
    'lng_max': -7.50
}

async def initialize_drivers():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    await init_beanie(database=client.delivery_system, document_models=[Courier])
    
    drivers = await Courier.find_all().to_list()
    
    for driver in drivers:
        if not driver.current_lat or not driver.current_lng:
            driver.current_lat = random.uniform(CASABLANCA_BOUNDS['lat_min'], CASABLANCA_BOUNDS['lat_max'])
            driver.current_lng = random.uniform(CASABLANCA_BOUNDS['lng_min'], CASABLANCA_BOUNDS['lng_max'])
            driver.status = "available"
            await driver.save()
            print(f"Initialized {driver.name} at ({driver.current_lat}, {driver.current_lng})")

if __name__ == "__main__":
    asyncio.run(initialize_drivers())
