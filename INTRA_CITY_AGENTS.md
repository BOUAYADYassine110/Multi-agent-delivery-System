# Intra-City Delivery Agent System

## 6 Consolidated Agents

### 1. **Coordinator Agent**
**File**: `agents/intra_city/coordinator_agent.py`

**Role**: Orchestrate entire intra-city delivery workflow

**Responsibilities**:
- Coordinate all agents
- Ensure workflow completion
- Handle agent failures
- Manage task sequencing

---

### 2. **Client Service Agent**
**File**: `agents/intra_city/client_service_agent.py`

**Role**: Handle all customer interactions

**Responsibilities**:
- Validate order details
- Send notifications (order created, picked up, delivered)
- Handle customer inquiries
- Process feedback

**Tasks**:
- `create_validate_order_task()` - Validate addresses and package details
- `create_send_notification_task()` - Send SMS/email/push notifications

---

### 3. **Pricing Agent**
**File**: `agents/intra_city/pricing_agent.py`

**Role**: Calculate delivery costs

**Responsibilities**:
- Calculate base price
- Apply distance/weight factors
- Apply service type multipliers (standard/express/overnight)
- Apply promotions/discounts
- Generate price breakdown

**Tasks**:
- `create_calculate_price_task()` - Calculate final delivery price

---

### 4. **Smart Routing Agent** ⭐
**File**: `agents/intra_city/smart_routing_agent.py`

**Role**: Handle all routing operations

**Responsibilities**:
- Calculate optimal routes using OSRM API
- Monitor traffic conditions in real-time
- Monitor weather conditions
- Detect route issues (accidents, closures)
- Automatically reroute when needed
- Provide turn-by-turn navigation
- Calculate ETA

**Tasks**:
- `create_calculate_route_task()` - Initial route calculation
- `create_monitor_route_task()` - Continuous monitoring
- `create_reroute_task()` - Recalculate route when conditions change

**APIs Used**:
- OSRM (routing)
- Open-Meteo (weather)
- Traffic data sources

---

### 5. **Courier Management Agent** ⭐
**File**: `agents/intra_city/courier_management_agent.py`

**Role**: Manage all courier operations

**Responsibilities**:
- Find available couriers near pickup
- Assign best courier (distance, vehicle type, rating)
- Track courier locations
- Manage courier status (available/busy/offline)
- Handle delivery execution
- Verify delivery proof (photo/signature)
- Calculate courier performance metrics

**Tasks**:
- `create_assign_courier_task()` - Assign order to courier
- `create_track_courier_task()` - Track courier location
- `create_verify_delivery_task()` - Verify delivery completion

---

### 6. **Tracking & Monitoring Agent** ⭐
**File**: `agents/intra_city/tracking_monitoring_agent.py`

**Role**: Real-time tracking and system monitoring

**Responsibilities**:
- Broadcast location updates via WebSocket
- Update ETA dynamically
- Log tracking events
- Monitor system performance
- Generate analytics reports
- Track delivery metrics

**Tasks**:
- `create_broadcast_location_task()` - Send location to customers
- `create_update_eta_task()` - Recalculate ETA
- `create_generate_analytics_task()` - Generate reports

---

## Workflow Example

### New Order Flow:
```
1. Order Created
   ↓
2. Client Service Agent → Validate order
   ↓
3. Pricing Agent → Calculate price
   ↓
4. Smart Routing Agent → Calculate optimal route
   ↓
5. Courier Management Agent → Assign courier
   ↓
6. Coordinator Agent → Confirm workflow complete
```

### Active Delivery Flow:
```
Courier picks up package
   ↓
Smart Routing Agent → Monitor traffic/weather every 5 min
   ↓
If traffic detected → Reroute automatically
   ↓
Courier Management Agent → Track location every 10 sec
   ↓
Tracking Agent → Broadcast to customer
   ↓
Update ETA dynamically
   ↓
Courier delivers
   ↓
Courier Management Agent → Verify proof
   ↓
Client Service Agent → Send completion notification
```

---

## Integration

### Backend Service
**File**: `backend/api/services/intra_city_workflow.py`

**Methods**:
- `process_new_order(order_data)` - Handle new order
- `monitor_active_delivery(order_id, route_data)` - Monitor delivery
- `handle_delivery_completion(order_id, proof_data)` - Complete delivery

### Usage in API:
```python
from backend.api.services.intra_city_workflow import IntraCityWorkflow

workflow = IntraCityWorkflow()
await workflow.process_new_order(order_data)
```

---

## Next Steps

1. ✅ Agents created
2. ✅ Tasks defined
3. ✅ Workflow service created
4. ⏳ Integrate with order creation API
5. ⏳ Build driver dashboard
6. ⏳ Implement WebSocket for live tracking
7. ⏳ Add courier model to database
8. ⏳ Create driver mobile app/simulator

---

## Benefits of Consolidated Approach

✅ **Fewer agents** = Simpler coordination
✅ **Related tasks grouped** = Logical organization
✅ **Faster execution** = Less handoffs between agents
✅ **Easier maintenance** = Clear responsibilities
✅ **Scalable** = Easy to add new tasks to existing agents
