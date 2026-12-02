/**
 * Expense Tracker — Vanilla JavaScript
 * =====================================
 * All frontend interactions, form validation, and UI feedback.
 * NO jQuery, NO React, NO external libraries.
 *
 * Functions included:
 * 1. toggleSidebar()           - Mobile sidebar toggle
 * 2. togglePassword()          - Show/hide password input
 * 3. confirmDelete()           - Delete confirmation dialog
 * 4. clearSearch()             - Clear search input and resubmit
 * 5. checkPasswordStrength()   - Password strength indicator
 * 6. validateLoginForm()       - Login form validation
 * 7. validateTransactionForm() - Transaction form validation
 * 8. autoHideMessages()        - Auto-dismiss alert messages
 * 9. renderTrendChart()        - Draw 6-month bar chart on canvas
 * 10. animateCounters()        - Animate card numbers on load
 */

'use strict';


/* ================================================================
   1. SIDEBAR TOGGLE (Mobile)
   ================================================================ */

/**
 * Toggles the sidebar open/closed on mobile screens.
 * Also shows/hides the dark overlay behind the sidebar.
 */
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');

    if (sidebar) {
        sidebar.classList.toggle('sidebar-open');
    }
    if (overlay) {
        overlay.classList.toggle('overlay-visible');
    }
}


/* ================================================================
   2. PASSWORD VISIBILITY TOGGLE
   ================================================================ */

/**
 * Toggles the visibility of a password input field.
 *
 * @param {string} inputId - The ID of the password input element
 * @param {HTMLElement} btn - The toggle button element (for updating icon)
 */
function togglePassword(inputId, btn) {
    const input = document.getElementById(inputId);
    if (!input) return;

    if (input.type === 'password') {
        input.type = 'text';
        btn.textContent = '🙈';  // Eye-closed icon
        btn.setAttribute('aria-label', 'Hide password');
    } else {
        input.type = 'password';
        btn.textContent = '👁';  // Eye icon
        btn.setAttribute('aria-label', 'Show password');
    }
}


/* ================================================================
   3. DELETE CONFIRMATION
   ================================================================ */

/**
 * Shows a confirmation dialog before deleting a transaction.
 * Returns true (allow form submission) or false (cancel deletion).
 *
 * @param {string} transactionTitle - Title of the transaction being deleted
 * @returns {boolean} - True if user confirms, false otherwise
 */
function confirmDelete(transactionTitle) {
    const message = `Are you sure you want to delete "${transactionTitle}"?\n\nThis action cannot be undone.`;
    return window.confirm(message);
}


/* ================================================================
   4. CLEAR SEARCH
   ================================================================ */

/**
 * Clears the search input and submits the filter form
 * to reload the transactions without search terms.
 */
function clearSearch() {
    const searchInput = document.getElementById('searchInput');
    const filterForm = document.getElementById('filterForm');

    if (searchInput) {
        searchInput.value = '';
    }
    if (filterForm) {
        filterForm.submit();
    }
}


/* ================================================================
   5. PASSWORD STRENGTH CHECKER
   ================================================================ */

/**
 * Evaluates password strength and updates the visual strength bar.
 * Strength is based on: length, uppercase, lowercase, numbers, symbols.
 *
 * @param {string} password - The password string to evaluate
 */
function checkPasswordStrength(password) {
    const strengthFill = document.getElementById('strengthFill');
    const strengthLabel = document.getElementById('strengthLabel');

    if (!strengthFill || !strengthLabel) return;

    // Calculate strength score (0-4)
    let score = 0;

    if (password.length >= 8) score++;      // Minimum length
    if (password.length >= 12) score++;     // Longer is stronger
    if (/[A-Z]/.test(password)) score++;    // Has uppercase
    if (/[0-9]/.test(password)) score++;    // Has numbers
    if (/[^A-Za-z0-9]/.test(password)) score++; // Has special chars

    // Map score to width, color, and label
    const levels = [
        { width: '0%',   color: '',                       text: '' },
        { width: '25%',  color: '#ff6b6b',                text: '🔴 Weak' },
        { width: '50%',  color: '#ffd93d',                text: '🟡 Fair' },
        { width: '75%',  color: '#6c63ff',                text: '🔵 Good' },
        { width: '100%', color: '#00d4aa',                text: '🟢 Strong' },
    ];

    // Clamp score to valid index
    const level = levels[Math.min(score, 4)];

    strengthFill.style.width = level.width;
    strengthFill.style.background = level.color;
    strengthLabel.textContent = level.text;
    strengthLabel.style.color = level.color;
}


