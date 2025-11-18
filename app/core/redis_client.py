import redis

# Tạo 1 redis client duy nhất
redis_client =  redis.Redis(
            host='redis-14019.c8.us-east-1-3.ec2.cloud.redislabs.com',
            port=14019,
            decode_responses=True,
            username="default",
            password="HknHoc4OO2PVMAizV3XHex2PThmSEeC0",
        )