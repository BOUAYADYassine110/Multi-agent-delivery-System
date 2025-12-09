# Multi-Agent Delivery System

A modern intra-city delivery management system with AI agents powered by CrewAI and Ollama.

## 🚀 Features

- **Smart Order Management** - Create, track, and manage deliveries
- **Real-time Tracking** - Live location updates with interactive maps
- **AI-Powered Routing** - Intelligent route optimization with weather monitoring
- **Driver System** - Dedicated driver dashboard with route simulation
- **Multi-Agent Coordination** - 6 AI agents working together
- **Modern UI** - Clean, responsive design with glassmorphism effects
- **Analytics** - Comprehensive data logging for ML training

## 🏗️ Architecture

- **Backend**: FastAPI + MongoDB + Beanie ODM + WebSockets
- **Frontend**: React + Vite + Tailwind CSS + Leaflet Maps
- **AI Agents**: CrewAI with Ollama (llama3.2)
- **Database**: MongoDB
- **APIs**: OSRM (routing), Open-Meteo (weather), Nominatim (geocoding)

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB
- Ollama with llama3.2 model

## ⚡ Quick Start

### 1. Install MongoDB

```bash
# Windows (using Chocolatey)
choco install mongodb

# Start MongoDB
net start MongoDB
```

### 2. Install Ollama & Model

```bash
# Download from: https://ollama.ai
# Then pull the model:
ollama pull llama3.2
```

### 3. Backend Setup

```bash
cd backend
pip install -r requirements.txt
python main.py
```

Backend runs on **http://localhost:8000**

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on **http://localhost:3000**

## 🧪 Test Credentials

### User Account
- **Username**: `testuser`
- **Password**: `test123`
- Run: `python backend/create_test_user.py`

### Driver Accounts
- **Email**: `driver1@delivery.com` | **Password**: `driver123`
- **Email**: `driver2@delivery.com` | **Password**: `driver123`
- **Email**: `driver3@delivery.com` | **Password**: `driver123`
- Run: `python backend/create_test_drivers.py`

## 🤖 AI Agents (6 Consolidated)

1. **Coordinator Agent** - Orchestrates the entire delivery workflow
2. **Client Service Agent** - Handles customer interactions and order validation
3. **Pricing Agent** - Calculates dynamic pricing based on multiple factors
4. **Smart Routing Agent** - Optimizes routes with weather and traffic data
5. **Courier Management Agent** - Assigns and manages drivers
6. **Tracking & Monitoring Agent** - Real-time tracking and system monitoring

## 🛣️ API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user
- `POST /api/driver/register` - Register driver
- `POST /api/driver/login` - Driver login

### Orders
- `POST /api/orders` - Create order
- `GET /api/orders` - List orders
- `GET /api/orders/{id}` - Get order by ID
- `GET /api/orders/tracking/{number}` - Track order

### Tracking
- `GET /api/tracking/{order_id}` - Get tracking events
- `WS /ws/tracking` - Real-time tracking updates

### Courier
- `GET /api/couriers/{id}/active-order` - Get active delivery
- `POST /api/couriers/{id}/location` - Update location
- `POST /api/couriers/{id}/accept/{order_id}` - Accept order
- `POST /api/couriers/{id}/complete/{order_id}` - Complete delivery

### Analytics
- `GET /api/analytics/delivery-data` - Get analytics
- `GET /api/analytics/stats` - Get statistics
- `GET /api/analytics/export/csv` - Export to CSV

## 🗂️ Project Structure

```
agents/
├── backend/
│   ├── api/
│   │   ├── models/          # MongoDB models (Beanie)
│   │   ├── routes/          # API endpoints
│   │   ├── schemas/         # Pydantic schemas
│   │   └── services/        # Business logic
│   ├── core/
│   │   ├── auth.py          # JWT authentication
│   │   ├── config.py        # Configuration
│   │   ├── database.py      # MongoDB connection
│   │   └── websocket.py     # WebSocket manager
│   ├── main.py              # FastAPI application
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API client
│   │   └── index.css        # Tailwind + custom styles
│   └── package.json
├── agents/
│   └── intra_city/          # 6 AI agents
├── tasks/
│   └── intra_city_tasks.py  # Agent task definitions
└── README.md
```

## 🔧 Configuration

### Backend (.env)
Create a `.env` file in the `backend/` directory:

```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=delivery_system
SECRET_KEY=your-secret-key-change-in-production
OLLAMA_HOST=http://localhost:11434
```

## 🎨 UI Features

- **Modern Design** - Glassmorphism effects with smooth animations
- **Responsive** - Works on desktop, tablet, and mobile
- **Interactive Maps** - Leaflet maps with route visualization
- **Real-time Updates** - Live tracking with auto-refresh
- **Driver Dashboard** - Route simulation with realistic timing
- **Clean Forms** - Intuitive order creation with map picker

## 📊 Data Collection

The system logs comprehensive data for ML training:
- Route distances and durations
- Weather conditions
- Traffic patterns
- Courier performance metrics
- Delivery events timeline
- API call logs

Export data via: `GET /api/analytics/export/csv`

## 🚧 Future Enhancements

- [ ] Inter-city delivery workflow
- [ ] Admin dashboard
- [ ] Payment integration
- [ ] Email/SMS notifications
- [ ] Customer ratings & reviews
- [ ] Advanced analytics dashboard
- [ ] Dark mode
- [ ] PWA (offline support)
- [ ] Multi-language support

## 📚 Documentation

- [PROJECT_STATUS.md](PROJECT_STATUS.md) - Complete project status
- [MONGODB_COMPLETE.md](MONGODB_COMPLETE.md) - MongoDB migration guide
- [INTRA_CITY_AGENTS.md](INTRA_CITY_AGENTS.md) - AI agents documentation
- [FRONTEND_REDESIGN.md](FRONTEND_REDESIGN.md) - UI redesign plan
- [backend/setup_mongodb.md](backend/setup_mongodb.md) - MongoDB setup guide

## 🐛 Troubleshooting

### MongoDB Connection Issues
```bash
# Check if MongoDB is running
mongosh

# Start MongoDB service
net start MongoDB
```

### Ollama Issues
```bash
# Check if Ollama is running
ollama list

# Pull model if missing
ollama pull llama3.2
```

### Port Already in Use
```bash
# Backend (port 8000)
# Change port in main.py: uvicorn.run(app, port=8001)

# Frontend (port 3000)
# Change port in vite.config.js
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

This project is for educational purposes.

## 🙏 Acknowledgments

- **CrewAI** - Multi-agent framework
- **Ollama** - Local LLM inference
- **OSRM** - Route optimization
- **Open-Meteo** - Weather data
- **Leaflet** - Interactive maps

---

**Built with ❤️ using FastAPI, React, MongoDB, and AI**