/* ================================================================
   6. FORM VALIDATION — Login
   ================================================================ */

/**
 * Client-side validation for the login form.
 * This runs BEFORE the form is submitted.
 * Note: Backend validation is ALWAYS the authoritative check.
 */
function validateLoginForm() {
    const username = document.querySelector('#loginForm [name="username"]');
    const password = document.querySelector('#loginForm [name="password"]');
    let isValid = true;

    // Clear previous errors
    clearFieldErrors('loginForm');

    if (username && !username.value.trim()) {
        showFieldError(username, 'Username is required.');
        isValid = false;
    }

    if (password && !password.value.trim()) {
        showFieldError(password, 'Password is required.');
        isValid = false;
    }

    return isValid;
}


/* ================================================================
   7. FORM VALIDATION — Transaction Form
   ================================================================ */

/**
 * Client-side validation for Add/Edit Transaction forms.
 *
 * @returns {boolean} - True if form is valid, false otherwise
 */
function validateTransactionForm() {
    const form = document.getElementById('transactionForm') ||
                 document.getElementById('editTransactionForm');
    if (!form) return true;

    let isValid = true;

    // Clear previous JS-added errors
    clearFieldErrors('transactionForm');
    clearFieldErrors('editTransactionForm');

    // Title validation
    const titleInput = form.querySelector('[name="title"]');
    if (titleInput && !titleInput.value.trim()) {
        showFieldError(titleInput, 'Title is required.');
        isValid = false;
    }

    // Amount validation
    const amountInput = form.querySelector('[name="amount"]');
    if (amountInput) {
        const amount = parseFloat(amountInput.value);
        if (!amountInput.value || isNaN(amount) || amount <= 0) {
            showFieldError(amountInput, 'Amount must be greater than zero.');
            isValid = false;
        }
    }

    // Transaction type validation
    const typeSelect = form.querySelector('[name="transaction_type"]');
    if (typeSelect && !typeSelect.value) {
        showFieldError(typeSelect, 'Please select a transaction type.');
        isValid = false;
    }

    // Category validation
    const categorySelect = form.querySelector('[name="category"]');
    if (categorySelect && !categorySelect.value) {
        showFieldError(categorySelect, 'Please select a category.');
        isValid = false;
    }

    // Date validation
    const dateInput = form.querySelector('[name="date"]');
    if (dateInput && !dateInput.value) {
        showFieldError(dateInput, 'Please select a transaction date.');
        isValid = false;
    }

    return isValid;
}


/* ================================================================
   HELPER: Show/Clear Field Errors
   ================================================================ */

/**
 * Displays an error message below a form input field.
 * Avoids duplicating errors added by Django's backend.
 */
function showFieldError(inputElement, message) {
    // Don't add if Django already showed an error for this field
    const nextSibling = inputElement.nextElementSibling;
    if (nextSibling && nextSibling.classList.contains('field-error') && nextSibling.dataset.jsError) {
        return;
    }

    const errorSpan = document.createElement('span');
    errorSpan.className = 'field-error';
    errorSpan.textContent = message;
    errorSpan.dataset.jsError = 'true';  // Mark as JS-added error

    // Insert after the input (or its wrapper)
    const wrapper = inputElement.closest('.password-wrapper') || inputElement;
    wrapper.parentNode.insertBefore(errorSpan, wrapper.nextSibling);

    // Highlight the input
    inputElement.style.borderColor = 'var(--expense-color)';
}

/**
 * Removes all JS-added field errors from a form.
 */
function clearFieldErrors(formId) {
    const form = document.getElementById(formId);
    if (!form) return;

    // Remove JS-generated error spans
    form.querySelectorAll('[data-js-error]').forEach(el => el.remove());

    // Reset input border colors
    form.querySelectorAll('input, select, textarea').forEach(el => {
        el.style.borderColor = '';
    });
}


/* ================================================================
   8. AUTO-HIDE ALERT MESSAGES
   ================================================================ */

/**
 * Automatically hides flash messages after 5 seconds.
 * Uses a fade-out animation.
 */
function autoHideMessages() {
    const messages = document.querySelectorAll('.alert');
    messages.forEach(function(alert) {
        setTimeout(function() {
            alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(function() {
                if (alert.parentNode) {
                    alert.remove();
                }
            }, 500);
        }, 5000);  // Hide after 5 seconds
    });
}


/* ================================================================
   9. TREND BAR CHART (Vanilla JS Canvas)
   ================================================================ */

