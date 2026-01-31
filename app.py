"""Flask application for Canadian Pay Converter + After-Tax Estimator"""

from flask import Flask, render_template, jsonify, request
from tax_calculator import calculate_net_income, convert_pay_periods

app = Flask(__name__)

PROVINCES = {
    "AB": "Alberta",
    "BC": "British Columbia",
    "MB": "Manitoba",
    "NB": "New Brunswick",
    "NL": "Newfoundland and Labrador",
    "NS": "Nova Scotia",
    "NT": "Northwest Territories",
    "NU": "Nunavut",
    "ON": "Ontario",
    "PE": "Prince Edward Island",
    "QC": "Quebec",
    "SK": "Saskatchewan",
    "YT": "Yukon",
}


@app.route("/")
def index():
    """Render the main page"""
    return render_template("index.html", provinces=PROVINCES)


@app.route("/api/calculate", methods=["POST"])
def calculate():
    """API endpoint to calculate pay conversions and tax estimates"""
    data = request.get_json()

    # Get inputs
    amount = float(data.get("amount", 0))
    from_period = data.get("from_period", "annual")
    province = data.get("province", "ON")
    hours_per_day = float(data.get("hours_per_day", 8))
    days_per_week = float(data.get("days_per_week", 5))
    weeks_per_year = float(data.get("weeks_per_year", 52))
    is_self_employed = data.get("is_self_employed", False)

    # Convert to all periods
    gross_periods = convert_pay_periods(
        amount, from_period, hours_per_day, days_per_week, weeks_per_year
    )

    # Calculate tax for annual amount
    annual_gross = gross_periods["annual"]
    tax_result = calculate_net_income(annual_gross, province, is_self_employed)

    # Calculate net for all periods
    annual_net = tax_result["net"]
    net_periods = convert_pay_periods(
        annual_net, "annual", hours_per_day, days_per_week, weeks_per_year
    )

    # Format results
    periods = [
        "hourly",
        "daily",
        "weekly",
        "biweekly",
        "monthly",
        "per_8_months",
        "annual",
    ]
    results = {}

    for period in periods:
        gross = gross_periods[period]
        net = net_periods[period]
        effective_rate = (net / gross * 100) if gross > 0 else 0

        results[period] = {
            "gross": round(gross, 2),
            "net": round(net, 2),
            "effective_rate": round(effective_rate, 1),
        }

    return jsonify(
        {
            "periods": results,
            "annual_summary": {
                "gross": tax_result["gross"],
                "net": tax_result["net"],
                "federal_tax": tax_result["federal_tax"],
                "provincial_tax": tax_result["provincial_tax"],
                "cpp": tax_result["cpp"],
                "ei": tax_result["ei"],
                "qpip": tax_result["qpip"],
                "total_deductions": tax_result["total_deductions"],
            },
            "assumptions": {
                "hours_per_day": hours_per_day,
                "days_per_week": days_per_week,
                "weeks_per_year": weeks_per_year,
                "province": province,
                "province_name": PROVINCES.get(province, province),
                "tax_year": 2026,
                "is_self_employed": is_self_employed,
            },
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
