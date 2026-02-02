# Food Delivery Web Application

## Tech Stack
- **Backend**: Python Flask
- **Cache**: Redis
- **Message Queue**: Apache Kafka
- **Database**: PostgreSQL (recommended)

## Architecture Overview

### Components
1. **Flask API Server** - REST endpoints for orders, users, restaurants
2. **Redis** - Caching and session management
3. **Kafka** - Event streaming for order processing

## Project Structure
```
food-delivery-app/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes/
│   │   ├── orders.py
│   │   ├── users.py
│   │   └── restaurants.py
│   └── services/
│       ├── kafka_producer.py
│       └── redis_cache.py
├── requirements.txt
└── config.py
```

## Key Features
- User authentication with Redis sessions
- Order placement via Flask API
- Kafka events for order status updates
- Redis caching for restaurants/menus
- Real-time order tracking

## Dependencies
```
Flask==2.3.0
redis==4.5.0
kafka-python==2.0.2
sqlalchemy==2.0.0
```

## Getting Started
1. Install dependencies: `pip install -r requirements.txt`
2. Start Redis: `redis-server`
3. Start Kafka broker
4. Run Flask app: `flask run`