/**
 * Renders a simple bar chart showing 6-month income vs expense trend.
 * Uses the HTML5 Canvas API — no external charting library.
 *
 * @param {Array} data - Array of monthly data objects from Django view
 * @param {string} containerId - ID of the container div for the chart
 */
function renderTrendChart(data, containerId) {
    const container = document.getElementById(containerId);
    if (!container || !data || data.length === 0) return;

    // Create canvas element
    const canvas = document.createElement('canvas');
    canvas.style.width = '100%';
    canvas.style.height = '100%';
    container.appendChild(canvas);

    // Set actual pixel dimensions based on container
    const rect = container.getBoundingClientRect();
    canvas.width = rect.width || 600;
    canvas.height = 180;

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;

    // Chart layout constants
    const paddingLeft = 60;
    const paddingRight = 20;
    const paddingTop = 20;
    const paddingBottom = 40;
    const chartWidth = width - paddingLeft - paddingRight;
    const chartHeight = height - paddingTop - paddingBottom;

    // Find the maximum value across all months for scaling
    const allValues = data.flatMap(d => [
        parseFloat(d.income) || 0,
        parseFloat(d.expenses) || 0
    ]);
    const maxValue = Math.max(...allValues, 1);

    const numMonths = data.length;
    const groupWidth = chartWidth / numMonths;
    const barWidth = Math.max(8, groupWidth * 0.3);
    const barGap = 4;

    // Colors — updated for light theme
    const incomeColor  = '#059669';
    const expenseColor = '#DC2626';
    const gridColor    = 'rgba(0,0,0,0.06)';
    const textColor    = '#94A3B8';

    // Draw horizontal grid lines
    const numGridLines = 4;
    ctx.strokeStyle = gridColor;
    ctx.lineWidth = 1;
    ctx.fillStyle = textColor;
    ctx.font = '10px Inter, sans-serif';
    ctx.textAlign = 'right';

    for (let i = 0; i <= numGridLines; i++) {
        const y = paddingTop + chartHeight - (i / numGridLines) * chartHeight;
        ctx.beginPath();
        ctx.moveTo(paddingLeft, y);
        ctx.lineTo(paddingLeft + chartWidth, y);
        ctx.stroke();

        // Y-axis label
        const value = (maxValue * i / numGridLines);
        ctx.fillText(formatAmount(value), paddingLeft - 5, y + 4);
    }

    // Draw bars for each month
    data.forEach(function(month, index) {
        const income = parseFloat(month.income) || 0;
        const expenses = parseFloat(month.expenses) || 0;

        const groupX = paddingLeft + index * groupWidth + groupWidth / 2;

        // Income bar (left of center)
        const incomeBarHeight = (income / maxValue) * chartHeight;
        const incomeX = groupX - barWidth - barGap / 2;
        const incomeY = paddingTop + chartHeight - incomeBarHeight;

        ctx.fillStyle = incomeColor;
        ctx.beginPath();
        ctx.roundRect
            ? ctx.roundRect(incomeX, incomeY, barWidth, incomeBarHeight, [3, 3, 0, 0])
            : ctx.rect(incomeX, incomeY, barWidth, incomeBarHeight);
        ctx.fill();

        // Expense bar (right of center)
        const expenseBarHeight = (expenses / maxValue) * chartHeight;
        const expenseX = groupX + barGap / 2;
        const expenseY = paddingTop + chartHeight - expenseBarHeight;

        ctx.fillStyle = expenseColor;
        ctx.beginPath();
        ctx.roundRect
            ? ctx.roundRect(expenseX, expenseY, barWidth, expenseBarHeight, [3, 3, 0, 0])
            : ctx.rect(expenseX, expenseY, barWidth, expenseBarHeight);
        ctx.fill();

        // Month label below bars
        ctx.fillStyle = textColor;
        ctx.textAlign = 'center';
        ctx.font = '10px Inter, sans-serif';
        ctx.fillText(
            (month.month_name || '').substring(0, 3),  // Abbreviated month name
            groupX,
            paddingTop + chartHeight + 16
        );
    });
}

/**
 * Format a number as a short currency string (e.g., 50000 → "50K")
 */
function formatAmount(value) {
    if (value >= 100000) return '₹' + (value / 100000).toFixed(1) + 'L';
    if (value >= 1000) return '₹' + (value / 1000).toFixed(0) + 'K';
    return '₹' + Math.round(value);
}


/* ================================================================
   10. ANIMATE COUNTER VALUES ON DASHBOARD LOAD
   ================================================================ */

