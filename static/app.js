// Canadian Pay Converter + After-Tax Estimator
// Frontend JavaScript

(function() {
    'use strict';

    // DOM Elements
    const inputs = {
        hourly: document.getElementById('hourly'),
        daily: document.getElementById('daily'),
        weekly: document.getElementById('weekly'),
        biweekly: document.getElementById('biweekly'),
        monthly: document.getElementById('monthly'),
        per_8_months: document.getElementById('per_8_months'),
        annual: document.getElementById('annual'),
    };

    const settings = {
        hoursPerDay: document.getElementById('hours-per-day'),
        daysPerWeek: document.getElementById('days-per-week'),
        weeksPerYear: document.getElementById('weeks-per-year'),
        province: document.getElementById('province'),
        selfEmployed: document.getElementById('self-employed'),
    };

    const drawers = {
        assumptions: {
            toggle: document.getElementById('assumptions-toggle'),
            content: document.getElementById('assumptions-content'),
        },
        breakdown: {
            toggle: document.getElementById('breakdown-toggle'),
            content: document.getElementById('breakdown-content'),
        },
    };

    // State
    let lastEditedPeriod = null;
    let debounceTimer = null;

    // Initialize
    function init() {
        setupEventListeners();
        setupDrawers();
        
        // Set default value
        inputs.annual.value = '60000';
        lastEditedPeriod = 'annual';
        calculate();
        
        // Open assumptions drawer by default since it's at the top
        setTimeout(() => {
            drawers.assumptions.toggle.click();
        }, 100);
    }

    // Setup event listeners
    function setupEventListeners() {
        // Pay input listeners
        Object.keys(inputs).forEach(period => {
            const input = inputs[period];
            
            input.addEventListener('input', () => {
                lastEditedPeriod = period;
                debouncedCalculate();
            });
            
            input.addEventListener('focus', () => {
                input.select();
            });
        });

        // Settings listeners
        Object.values(settings).forEach(setting => {
            setting.addEventListener('change', () => {
                calculate();
            });
        });
    }

    // Setup drawer toggles
    function setupDrawers() {
        Object.values(drawers).forEach(drawer => {
            drawer.toggle.addEventListener('click', () => {
                const isActive = drawer.toggle.classList.contains('active');
                
                // Close all drawers
                Object.values(drawers).forEach(d => {
                    d.toggle.classList.remove('active');
                    d.content.classList.remove('active');
                });
                
                // Open clicked drawer if it was closed
                if (!isActive) {
                    drawer.toggle.classList.add('active');
                    drawer.content.classList.add('active');
                }
            });
        });
    }

    // Debounced calculate
    function debouncedCalculate() {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(calculate, 150);
    }

    // Format currency
    function formatCurrency(amount) {
        return new Intl.NumberFormat('en-CA', {
            style: 'currency',
            currency: 'CAD',
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        }).format(amount);
    }

    // Get current values
    function getCurrentValues() {
        const amount = parseFloat(inputs[lastEditedPeriod]?.value) || 0;
        
        return {
            amount: amount,
            from_period: lastEditedPeriod,
            province: settings.province.value,
            hours_per_day: parseFloat(settings.hoursPerDay.value) || 8,
            days_per_week: parseFloat(settings.daysPerWeek.value) || 5,
            weeks_per_year: parseFloat(settings.weeksPerYear.value) || 52,
            is_self_employed: settings.selfEmployed.checked,
        };
    }

    // Calculate and update UI
    async function calculate() {
        if (!lastEditedPeriod) return;

        const values = getCurrentValues();
        
        // Show loading state
        document.body.classList.add('loading');

        try {
            const response = await fetch('/api/calculate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(values),
            });

            if (!response.ok) {
                throw new Error('Calculation failed');
            }

            const data = await response.json();
            updateUI(data);
        } catch (error) {
            console.error('Calculation error:', error);
            showError('Failed to calculate. Please try again.');
        } finally {
            document.body.classList.remove('loading');
        }
    }

    // Update UI with calculation results
    function updateUI(data) {
        const { periods, annual_summary, assumptions } = data;

        // Update all period inputs (except the one being edited)
        Object.keys(periods).forEach(period => {
            const periodData = periods[period];
            
            // Update input value (if not the active input)
            if (period !== lastEditedPeriod) {
                const input = inputs[period];
                if (input) {
                    input.value = periodData.gross.toFixed(2);
                }
            }
            
            // Update net display
            const netElement = document.getElementById(`${period}-net`);
            if (netElement) {
                netElement.textContent = formatCurrency(periodData.net);
            }
            
            // Update effective rate
            const rateElement = document.getElementById(`${period}-rate`);
            if (rateElement) {
                rateElement.textContent = `${periodData.effective_rate}% kept`;
            }
        });

        // Update breakdown
        document.getElementById('breakdown-gross').textContent = formatCurrency(annual_summary.gross);
        document.getElementById('breakdown-federal').textContent = formatCurrency(annual_summary.federal_tax);
        document.getElementById('breakdown-provincial').textContent = formatCurrency(annual_summary.provincial_tax);
        document.getElementById('breakdown-cpp').textContent = formatCurrency(annual_summary.cpp);
        document.getElementById('breakdown-ei').textContent = formatCurrency(annual_summary.ei);
        document.getElementById('breakdown-total').textContent = formatCurrency(annual_summary.total_deductions);
        document.getElementById('breakdown-net').textContent = formatCurrency(annual_summary.net);

        // Show/hide QPIP row
        const qpipRow = document.getElementById('qpip-row');
        const qpipAmount = document.getElementById('breakdown-qpip');
        if (assumptions.province === 'QC') {
            qpipRow.style.display = 'flex';
            qpipAmount.textContent = formatCurrency(annual_summary.qpip);
        } else {
            qpipRow.style.display = 'none';
        }

        // Clear any errors
        clearErrors();
    }

    // Show error message
    function showError(message) {
        // Remove existing error banner
        const existing = document.querySelector('.error-banner');
        if (existing) {
            existing.remove();
        }

        // Create error banner
        const banner = document.createElement('div');
        banner.className = 'warning-banner error-banner';
        banner.textContent = message;
        
        const main = document.querySelector('main');
        main.insertBefore(banner, main.firstChild);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            banner.remove();
        }, 5000);
    }

    // Clear errors
    function clearErrors() {
        const banner = document.querySelector('.error-banner');
        if (banner) {
            banner.remove();
        }
        
        Object.values(inputs).forEach(input => {
            input.classList.remove('error');
        });
    }

    // Start the app
    init();
})();
