import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-key-123")
    API_KEY = os.getenv("EXCHANGE_RATE_API_KEY", "DEMO")
    BASE_CURRENCY = "USD"
    CACHE_TIMEOUT = 3600
    SUPPORTED_CURRENCIES = [
        "USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CNY", "RUB", "UAH", "KZT", "BYN", "TRY", "INR"
    ]

class DevelopmentConfig(Config):
    DEBUG = True

class ProdConfig(Config):
    DEBUG = False