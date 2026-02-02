from flask import Blueprint, request, jsonify
from models import db, Restaurant, Menu
from redis_cache import RedisCache
import logging

logger = logging.getLogger(__name__)
restaurants_bp = Blueprint('restaurants', __name__, url_prefix='/api/restaurants')


@restaurants_bp.route('', methods=['GET'])
def get_restaurants():
    """Get all restaurants"""
    try:
        # Try to get from cache first
        cached_restaurants = RedisCache.get_all_restaurants()
        if cached_restaurants:
            return jsonify(cached_restaurants), 200
        
        # Get from database
        restaurants = Restaurant.query.filter_by(is_active=True).all()
        restaurants_data = [
            {
                'id': r.id,
                'name': r.name,
                'description': r.description,
                'cuisine_type': r.cuisine_type,
                'rating': r.rating,
                'address': r.address
            } for r in restaurants
        ]
        
        # Cache the result
        RedisCache.set_all_restaurants(restaurants_data)
        
        return jsonify(restaurants_data), 200
    except Exception as e:
        logger.error(f"Error getting restaurants: {e}")
        return jsonify({'error': 'Failed to get restaurants'}), 500


@restaurants_bp.route('/<int:restaurant_id>', methods=['GET'])
def get_restaurant(restaurant_id):
    """Get restaurant by ID"""
    try:
        # Try to get from cache first
        cached_restaurant = RedisCache.get_restaurant(restaurant_id)
        if cached_restaurant:
            return jsonify(cached_restaurant), 200
        
        # Get from database
        restaurant = Restaurant.query.get(restaurant_id)
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        restaurant_data = {
            'id': restaurant.id,
            'name': restaurant.name,
            'description': restaurant.description,
            'cuisine_type': restaurant.cuisine_type,
            'rating': restaurant.rating,
            'address': restaurant.address,
            'phone': restaurant.phone
        }
        
        # Cache the result
        RedisCache.set_restaurant(restaurant_id, restaurant_data)
        
        return jsonify(restaurant_data), 200
    except Exception as e:
        logger.error(f"Error getting restaurant: {e}")
        return jsonify({'error': 'Failed to get restaurant'}), 500


@restaurants_bp.route('/<int:restaurant_id>/menu', methods=['GET'])
def get_restaurant_menu(restaurant_id):
    """Get menu for a restaurant"""
    try:
        restaurant = Restaurant.query.get(restaurant_id)
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        menus = Menu.query.filter_by(restaurant_id=restaurant_id, is_available=True).all()
        menu_data = [
            {
                'id': m.id,
                'name': m.name,
                'description': m.description,
                'price': m.price,
                'category': m.category
            } for m in menus
        ]
        
        return jsonify({
            'restaurant_id': restaurant_id,
            'restaurant_name': restaurant.name,
            'menu': menu_data
        }), 200
    except Exception as e:
        logger.error(f"Error getting restaurant menu: {e}")
        return jsonify({'error': 'Failed to get menu'}), 500


@restaurants_bp.route('', methods=['POST'])
def create_restaurant():
    """Create a new restaurant (admin only)"""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['name', 'address']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        restaurant = Restaurant(
            name=data['name'],
            description=data.get('description'),
            cuisine_type=data.get('cuisine_type'),
            address=data['address'],
            phone=data.get('phone'),
            is_active=data.get('is_active', True)
        )
        db.session.add(restaurant)
        db.session.commit()
        
        # Invalidate cache
        RedisCache.redis_client.delete(RedisCache.RESTAURANTS_ALL_KEY)
        
        return jsonify({
            'id': restaurant.id,
            'name': restaurant.name,
            'message': 'Restaurant created successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating restaurant: {e}")
        return jsonify({'error': 'Failed to create restaurant'}), 500


@restaurants_bp.route('/<int:restaurant_id>/menu', methods=['POST'])
def add_menu_item(restaurant_id):
    """Add menu item to restaurant"""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['name', 'price']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        restaurant = Restaurant.query.get(restaurant_id)
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        menu = Menu(
            restaurant_id=restaurant_id,
            name=data['name'],
            description=data.get('description'),
            price=data['price'],
            category=data.get('category'),
            is_available=data.get('is_available', True)
        )
        db.session.add(menu)
        db.session.commit()
        
        # Invalidate restaurant cache
        RedisCache.invalidate_restaurant(restaurant_id)
        
        return jsonify({
            'id': menu.id,
            'name': menu.name,
            'message': 'Menu item added successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error adding menu item: {e}")
        return jsonify({'error': 'Failed to add menu item'}), 500
