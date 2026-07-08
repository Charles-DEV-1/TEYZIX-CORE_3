import os
import redis
from flask import current_app


class TokenBlocklist:
    _store = set()

    @classmethod
    def add(cls, jti: str):
        try:
            r = redis.from_url(os.getenv('REDIS_URL')) if os.getenv('REDIS_URL') else None
            if r:
                r.sadd('jwt_blocklist', jti)
                return
        except Exception:
            current_app.logger.exception('Redis unavailable')
        cls._store.add(jti)

    @classmethod
    def is_blocked(cls, jti: str):
        try:
            r = redis.from_url(os.getenv('REDIS_URL')) if os.getenv('REDIS_URL') else None
            if r:
                return r.sismember('jwt_blocklist', jti)
        except Exception:
            pass
        return jti in cls._store


class Cache:
    @staticmethod
    def get_client():
        try:
            return redis.from_url(os.getenv('REDIS_URL')) if os.getenv('REDIS_URL') else None
        except Exception:
            current_app.logger.exception('Redis init failed')
            return None

    _local_store = {}

    @classmethod
    def get(cls, key: str):
        try:
            r = cls.get_client()
            if r:
                val = r.get(key)
                return val.decode() if val else None
        except Exception:
            pass
        return cls._local_store.get(key)

    @classmethod
    def set(cls, key: str, value: str, ex: int = None):
        try:
            r = cls.get_client()
            if r:
                r.set(key, value, ex=ex)
                return True
        except Exception:
            pass
        cls._local_store[key] = value
        return True

    @classmethod
    def delete(cls, key: str):
        try:
            r = cls.get_client()
            if r:
                r.delete(key)
                return True
        except Exception:
            pass
        cls._local_store.pop(key, None)
        return True
