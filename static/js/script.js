document.addEventListener("DOMContentLoaded", function() => {
    const swapBtn = document.getElementById("swap-currencies");
    if (swapBtn) {
        swapBtn.addEventListener("click", function() {
            const fromSelected = document.getElementById("from_currency");
            const toSelected = document.getElementById("to_currency");

            const tempValue = fromSelected.value;
            fromSelected.value = toSelected.value;
            toSelected.value = tempValue;
        });
    }

    const quickAmounts = document.querySelectorAll(".quick-amount");
    quickAmounts.forEach(button => {
        button.addEventListener("click", function() {
            document.getElementById('amount').value = this.dataset.amount;
        });
    });

    async function loadPopularRates() {
    const pairs = [
        { from: 'USD', to: 'EUR', elementId: 'usd-eur' },
        { from: 'EUR', to: 'USD', elementId: 'eur-usd' },
        { from: 'USD', to: 'RUB', elementId: 'usd-rub' },
        { from: 'EUR', to: 'RUB', elementId: 'eur-rub' }
    ];

    for (const pair of pairs) {
        try {
            const response = await fetch(`/api/convert?amount=1&from=${pair.from}&to=${pair.to}`);
            const data = await response.json();

            if (data.success) {
                const element = document.getElementById(pair.elementId);
                if (element) {
                    element.textContent = `1 ${pair.from} = ${data.rate.toFixed(4)} ${pair.to}`;
                }
            }
        } catch (error) {
            console.error(`Ошибка загрузки курса ${pair.from}→${pair.to}:`, error);
        }
    }
}
}