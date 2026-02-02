from flask import Blueprint, request, jsonify
from models import db, Order, OrderItem, Menu, Restaurant, User
from kafka_producer import KafkaProducerService
import logging

logger = logging.getLogger(__name__)
orders_bp = Blueprint('orders', __name__, url_prefix='/api/orders')


@orders_bp.route('', methods=['POST'])
def create_order():
    """Create a new order"""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['user_id', 'restaurant_id', 'items', 'delivery_address']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        user = User.query.get(data['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        restaurant = Restaurant.query.get(data['restaurant_id'])
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        # Calculate total price
        total_price = 0
        order_items = []
        
        for item in data['items']:
            menu = Menu.query.get(item['menu_id'])
            if not menu:
                return jsonify({'error': f'Menu item {item["menu_id"]} not found'}), 404
            
            quantity = item['quantity']
            item_price = menu.price * quantity
            total_price += item_price
            
            order_items.append({
                'menu_id': menu.id,
                'quantity': quantity,
                'price': menu.price
            })
        
        # Create order
        order = Order(
            user_id=data['user_id'],
            restaurant_id=data['restaurant_id'],
            delivery_address=data['delivery_address'],
            special_instructions=data.get('special_instructions', ''),
            total_price=total_price,
            status='pending'
        )
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Add order items
        for item_data in order_items:
            order_item = OrderItem(
                order_id=order.id,
                menu_id=item_data['menu_id'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
            db.session.add(order_item)
        
        db.session.commit()
        
        # Publish order event to Kafka
        KafkaProducerService.publish_order_event(
            order.id,
            data['user_id'],
            data['restaurant_id'],
            'pending',
            {
                'total_price': total_price,
                'items_count': len(order_items)
            }
        )
        
        return jsonify({
            'order_id': order.id,
            'user_id': order.user_id,
            'restaurant_id': order.restaurant_id,
            'total_price': order.total_price,
            'status': order.status,
            'message': 'Order created successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating order: {e}")
        return jsonify({'error': 'Failed to create order'}), 500


@orders_bp.route('/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get order by ID"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        order_items = [
            {
                'menu_id': item.menu_id,
                'menu_name': item.menu.name,
                'quantity': item.quantity,
                'price': item.price
            } for item in order.order_items
        ]
        
        return jsonify({
            'order_id': order.id,
            'user_id': order.user_id,
            'restaurant_id': order.restaurant_id,
            'restaurant_name': order.restaurant.name,
            'status': order.status,
            'total_price': order.total_price,
            'delivery_address': order.delivery_address,
            'items': order_items,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error getting order: {e}")
        return jsonify({'error': 'Failed to get order'}), 500


@orders_bp.route('/<int:order_id>', methods=['PUT'])
def update_order_status(order_id):
    """Update order status"""
    data = request.get_json()
    
    if not data or 'status' not in data:
        return jsonify({'error': 'Status required'}), 400
    
    valid_statuses = ['pending', 'confirmed', 'preparing', 'ready', 'delivered', 'cancelled']
    if data['status'] not in valid_statuses:
        return jsonify({'error': 'Invalid status'}), 400
    
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        order.status = data['status']
        db.session.commit()
        
        # Publish order status update to Kafka
        KafkaProducerService.publish_order_status(
            order_id,
            data['status'],
            data.get('message', '')
        )
        
        return jsonify({
            'order_id': order.id,
            'status': order.status,
            'message': 'Order status updated successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating order status: {e}")
        return jsonify({'error': 'Failed to update order status'}), 500


@orders_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_orders(user_id):
    """Get all orders for a user"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        orders = Order.query.filter_by(user_id=user_id).all()
        orders_data = [
            {
                'order_id': o.id,
                'restaurant_name': o.restaurant.name,
                'status': o.status,
                'total_price': o.total_price,
                'created_at': o.created_at.isoformat()
            } for o in orders
        ]
        
        return jsonify({
            'user_id': user_id,
            'orders': orders_data
        }), 200
    except Exception as e:
        logger.error(f"Error getting user orders: {e}")
        return jsonify({'error': 'Failed to get user orders'}), 500
