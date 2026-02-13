import re
from decimal import Decimal, InvalidOperation


def validat_amount(amount_str):
    try:
        amount = Decimal(amount_str)
        if amount <= 0:
            return False, "Сумма должна быть положительной"
        if amount > 10000000000:
            return False, "Сумма слишком большая"
        return True, amount
    except (InvalidOperation, ValueError):
        return False, "Некорректная сумма"


def validate_currency(currency, supported_currencies):
    if not currency or len(currency) != 3:
        return False, "Код валюты должен быть из 3 букв"
    if currency.upper() not in supported_currencies:
        return False, f"Валюта {currency} не найдена"
    return True, currency.upper()