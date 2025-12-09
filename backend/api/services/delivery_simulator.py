import asyncio
from datetime import datetime
from api.models.order import Order
from api.services.data_logger import DataLogger
import logging

logger = logging.getLogger(__name__)

class DeliverySimulator:
    """Background service that simulates driver movement for active deliveries"""
    
    active_simulations = {}
    
    @classmethod
    async def start_delivery_simulation(cls, order_id: str):
        """Start simulating driver movement for an order"""
        
        if order_id in cls.active_simulations:
            logger.info(f"Simulation already running for order {order_id}")
            return
        
        order = await Order.get(order_id)
        if not order or order.status != "picked_up":
            return
        
        # Combine pickup route + delivery route
        pickup_route = order.pickup_route_geometry or []
        delivery_route = order.route_geometry or []
        full_route = pickup_route + delivery_route
        
        if not full_route:
            logger.warning(f"No route available for order {order_id}")
            return
        
        # Calculate timing
        estimated_duration = (order.route_duration or 600) + 300  # Add 5 min for pickup
        total_points = len(full_route)
        interval = max(1, estimated_duration / total_points)  # Seconds per point
        
        logger.info(f"Starting simulation for order {order_id}: {total_points} points over {estimated_duration}s")
        
        # Store task reference
        task = asyncio.create_task(cls._simulate_movement(order_id, full_route, interval))
        cls.active_simulations[order_id] = task
    
    @classmethod
    async def _simulate_movement(cls, order_id: str, route: list, interval: float):
        """Simulate driver moving along route"""
        
        try:
            for i, coord in enumerate(route):
                # Check if order still exists and is active
                order = await Order.get(order_id)
                if not order or order.status not in ["picked_up", "in_transit"]:
                    logger.info(f"Stopping simulation for {order_id}: status changed")
                    break
                
                lng, lat = coord
                
                # Update order location
                order.current_lat = lat
                order.current_lng = lng
                if order.status == "picked_up" and i == 0:
                    order.status = "in_transit"
                await order.save()
                
                # Log event periodically
                if i % 10 == 0:
                    try:
                        await DataLogger.log_delivery_event(
                            order_id=order_id,
                            event_type="location_update",
                            location_lat=lat,
                            location_lng=lng,
                            notes=f"Driver moving: {i}/{len(route)} points"
                        )
                    except:
                        pass
                
                # Wait before next update
                await asyncio.sleep(interval)
            
            # Delivery complete
            order = await Order.get(order_id)
            if order and order.status in ["picked_up", "in_transit"]:
                order.status = "delivered"
                order.current_lat = order.receiver_lat
                order.current_lng = order.receiver_lng
                order.updated_at = datetime.utcnow()
                await order.save()
                
                await DataLogger.log_delivery_event(
                    order_id=order_id,
                    event_type="order_delivered",
                    location_lat=order.receiver_lat,
                    location_lng=order.receiver_lng,
                    notes="Delivery completed automatically"
                )
                
                logger.info(f"Simulation completed for order {order_id}")
        
        except Exception as e:
            logger.error(f"Simulation error for {order_id}: {e}")
        
        finally:
            # Clean up
            if order_id in cls.active_simulations:
                del cls.active_simulations[order_id]
    
    @classmethod
    async def stop_simulation(cls, order_id: str):
        """Stop simulation for an order"""
        if order_id in cls.active_simulations:
            cls.active_simulations[order_id].cancel()
            del cls.active_simulations[order_id]
