"""Canadian Tax Calculator for 2026

Implements tax calculations based on CRA T4127 formulas and Revenu Québec rates.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class TaxBracket:
    """Tax bracket with threshold, rate, and constant"""

    threshold: float
    rate: float
    constant: float


@dataclass
class TaxParams:
    """Tax parameters for a jurisdiction"""

    brackets: List[TaxBracket]
    basic_personal_amount: float
    bpa_phase_out_threshold: float = 0
    bpa_phase_out_rate: float = 0


# 2026 Federal Tax Brackets (from T4127)
FEDERAL_BRACKETS_2026 = [
    TaxBracket(0, 0.15, 0),
    TaxBracket(57375, 0.205, 3156),
    TaxBracket(114751, 0.26, 9463),
    TaxBracket(177882, 0.29, 14794),
    TaxBracket(253414, 0.33, 24922),
]

# 2026 Federal Basic Personal Amount
FEDERAL_BPA_2026 = 16129
FEDERAL_BPA_PHASE_OUT_THRESHOLD = 177882
FEDERAL_BPA_PHASE_OUT_RATE = 0.15

# Canada Employment Amount 2026
CANADA_EMPLOYMENT_AMOUNT_2026 = 1591

# CPP/QPP 2026 Parameters
YMPE_2026 = 74600
YAMPE_2026 = 85000
BASIC_EXEMPTION_2026 = 3500
CPP_RATE_2026 = 0.0595  # 5.95%
QPP_RATE_2026 = 0.0630  # 6.30%
CPP2_RATE_2026 = 0.04  # 4% on amount between YMPE and YAMPE

# EI 2026 Parameters
EI_MAX_INSURABLE_2026 = 59500
EI_RATE_2026 = 0.0163  # 1.63% (outside QC)
EI_RATE_QC_2026 = 0.0127  # 1.27% (Quebec)

# QPIP 2026 Parameters (Quebec only)
QPIP_MAX_INSURABLE_2026 = 97000
QPIP_RATE_2026 = 0.00494  # 0.494%

# Provincial/Territorial Tax Brackets 2026 (from T4127)
PROVINCIAL_BRACKETS_2026: Dict[str, List[TaxBracket]] = {
    "AB": [
        TaxBracket(0, 0.10, 0),
        TaxBracket(161369, 0.12, 3227),
        TaxBracket(193918, 0.13, 5167),
        TaxBracket(258517, 0.14, 7752),
        TaxBracket(387781, 0.15, 11634),
        TaxBracket(516952, 0.16, 16804),
    ],
    "BC": [
        TaxBracket(0, 0.0506, 0),
        TaxBracket(49279, 0.077, 1306),
        TaxBracket(98560, 0.105, 4065),
        TaxBracket(113158, 0.1229, 5829),
        TaxBracket(137407, 0.147, 9120),
        TaxBracket(186306, 0.168, 13033),
        TaxBracket(259829, 0.1895, 17038),
        TaxBracket(437858, 0.217, 29047),
        TaxBracket(524738, 0.226, 32990),
    ],
    "MB": [
        TaxBracket(0, 0.108, 0),
        TaxBracket(47564, 0.1275, 927),
        TaxBracket(101200, 0.174, 5632),
    ],
    "NB": [
        TaxBracket(0, 0.094, 0),
        TaxBracket(51887, 0.14, 2386),
        TaxBracket(103775, 0.16, 4461),
        TaxBracket(176756, 0.178, 7644),
        TaxBracket(202240, 0.20, 11689),
    ],
    "NL": [
        TaxBracket(0, 0.087, 0),
        TaxBracket(44328, 0.145, 2572),
        TaxBracket(88660, 0.158, 3725),
        TaxBracket(157900, 0.178, 6883),
        TaxBracket(220000, 0.198, 10041),
        TaxBracket(282500, 0.208, 12841),
        TaxBracket(564000, 0.213, 24253),
        TaxBracket(1128000, 0.218, 29873),
    ],
    "NS": [
        TaxBracket(0, 0.0879, 0),
        TaxBracket(30507, 0.1495, 1879),
        TaxBracket(61015, 0.1667, 2929),
        TaxBracket(95831, 0.175, 3730),
        TaxBracket(154650, 0.21, 7081),
        TaxBracket(206600, 0.24, 13279),
    ],
    "NT": [
        TaxBracket(0, 0.059, 0),
        TaxBracket(54411, 0.086, 1468),
        TaxBracket(108822, 0.122, 5385),
        TaxBracket(177922, 0.1405, 7400),
        TaxBracket(266673, 0.178, 17399),
    ],
    "NU": [
        TaxBracket(0, 0.04, 0),
        TaxBracket(54707, 0.07, 1641),
        TaxBracket(109413, 0.09, 3830),
        TaxBracket(177922, 0.115, 6566),
    ],
    "ON": [
        TaxBracket(0, 0.0505, 0),
        TaxBracket(52886, 0.0915, 2167),
        TaxBracket(105775, 0.1116, 4293),
        TaxBracket(150000, 0.1216, 5793),
        TaxBracket(220000, 0.1316, 7993),
    ],
    "PE": [
        TaxBracket(0, 0.095, 0),
        TaxBracket(33328, 0.1347, 1323),
        TaxBracket(66657, 0.166, 3420),
        TaxBracket(100000, 0.176, 4416),
        TaxBracket(160000, 0.185, 5856),
    ],
    "SK": [
        TaxBracket(0, 0.105, 0),
        TaxBracket(54319, 0.125, 1086),
        TaxBracket(155695, 0.145, 4198),
    ],
    "YT": [
        TaxBracket(0, 0.064, 0),
        TaxBracket(57375, 0.09, 1491),
        TaxBracket(114751, 0.109, 3670),
        TaxBracket(177882, 0.128, 7051),
        TaxBracket(253414, 0.15, 12639),
        TaxBracket(500000, 0.165, 16440),
    ],
}

# Provincial Basic Personal Amounts 2026
PROVINCIAL_BPA_2026: Dict[str, float] = {
    "AB": 16129,
    "BC": 12680,
    "MB": 16129,
    "NB": 13844,
    "NL": 11325,
    "NS": 11894,
    "NT": 17282,
    "NU": 17282,
    "ON": 12699,
    "PE": 14250,
    "SK": 19392,
    "YT": 16129,
}

# Quebec Tax Brackets 2026 (from Revenu Québec)
QUEBEC_BRACKETS_2026 = [
    (0, 0.14),
    (53255, 0.19),
    (106495, 0.24),
    (129590, 0.2575),
]

# Quebec Basic Personal Amount 2026
QUEBEC_BPA_2026 = 18952


def calculate_federal_tax(income: float) -> float:
    """Calculate federal income tax for 2026"""
    if income <= 0:
        return 0

    # Find the appropriate bracket
    bracket = FEDERAL_BRACKETS_2026[0]
    for b in FEDERAL_BRACKETS_2026:
        if income >= b.threshold:
            bracket = b
        else:
            break

    # Calculate basic tax using bracket formula: R * A - K
    basic_tax = bracket.rate * income - bracket.constant

    # Calculate Basic Personal Amount (with phase-out)
    bpa = FEDERAL_BPA_2026
    if income > FEDERAL_BPA_PHASE_OUT_THRESHOLD:
        phase_out = (
            income - FEDERAL_BPA_PHASE_OUT_THRESHOLD
        ) * FEDERAL_BPA_PHASE_OUT_RATE
        bpa = max(0, FEDERAL_BPA_2026 - phase_out)

    # Apply BPA credit (15% of BPA)
    bpa_credit = bpa * 0.15

    # Canada Employment Amount credit (15% of min(income, amount))
    employment_amount = min(income, CANADA_EMPLOYMENT_AMOUNT_2026)
    employment_credit = employment_amount * 0.15

    # Final federal tax
    final_tax = max(0, basic_tax - bpa_credit - employment_credit)

    return final_tax


def calculate_provincial_tax(income: float, province: str) -> float:
    """Calculate provincial/territorial income tax for 2026"""
    if income <= 0:
        return 0

    if province == "QC":
        return calculate_quebec_tax(income)

    if province not in PROVINCIAL_BRACKETS_2026:
        return 0

    brackets = PROVINCIAL_BRACKETS_2026[province]
    bpa = PROVINCIAL_BPA_2026.get(province, 0)

    # Find the appropriate bracket
    bracket = brackets[0]
    for b in brackets:
        if income >= b.threshold:
            bracket = b
        else:
            break

    # Calculate basic tax using bracket formula: V * A - KP
    basic_tax = bracket.rate * income - bracket.constant

    # Apply BPA credit (at lowest rate)
    lowest_rate = brackets[0].rate
    bpa_credit = bpa * lowest_rate

    # Final provincial tax
    final_tax = max(0, basic_tax - bpa_credit)

    return final_tax


def calculate_quebec_tax(income: float) -> float:
    """Calculate Quebec income tax for 2026"""
    if income <= 0:
        return 0

    tax = 0
    prev_threshold = 0

    for threshold, rate in QUEBEC_BRACKETS_2026:
        if income > threshold:
            tax += (threshold - prev_threshold) * rate
            prev_threshold = threshold
        else:
            tax += (income - prev_threshold) * rate
            break
    else:
        # Income exceeds highest bracket
        tax += (income - prev_threshold) * QUEBEC_BRACKETS_2026[-1][1]

    # Apply Quebec Basic Personal Amount credit (at lowest rate: 14%)
    bpa_credit = QUEBEC_BPA_2026 * 0.14

    return max(0, tax - bpa_credit)


def calculate_cpp(income: float, is_quebec: bool = False) -> float:
    """Calculate CPP/QPP contributions for 2026"""
    if income <= BASIC_EXEMPTION_2026:
        return 0

    # Calculate pensionable earnings
    pensionable_earnings = max(0, min(income, YMPE_2026) - BASIC_EXEMPTION_2026)

    # Base contribution
    rate = QPP_RATE_2026 if is_quebec else CPP_RATE_2026
    base_cpp = pensionable_earnings * rate

    # Second additional contribution (CPP2/QPP2)
    cpp2_earnings = max(0, min(income, YAMPE_2026) - YMPE_2026)
    cpp2 = cpp2_earnings * CPP2_RATE_2026

    return base_cpp + cpp2


def calculate_ei(income: float, is_quebec: bool = False) -> float:
    """Calculate EI premiums for 2026"""
    insurable_earnings = min(income, EI_MAX_INSURABLE_2026)
    rate = EI_RATE_QC_2026 if is_quebec else EI_RATE_2026
    return insurable_earnings * rate


def calculate_qpip(income: float) -> float:
    """Calculate QPIP premiums for 2026 (Quebec only)"""
    insurable_earnings = min(income, QPIP_MAX_INSURABLE_2026)
    return insurable_earnings * QPIP_RATE_2026


def calculate_net_income(
    gross_income: float, province: str, is_self_employed: bool = False
) -> Dict[str, float]:
    """Calculate net income and all deductions

    Returns a dictionary with:
    - gross: gross income
    - federal_tax: federal income tax
    - provincial_tax: provincial/territorial income tax
    - cpp: CPP/QPP contributions
    - ei: EI premiums
    - qpip: QPIP premiums (Quebec only)
    - total_deductions: sum of all deductions
    - net: net income after deductions
    """
    is_quebec = province == "QC"

    # Calculate all deductions
    federal_tax = calculate_federal_tax(gross_income)
    provincial_tax = calculate_provincial_tax(gross_income, province)
    cpp = calculate_cpp(gross_income, is_quebec)
    ei = calculate_ei(gross_income, is_quebec)
    qpip = calculate_qpip(gross_income) if is_quebec else 0

    # For self-employed, adjust CPP (employer portion is tax deductible)
    # Simplified: self-employed pay both portions but can deduct employer portion
    if is_self_employed:
        # Employer portion is tax deductible (roughly half)
        cpp_deduction = cpp * 0.5
        federal_tax = calculate_federal_tax(gross_income - cpp_deduction)
        provincial_tax = calculate_provincial_tax(
            gross_income - cpp_deduction, province
        )

    total_deductions = federal_tax + provincial_tax + cpp + ei + qpip
    net_income = gross_income - total_deductions

    return {
        "gross": round(gross_income, 2),
        "federal_tax": round(federal_tax, 2),
        "provincial_tax": round(provincial_tax, 2),
        "cpp": round(cpp, 2),
        "ei": round(ei, 2),
        "qpip": round(qpip, 2),
        "total_deductions": round(total_deductions, 2),
        "net": round(net_income, 2),
    }


def convert_pay_periods(
    amount: float,
    from_period: str,
    hours_per_day: float = 8,
    days_per_week: float = 5,
    weeks_per_year: float = 52,
) -> Dict[str, float]:
    """Convert pay amount from one period to all other periods

    Supported periods: hourly, daily, weekly, biweekly, monthly, per_8_months, annual
    """
    # First convert to annual
    if from_period == "hourly":
        annual = amount * hours_per_day * days_per_week * weeks_per_year
    elif from_period == "daily":
        annual = amount * days_per_week * weeks_per_year
    elif from_period == "weekly":
        annual = amount * weeks_per_year
    elif from_period == "biweekly":
        annual = amount * (weeks_per_year / 2)
    elif from_period == "monthly":
        annual = amount * 12
    elif from_period == "per_8_months":
        annual = amount * (12 / 8)
    elif from_period == "annual":
        annual = amount
    else:
        annual = 0

    # Convert annual to all periods
    return {
        "hourly": annual / (hours_per_day * days_per_week * weeks_per_year),
        "daily": annual / (days_per_week * weeks_per_year),
        "weekly": annual / weeks_per_year,
        "biweekly": annual / (weeks_per_year / 2),
        "monthly": annual / 12,
        "per_8_months": annual / (12 / 8),
        "annual": annual,
    }
