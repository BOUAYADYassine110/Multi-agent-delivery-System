# MongoDB Migration Guide

## ✅ Completed Changes

### 1. Dependencies Updated
- Removed: SQLAlchemy, psycopg2-binary
- Added: motor (async MongoDB driver), beanie (ODM)

### 2. Models Converted
- ✅ Order → Beanie Document
- ✅ User → Beanie Document  
- ✅ Courier → Beanie Document
- ✅ DeliveryAnalytics → Beanie Document
- ✅ APICallLog → Beanie Document
- ✅ DeliveryEvent → Beanie Document

### 3. Core Files Updated
- ✅ database.py → MongoDB connection with Motor
- ✅ config.py → MongoDB URL settings
- ✅ main.py → Startup/shutdown events
- ✅ auth.py → Async MongoDB queries

### 4. Routes Updated
- ✅ auth.py → Async MongoDB queries

## 🔧 Setup Instructions

### 1. Install MongoDB
```bash
# Windows (using Chocolatey)
choco install mongodb

# Or download from: https://www.mongodb.com/try/download/community

# Start MongoDB
mongod --dbpath C:\data\db
```

### 2. Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Update .env File
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=delivery_system
SECRET_KEY=your-secret-key
OLLAMA_HOST=http://localhost:11434
```

### 4. Run Backend
```bash
python main.py
```

## 📝 Remaining Routes to Update

You need to update these route files to use async MongoDB queries:

### Pattern to Follow:

**OLD (SQLAlchemy):**
```python
from sqlalchemy.orm import Session
from core.database import get_db

@router.get("/orders")
def get_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    return orders
```

**NEW (MongoDB/Beanie):**
```python
@router.get("/orders")
async def get_orders():
    orders = await Order.find_all().to_list()
    return orders
```

### Files to Update:
- ✅ api/routes/orders.py
- ✅ api/routes/tracking.py
- ✅ api/routes/courier.py
- ✅ api/routes/driver_auth.py
- ✅ api/routes/analytics.py
- ✅ api/services/data_logger.py
- ✅ api/services/route_monitor.py
- ❌ api/routes/delivery.py (if exists)
- ❌ api/routes/pricing.py (if exists)
- ❌ api/routes/agents.py (if exists)

## 🔍 MongoDB Query Cheat Sheet

### Find Operations
```python
# Find all
orders = await Order.find_all().to_list()

# Find one
order = await Order.find_one(Order.tracking_number == "TRK123")

# Find with filter
orders = await Order.find(Order.status == "pending").to_list()

# Get by ID
order = await Order.get(order_id)
```

### Create/Update/Delete
```python
# Create
order = Order(**data)
await order.insert()

# Update
order.status = "delivered"
await order.save()

# Delete
await order.delete()
```

### Aggregation
```python
# Count
count = await Order.find(Order.status == "delivered").count()

# Sort
orders = await Order.find_all().sort(-Order.created_at).to_list()

# Limit
orders = await Order.find_all().limit(10).to_list()
```

## 🎯 Benefits of MongoDB

1. **Flexible Schema** - Easy to add new fields
2. **Better Performance** - For document-based data
3. **Scalability** - Horizontal scaling support
4. **JSON Native** - Perfect for APIs
5. **Geospatial Queries** - Built-in location support

## ⚠️ Important Notes

- All route functions must be `async`
- Remove `db: Session = Depends(get_db)` parameters
- Use `await` for all database operations
- IDs are now ObjectId (strings), not integers
- Update foreign key references (order_id, courier_id) to strings

## 🚀 Next Steps

1. Start MongoDB server
2. Install dependencies
3. Update remaining route files
4. Test all endpoints
5. Migrate existing data (if any)
