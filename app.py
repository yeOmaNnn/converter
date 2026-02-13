from flask import Flask, render_template, request, jsonify, session
#from flask_caching import Cache
from config import DevelopmentConfig
from utils.currency_api import CurrencyAPI
from utils.validator import validate_currency, validat_amount
import json

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

#cache = Cache(app, config={"CACHE-TYPE": "SimpleCache"})
currency_api = CurrencyAPI(app.config["API_KEY"])

@app.route("/", methods=["GET"])
def index():
    rates_data = currency_api.get_exchange_rates("USD")
    if rates_data["success"]:
        session["last_rates"] = rates_data
        # currencies = list(rates_data['rates'].keys())[:40]
        currencies = app.config["SUPPORTED_CURRENCIES"]
    else:
        currencies = app.config["SUPPORTED_CURRENCIES"]

    return render_template("index.html",
                           currencies=currencies,
                           default_from="USD",
                           default_to="EUR",
                           rates_data=rates_data)

@app.route("/convert", methods=["POST"])
def convert():
    try:
        amount = request.form.get("amount", "1")
        from_currency = request.form.get("from_currency", "USD")
        to_currency = request.form.get("to_currency", "EUR")

        is_valid_amount, amount_result = validat_amount(amount)
        if not is_valid_amount:
            return render_template("result.html",
                                   error=amount_result,
                                   amount=amount,
                                   from_currency=from_currency,
                                   to_currency=to_currency)

        is_valid_from, from_currency = validate_currency(
            from_currency, app.config["SUPPORTED_CURRENCIES"]
        )
        is_valid_to, to_currency = validate_currency(
            to_currency, app.config["SUPPORTED_CURRENCIES"]
        )
        if not (is_valid_from and is_valid_to):
            return render_template("result.html",
                                   error="Некорректные коды валют!",
                                   amount=amount,
                                   from_currency=from_currency,
                                   to_currency=to_currency)

        result = currency_api.convert(
            float(amount_result),
                  from_currency,
                  to_currency
        )

        if result["success"]:
            history = session.get("conversion_history", [])
            history.insert(0, {
                "timestamp": result["timestamp"],
                "amount": result["amount"],
                "from": result["from_currency"],
                "to": result["to_currency"],
                "result": result["converted"],
                "rate": result["rate"]
            })
            #{"1": 123, "2": 456, "3": 789} => 1 = 123, 2 = 456, 3 = 789

            session["conversion_history"] = history[:10]
            return render_template("result.html", **result)
        else:
            return render_template("result.html",
                                   error=result.get("error", "Ошибка конвертации"),
                                   amount=amount, from_currency=from_currency, to_currency=to_currency)

    except Exception as e:
        return render_template("result.html", error=f"Произошла ошибка: {str(e)}")

@app.route("/api/convert", methods=["GET"])
def api_convert():
    amount = request.args.get("amount", "1")
    from_currency = request.args.get("from", "USD")
    to_currency = request.args.get("to", "EUR")
# 10 -> float - 10.0
    try:
        amount_float = float(amount)
        result = currency_api.convert(amount_float, from_currency, to_currency)
        return jsonify(result)

    except ValueError:
        return jsonify({
            "success": False,
            "error": "Некорректная сумма",
        }), 400

@app.route("/api/rates", methods=['GET'])
def api_rates():
    base = request.args.get("base", "USD")
    rates_data = currency_api.get_exchange_rates(base)
    return jsonify(rates_data)

@app.route("/history", methods=['GET'])
def history():
    history = session.get("conversion_history", [])
    return render_template("history.html", history=history)

@app.route("/currencies", methods=['GET'])
def currencies_list():
    base = request.args.get("base", "USD")
    rates_data = currency_api.get_exchange_rates(base)
    if rates_data['success']:
        currency_groups = {
            'Основные': ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD'],
            'Азия': ['CNY', 'JPY', 'KRW', 'SGD', 'HKD', 'INR', 'IDR'],
            'Европа': ['EUR', 'GBP', 'CHF', 'SEK', 'NOK', 'DKK', 'PLN', 'CZK'],
            'СНГ': ['RUB', 'UAH', 'KZT', 'BYN', 'AMD', 'AZN', 'GEL'],
            'Другие': ['BRL', 'MXN', 'ZAR', 'TRY', 'AED', 'SAR']
        }

        return render_template("currencies.html",
                               rates=rates_data['rates'],
                               base=base,
                               currency_groups=currency_groups,
                               timestamp=rates_data["timestamp"])
    else:
        return render_template("error.html",
                               error="Не удалось загрузить курсы валют")

if __name__ == "__main__":
    app.run(debug=True)