/**
 * Animates dashboard card numbers from 0 to their actual value.
 * Gives a "counting up" visual effect on page load.
 */
function animateCounters() {
    const cardValues = document.querySelectorAll('.card-value');

    cardValues.forEach(function(el) {
        // Try to extract a numeric value from the element text
        const text = el.textContent.trim();
        const match = text.match(/[\d,]+\.?\d*/);
        if (!match) return;

        const finalValue = parseFloat(match[0].replace(/,/g, ''));
        if (isNaN(finalValue) || finalValue === 0) return;

        // Store original text to restore formatting after animation
        const prefix = text.substring(0, text.indexOf(match[0]));
        const suffix = text.substring(text.indexOf(match[0]) + match[0].length);

        const duration = 800;  // milliseconds
        const startTime = performance.now();
        const startValue = 0;

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);

            // Ease-out function: slows down near the end
            const easeOut = 1 - Math.pow(1 - progress, 3);
            const currentValue = startValue + (finalValue - startValue) * easeOut;

            // Format with same decimal places as original
            const decimals = match[0].includes('.') ? 2 : 0;
            el.textContent = prefix + currentValue.toFixed(decimals) + suffix;

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    });
}


/* ================================================================
   11. REAL-TIME SEARCH WITH DEBOUNCE
   ================================================================ */

/**
 * Debounce function: delays function execution until the user
 * stops typing for the specified duration.
 *
 * @param {Function} func - Function to debounce
 * @param {number} delay - Delay in milliseconds
 */
function debounce(func, delay) {
    let timeoutId;
    return function(...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func.apply(this, args), delay);
    };
}

/**
 * Sets up real-time search: submits the search form automatically
 * when the user stops typing for 600ms.
 */
function setupLiveSearch() {
    const searchInput = document.getElementById('searchInput');
    if (!searchInput) return;

    const filterForm = document.getElementById('filterForm');
    if (!filterForm) return;

    const debouncedSubmit = debounce(function() {
        filterForm.submit();
    }, 600);

    searchInput.addEventListener('input', debouncedSubmit);
}


/* ================================================================
   12. DATE FILTER CONSTRAINT
   ================================================================ */

/**
 * Ensures the "To Date" cannot be before the "From Date"
 * in the transaction filter form.
 */
function setupDateFilters() {
    const dateFrom = document.getElementById('dateFrom');
    const dateTo = document.getElementById('dateTo');

    if (!dateFrom || !dateTo) return;

    dateFrom.addEventListener('change', function() {
        // Set minimum value for dateTo
        dateTo.min = this.value;
        // If dateTo is now before dateFrom, reset it
        if (dateTo.value && dateTo.value < this.value) {
            dateTo.value = this.value;
        }
    });

    dateTo.addEventListener('change', function() {
        // Set maximum value for dateFrom
        dateFrom.max = this.value;
    });
}


/* ================================================================
   INITIALIZE EVERYTHING ON PAGE LOAD
   ================================================================ */

document.addEventListener('DOMContentLoaded', function() {

    // Auto-hide flash messages after 5 seconds
    autoHideMessages();

    // Animate counter values on the dashboard
    if (document.querySelector('.card-value')) {
        animateCounters();
    }

    // Setup live search
    setupLiveSearch();

    // Setup date filter constraints
    setupDateFilters();

    // Attach login form validation
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            if (!validateLoginForm()) {
                e.preventDefault();
            }
        });
    }

    // Attach transaction form validation
    const transactionForm = document.getElementById('transactionForm');
    const editForm = document.getElementById('editTransactionForm');

    [transactionForm, editForm].forEach(function(form) {
        if (form) {
            form.addEventListener('submit', function(e) {
                if (!validateTransactionForm()) {
                    e.preventDefault();
                }
            });
        }
    });

    // Close sidebar when clicking a nav link on mobile
    document.querySelectorAll('.nav-link').forEach(function(link) {
        link.addEventListener('click', function() {
            const sidebar = document.getElementById('sidebar');
            const overlay = document.getElementById('sidebarOverlay');
            if (sidebar && sidebar.classList.contains('sidebar-open')) {
                sidebar.classList.remove('sidebar-open');
                overlay && overlay.classList.remove('overlay-visible');
            }
        });
    });

    // Set date input max to today (prevent future dates if needed)
    // We allow future dates for planned transactions, so this is optional.
    // const dateInputs = document.querySelectorAll('input[type="date"]');
    // dateInputs.forEach(d => d.max = new Date().toISOString().split('T')[0]);

    console.log('Expense Tracker JS initialized ✓');
});
