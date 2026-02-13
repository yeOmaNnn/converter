import requests
import json
from datetime import datetime, timedelta
from flask_caching import Cache
from config import Config

cache = Cache()

class CurrencyAPI:
    BASE_URL = "https://api.exchangerate-api.com/v4/latest/"

    def __init__(self, api_key=None):
        self.api_key = api_key or Config.API_KEY

    #@cache.memoize(timeout=Config.CACHE_TIMEOUT)
    def get_exchange_rates(self, base_currency="USD"):
        try:
            url = f"{self.BASE_URL}{base_currency}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            return {
                "success": True,
                "base": data['base'],
                "rates": data['rates'],
                'timestamp': data['date'],
                #'cached': False
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Error {str(e)}"
            }

    def convert(self, amount, from_currency, to_currency):
        if from_currency == to_currency:
            return {
                "success": True,
                "amount": amount,
                "converted": amount,
                "rate": 1.0,
                "inverse_rate": 1.0
            }

        rates_data = self.get_exchange_rates(from_currency)
        if not rates_data["success"]:
            return rates_data
        rates = rates_data["rates"]
        if to_currency not in rates:
            return {
                "success": False,
                "error": f"Валюта {to_currency} не найдена"
            }
        rate = rates[to_currency]
        converted_result = amount * rate

        return {
            "success":       True,
            "amount":        amount,
            "from_currency": from_currency,
            "to_currency":   to_currency,
            "converted":     round(converted_result, 4),
            "rate":          round(rate, 4),
            "inverse_rate":  round(1/rate, 4) if rate != 0 else 0,
            "timestamp":     rates_data["timestamp"],
        }

    def get_historical_rates(self, date_str, base_currency="USD"):
        try:
            url = f"https://api.exchangerate.host/{date_str}"
            params = {"base": base_currency}

            response = requests.get(url, params, timeout=10)
            data = response.json()

            if data.get("success", False):
                return {
                    "success": True,
                    "rates": data['rates'],
                    "date": date_str
                }
            return {"success": False, "error": "История не найдена"}
        except Exception as e:
            return {"success": False, "error": str(e)}
