# Food Delivery Web Application - Generated Code

This directory contains a complete Flask-based food delivery application with Redis caching and Kafka event streaming.

## Project Structure

```
├── app.py                      # Flask application factory and entry point
├── config.py                   # Configuration management
├── models.py                   # SQLAlchemy database models
├── redis_cache.py              # Redis caching service
├── kafka_producer.py           # Kafka producer for events
├── users.py                    # User management API routes
├── restaurants.py              # Restaurant and menu API routes
├── orders.py                   # Order management API routes
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Features

### 1. User Management (`users.py`)
- User registration with password hashing
- User profile management
- Session management via Redis
- Login functionality

### 2. Restaurant Management (`restaurants.py`)
- View all active restaurants
- Get restaurant details with Redis caching
- Browse restaurant menus
- Add new restaurants (admin)
- Add menu items to restaurants

### 3. Order Processing (`orders.py`)
- Create new orders with multiple items
- Track order status (pending → confirmed → preparing → ready → delivered)
- View order history by user
- Real-time order status updates via Kafka

### 4. Database Models (`models.py`)
- **User**: User profiles with authentication
- **Restaurant**: Restaurant information and metadata
- **Menu**: Menu items/dishes with pricing
- **Order**: Order details and status tracking
- **OrderItem**: Items within each order

### 5. Caching (`redis_cache.py`)
- Cache restaurants and menus
- Session management
- Cache invalidation on updates

### 6. Event Streaming (`kafka_producer.py`)
- Publish order creation events
- Publish order status updates
- Event-driven order processing

## Setup Instructions

### Prerequisites
- Python 3.8+
- PostgreSQL
- Redis
- Apache Kafka

### Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables** (create `.env`):
   ```bash
   FLASK_ENV=development
   DATABASE_URL=postgresql://user:password@localhost:5432/food_delivery
   REDIS_URL=redis://localhost:6379/0
   KAFKA_BOOTSTRAP_SERVERS=localhost:9092
   SECRET_KEY=your-secret-key
   ```

3. **Start services**:
   ```bash
   # Terminal 1: Start Redis
   redis-server
   
   # Terminal 2: Start Kafka broker (requires Kafka setup)
   kafka-server-start.sh config/server.properties
   
   # Terminal 3: Start Flask app
   python app.py
   ```

## API Endpoints

### Users
- `POST /api/users` - Create new user
- `GET /api/users/<user_id>` - Get user details
- `PUT /api/users/<user_id>` - Update user profile
- `POST /api/users/<user_id>/login` - User login

### Restaurants
- `GET /api/restaurants` - List all restaurants
- `GET /api/restaurants/<restaurant_id>` - Get restaurant details
- `GET /api/restaurants/<restaurant_id>/menu` - Get restaurant menu
- `POST /api/restaurants` - Create restaurant (admin)
- `POST /api/restaurants/<restaurant_id>/menu` - Add menu item

### Orders
- `POST /api/orders` - Create new order
- `GET /api/orders/<order_id>` - Get order details
- `PUT /api/orders/<order_id>` - Update order status
- `GET /api/orders/user/<user_id>` - Get user's orders

### Health
- `GET /api/health` - Health check

## Example Usage

### Create User
```bash
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "secure_password",
    "phone": "555-1234",
    "address": "123 Main St"
  }'
```

### Create Order
```bash
curl -X POST http://localhost:5000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "restaurant_id": 1,
    "items": [
      {"menu_id": 1, "quantity": 2},
      {"menu_id": 2, "quantity": 1}
    ],
    "delivery_address": "123 Main St",
    "special_instructions": "No onions"
  }'
```

### Update Order Status
```bash
curl -X PUT http://localhost:5000/api/orders/1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "confirmed",
    "message": "Order confirmed by restaurant"
  }'
```

## Architecture Highlights

1. **Database**: PostgreSQL for persistent data
2. **Caching**: Redis for fast lookups and session management
3. **Events**: Kafka for asynchronous order processing
4. **API**: Flask RESTful endpoints
5. **Security**: Password hashing with werkzeug

## Development Notes

- All models include timestamp fields (created_at, updated_at)
- Database relationships use SQLAlchemy ORM
- Redis caching reduces database queries
- Kafka events enable real-time order tracking
- Error handling and logging throughout
- Session-based authentication

## Future Enhancements

- Payment processing integration
- Real-time delivery tracking with WebSockets
- Order rating and reviews
- Restaurant analytics dashboard
- Notification system (email/SMS)
- Order recommendations engine
