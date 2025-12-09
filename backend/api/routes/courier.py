from fastapi import APIRouter, HTTPException
from typing import List
import logging

from api.models.courier import Courier
from api.models.order import Order
from api.schemas.courier import CourierCreate, CourierResponse, LocationUpdate
from core.exceptions import CourierNotFoundException, OrderNotFoundException, InvalidOrderStateException

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/couriers", tags=["couriers"])

@router.post("/", response_model=CourierResponse)
async def create_courier(courier: CourierCreate):
    db_courier = Courier(**courier.dict())
    await db_courier.insert()
    return db_courier

@router.get("/", response_model=List[CourierResponse])
async def get_couriers():
    return await Courier.find_all().to_list()

@router.get("/{courier_id}", response_model=CourierResponse)
async def get_courier(courier_id: str):
    courier = await Courier.get(courier_id)
    if not courier:
        raise HTTPException(status_code=404, detail="Courier not found")
    return courier

@router.post("/{courier_id}/location")
async def update_location(courier_id: str, location: LocationUpdate):
    try:
        active_order = await Order.find_one({"status": {"$in": ["picked_up", "in_transit"]}})
        
        if active_order:
            active_order.current_lat = location.lat
            active_order.current_lng = location.lng
            await active_order.save()
        
        return {"status": "success", "lat": location.lat, "lng": location.lng}
    except Exception as e:
        logger.error(f"Failed to update location: {e}")
        raise HTTPException(status_code=500, detail="Failed to update location")

@router.get("/{courier_id}/active-order")
async def get_active_order(courier_id: str):
    try:
        active_order = await Order.find_one({"status": {"$in": ["picked_up", "in_transit"]}})
        pending_orders = await Order.find({"status": "pending"}).sort("+created_at").to_list()
        pending_list = [{**order.dict(), "id": str(order.id)} for order in pending_orders]
        
        if active_order:
            return {"order": {**active_order.dict(), "id": str(active_order.id)}, "pending_orders": pending_list}
        
        return {"order": None, "pending_orders": pending_list}
    except Exception as e:
        logger.error(f"Failed to get active order: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{courier_id}/accept/{order_id}")
async def accept_order(courier_id: str, order_id: str):
    from api.services.data_logger import DataLogger
    from api.services.delivery_simulator import DeliverySimulator
    from datetime import datetime
    import httpx
    
    try:
        order = await Order.get(order_id)
        if not order:
            raise OrderNotFoundException(order_id)
        
        if order.status != "pending":
            raise InvalidOrderStateException(order.status, "pending")
        
        # Get available driver with random standby location
        import random
        CASABLANCA_BOUNDS = {'lat_min': 33.52, 'lat_max': 33.62, 'lng_min': -7.70, 'lng_max': -7.50}
        driver_lat = random.uniform(CASABLANCA_BOUNDS['lat_min'], CASABLANCA_BOUNDS['lat_max'])
        driver_lng = random.uniform(CASABLANCA_BOUNDS['lng_min'], CASABLANCA_BOUNDS['lng_max'])
        
        # Get route from driver location to pickup
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                osrm_url = f"http://router.project-osrm.org/route/v1/driving/{driver_lng},{driver_lat};{order.sender_lng},{order.sender_lat}?overview=full&geometries=geojson"
                response = await client.get(osrm_url)
                if response.status_code == 200:
                    data = response.json()
                    if data.get('routes'):
                        order.pickup_route_geometry = data['routes'][0]['geometry']['coordinates']
        except Exception as e:
            logger.error(f"Failed to get pickup route: {e}")
        
        order.status = "picked_up"
        order.courier_start_lat = driver_lat
        order.courier_start_lng = driver_lng
        order.assigned_courier_id = courier_id
        order.current_lat = driver_lat
        order.current_lng = driver_lng
        await order.save()
        
        # Start automatic delivery simulation
        await DeliverySimulator.start_delivery_simulation(order_id)
    
        try:
            await DataLogger.log_delivery_event(
                order_id=order_id,
                event_type="order_accepted",
                location_lat=order.sender_lat,
                location_lng=order.sender_lng,
                notes="Order accepted by driver"
            )
        except Exception as e:
            logger.error(f"Failed to log event: {e}")
        
        try:
            await DataLogger.update_analytics(
                order_id=order_id,
                picked_up_at=datetime.utcnow()
            )
        except Exception as e:
            logger.error(f"Failed to update analytics: {e}")
        
        return {"status": "success", "message": "Order accepted and driver started moving"}
    except (OrderNotFoundException, CourierNotFoundException, InvalidOrderStateException):
        raise
    except Exception as e:
        logger.error(f"Failed to accept order {order_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to accept order")

@router.post("/{courier_id}/complete/{order_id}")
async def complete_delivery(courier_id: str, order_id: str):
    from api.services.data_logger import DataLogger
    from datetime import datetime
    from api.models.analytics import DeliveryAnalytics
    
    try:
        order = await Order.get(order_id)
        if not order:
            raise OrderNotFoundException(order_id)
        
        if order.status not in ["picked_up", "in_transit"]:
            raise InvalidOrderStateException(order.status, "picked_up or in_transit")
        
        order.status = "delivered"
        order.current_lat = order.receiver_lat
        order.current_lng = order.receiver_lng
        await order.save()
    
        try:
            analytics = await DeliveryAnalytics.find_one(DeliveryAnalytics.order_id == order_id)
            
            if analytics and analytics.picked_up_at:
                duration_actual = (datetime.utcnow() - analytics.picked_up_at).total_seconds() / 60
                
                await DataLogger.update_analytics(
                    order_id=order_id,
                    delivered_at=datetime.utcnow(),
                    duration_actual=duration_actual
                )
        except Exception as e:
            logger.error(f"Failed to update analytics: {e}")
        
        try:
            await DataLogger.log_delivery_event(
                order_id=order_id,
                event_type="order_delivered",
                location_lat=order.receiver_lat,
                location_lng=order.receiver_lng,
                notes="Delivery completed"
            )
        except Exception as e:
            logger.error(f"Failed to log event: {e}")
        
        return {"status": "success", "message": "Delivery completed"}
    except (OrderNotFoundException, CourierNotFoundException, InvalidOrderStateException):
        raise
    except Exception as e:
        logger.error(f"Failed to complete delivery {order_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to complete delivery")
