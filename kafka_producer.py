import json
from kafka import KafkaProducer
from config import Config
import logging

logger = logging.getLogger(__name__)


class KafkaProducerService:
    """Kafka producer for publishing events"""
    
    _producer = None
    
    @classmethod
    def get_producer(cls):
        """Get or create Kafka producer"""
        if cls._producer is None:
            try:
                cls._producer = KafkaProducer(
                    bootstrap_servers=Config.KAFKA_BOOTSTRAP_SERVERS,
                    value_serializer=lambda v: json.dumps(v).encode('utf-8')
                )
            except Exception as e:
                logger.error(f"Failed to create Kafka producer: {e}")
                raise
        return cls._producer
    
    @staticmethod
    def publish_order_event(order_id, user_id, restaurant_id, status, data):
        """Publish order event to Kafka"""
        try:
            producer = KafkaProducerService.get_producer()
            event = {
                'order_id': order_id,
                'user_id': user_id,
                'restaurant_id': restaurant_id,
                'status': status,
                'data': data
            }
            producer.send(Config.KAFKA_TOPIC_ORDERS, value=event)
            logger.info(f"Order event published: {order_id}")
        except Exception as e:
            logger.error(f"Failed to publish order event: {e}")
            raise
    
    @staticmethod
    def publish_order_status(order_id, status, message=''):
        """Publish order status update to Kafka"""
        try:
            producer = KafkaProducerService.get_producer()
            event = {
                'order_id': order_id,
                'status': status,
                'message': message
            }
            producer.send(Config.KAFKA_TOPIC_ORDER_STATUS, value=event)
            logger.info(f"Order status published: {order_id} -> {status}")
        except Exception as e:
            logger.error(f"Failed to publish order status: {e}")
            raise
    
    @staticmethod
    def close():
        """Close Kafka producer"""
        if KafkaProducerService._producer:
            KafkaProducerService._producer.close()
