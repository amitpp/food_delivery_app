import redis
import json
from config import Config

redis_client = redis.from_url(Config.REDIS_URL)


class RedisCache:
    """Redis caching service"""
    
    RESTAURANT_KEY = 'restaurant:{}'
    RESTAURANTS_ALL_KEY = 'restaurants:all'
    MENU_KEY = 'menu:{}'
    USER_SESSION_KEY = 'session:{}'
    
    @staticmethod
    def get_restaurant(restaurant_id):
        """Get restaurant from cache"""
        key = RedisCache.RESTAURANT_KEY.format(restaurant_id)
        data = redis_client.get(key)
        return json.loads(data) if data else None
    
    @staticmethod
    def set_restaurant(restaurant_id, data, ttl=3600):
        """Set restaurant in cache"""
        key = RedisCache.RESTAURANT_KEY.format(restaurant_id)
        redis_client.setex(key, ttl, json.dumps(data))
    
    @staticmethod
    def get_all_restaurants():
        """Get all restaurants from cache"""
        data = redis_client.get(RedisCache.RESTAURANTS_ALL_KEY)
        return json.loads(data) if data else None
    
    @staticmethod
    def set_all_restaurants(data, ttl=3600):
        """Set all restaurants in cache"""
        redis_client.setex(RedisCache.RESTAURANTS_ALL_KEY, ttl, json.dumps(data))
    
    @staticmethod
    def get_menu(menu_id):
        """Get menu item from cache"""
        key = RedisCache.MENU_KEY.format(menu_id)
        data = redis_client.get(key)
        return json.loads(data) if data else None
    
    @staticmethod
    def set_menu(menu_id, data, ttl=3600):
        """Set menu item in cache"""
        key = RedisCache.MENU_KEY.format(menu_id)
        redis_client.setex(key, ttl, json.dumps(data))
    
    @staticmethod
    def get_user_session(user_id):
        """Get user session from cache"""
        key = RedisCache.USER_SESSION_KEY.format(user_id)
        data = redis_client.get(key)
        return json.loads(data) if data else None
    
    @staticmethod
    def set_user_session(user_id, data, ttl=86400):
        """Set user session in cache"""
        key = RedisCache.USER_SESSION_KEY.format(user_id)
        redis_client.setex(key, ttl, json.dumps(data))
    
    @staticmethod
    def invalidate_restaurant(restaurant_id):
        """Invalidate restaurant cache"""
        key = RedisCache.RESTAURANT_KEY.format(restaurant_id)
        redis_client.delete(key)
        redis_client.delete(RedisCache.RESTAURANTS_ALL_KEY)
    
    @staticmethod
    def invalidate_menu(menu_id):
        """Invalidate menu cache"""
        key = RedisCache.MENU_KEY.format(menu_id)
        redis_client.delete(key)
