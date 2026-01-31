# Canadian Pay Converter + After-Tax Estimator

A lightweight single-page web app that converts pay rates between different periods and estimates take-home pay under Canadian tax rules.

## Features

- **Pay Period Conversion**: Instantly convert between hourly, daily, weekly, bi-weekly, monthly, per 8 months, and annual rates
- **After-Tax Estimates**: See estimated take-home pay for all periods side-by-side
- **All Provinces/Territories**: Supports all Canadian provinces and territories, including special handling for Quebec
- **Configurable Assumptions**: Adjust hours per day, days per week, and weeks per year
- **Tax Breakdown**: View detailed breakdown of federal tax, provincial tax, CPP/QPP, EI, and QPIP (Quebec)
- **2026 Tax Year**: Uses official 2026 tax parameters from CRA and Revenu Québec

## Quick Start

```bash
# Run the application
uv run python app.py

# Open browser to http://localhost:5000
```

## How It Works

1. Enter a pay amount in any field (hourly, daily, weekly, etc.)
2. All other fields update automatically with converted amounts
3. Net (after-tax) amounts display alongside gross amounts
4. Adjust assumptions (province, work schedule) in the settings drawer
5. View detailed tax breakdown in the breakdown drawer

## Tax Calculations

The app implements Canadian tax rules for 2026:

- **Federal Income Tax**: Uses CRA T4127 bracket formulas with Basic Personal Amount phase-out
- **Provincial/Territorial Tax**: All provinces/territories with their specific brackets
- **Quebec Tax**: Separate calculation using Revenu Québec brackets and rates
- **CPP/QPP**: Calculates base and second additional contributions
- **EI**: Employment Insurance premiums (different rate for Quebec)
- **QPIP**: Quebec Parental Insurance Plan (Quebec only)

## Assumptions

- Tax year 2026
- Employment income only
- No RRSP contributions, benefits, union dues, or other deductions
- Basic Personal Amount calculated using annual income as proxy for net income
- Self-employed option affects CPP calculation (deductible employer portion)

## Tech Stack

- **Backend**: Python + Flask
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Package Manager**: uv
- **No Build Step**: Direct browser execution

## Project Structure

```
.
├── app.py                 # Flask application
├── tax_calculator.py      # Tax calculation engine
├── templates/
│   └── index.html         # Main page template
├── static/
│   ├── style.css          # Styles
│   └── app.js             # Frontend JavaScript
├── pyproject.toml         # Project configuration
└── README.md              # This file
```

## Development

```bash
# Install dependencies
uv sync

# Run in development mode
uv run python app.py

# The app will be available at http://localhost:5000
```

## Disclaimer

This tool provides estimates only. Actual paycheque withholding may vary based on:
- Individual tax situations
- Employer-specific calculations
- Additional deductions (RRSP, benefits, etc.)
- Tax credits not accounted for

For filing-accurate calculations, consult a tax professional or use official CRA tools.

## Data Sources

- [CRA T4127 - Payroll Deductions Formulas (2026)](https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas.html)
- [Revenu Québec - Income Tax Rates](https://www.revenuquebec.ca/en/citizens/income-tax-return/completing-your-income-tax-return/income-tax-rates/)

## License

MIT License
