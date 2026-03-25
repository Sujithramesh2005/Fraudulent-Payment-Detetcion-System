// API Configuration
const API_BASE_URL = window.location.origin;

// DOM Elements
const transactionForm = document.getElementById('transactionForm');
const analyzeBtn = document.getElementById('analyzeBtn');
const btnText = document.getElementById('btnText');
const btnLoader = document.getElementById('btnLoader');
const resultSection = document.getElementById('resultSection');
const resultContent = document.getElementById('resultContent');
const fillSampleBtn = document.getElementById('fillSampleBtn');
const healthStatus = document.getElementById('healthStatus');

// Sample transactions data
const sampleTransactions = {
    fraud: {
        type: 'TRANSFER',
        amount: 250000.00,
        oldbalanceOrg: 300000.00,
        newbalanceOrig: 50000.00,
        oldbalanceDest: 0,
        newbalanceDest: 250000.00
    },
    legitimate: {
        type: 'PAYMENT',
        amount: 5000.00,
        oldbalanceOrg: 50000.00,
        newbalanceOrig: 45000.00,
        oldbalanceDest: 10000.00,
        newbalanceDest: 15000.00
    }
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkHealth();
    setupEventListeners();
});

// Setup Event Listeners
function setupEventListeners() {
    transactionForm.addEventListener('submit', handleSubmit);
    fillSampleBtn.addEventListener('click', fillSampleData);
}

// Check API Health
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        const statusDot = healthStatus.querySelector('.status-dot');
        const statusText = healthStatus.querySelector('.status-text');

        if (data.status === 'healthy') {
            statusDot.classList.add('healthy');
            statusText.textContent = 'System Healthy';
        } else {
            statusDot.classList.add('unhealthy');
            statusText.textContent = 'System Unhealthy';
        }
    } catch (error) {
        console.error('Health check failed:', error);
        const statusDot = healthStatus.querySelector('.status-dot');
        const statusText = healthStatus.querySelector('.status-text');
        statusDot.classList.add('unhealthy');
        statusText.textContent = 'Connection Failed';
    }
}

// Fill Sample Data
function fillSampleData() {
    const useFraud = Math.random() > 0.5;
    const sample = useFraud ? sampleTransactions.fraud : sampleTransactions.legitimate;

    document.getElementById('transactionType').value = sample.type;
    document.getElementById('amount').value = sample.amount;
    document.getElementById('oldbalanceOrg').value = sample.oldbalanceOrg;
    document.getElementById('newbalanceOrig').value = sample.newbalanceOrig;
    document.getElementById('oldbalanceDest').value = sample.oldbalanceDest;
    document.getElementById('newbalanceDest').value = sample.newbalanceDest;

    // Add a subtle animation
    transactionForm.style.transform = 'scale(0.98)';
    setTimeout(() => {
        transactionForm.style.transform = 'scale(1)';
    }, 100);
}

// Handle Form Submit
async function handleSubmit(e) {
    e.preventDefault();

    // Get form data
    const formData = new FormData(transactionForm);
    const transactionData = {
        type: formData.get('type'),
        amount: parseFloat(formData.get('amount')),
        oldbalanceOrg: parseFloat(formData.get('oldbalanceOrg')),
        newbalanceOrig: parseFloat(formData.get('newbalanceOrig')),
        oldbalanceDest: parseFloat(formData.get('oldbalanceDest')),
        newbalanceDest: parseFloat(formData.get('newbalanceDest'))
    };

    // Validate
    if (!validateTransaction(transactionData)) {
        return;
    }

    // Show loading state
    setLoading(true);
    hideResult();

    try {
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(transactionData)
        });

        const data = await response.json();

        if (response.ok) {
            displayResult(data, transactionData);
        } else {
            displayError(data.error || 'An error occurred');
        }
    } catch (error) {
        console.error('Prediction failed:', error);
        displayError('Failed to connect to the API. Please try again.');
    } finally {
        setLoading(false);
    }
}

// Validate Transaction
function validateTransaction(data) {
    if (!data.type) {
        alert('Please select a transaction type');
        return false;
    }

    if (data.amount <= 0) {
        alert('Amount must be greater than 0');
        return false;
    }

    const numericFields = ['amount', 'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest'];
    for (const field of numericFields) {
        if (isNaN(data[field]) || data[field] < 0) {
            alert(`Invalid value for ${field}`);
            return false;
        }
    }

    return true;
}

// Set Loading State
function setLoading(isLoading) {
    analyzeBtn.disabled = isLoading;
    btnText.style.display = isLoading ? 'none' : 'inline';
    btnLoader.style.display = isLoading ? 'inline-block' : 'none';
}

// Hide Result
function hideResult() {
    resultSection.style.display = 'none';
}

// Display Result
function displayResult(data, transactionData) {
    const isFraud = data.prediction === 1;
    const riskLevel = data.risk_level.toLowerCase();

    resultContent.innerHTML = `
        <div class="result-container">
            <div class="result-header ${isFraud ? 'fraud' : 'legitimate'}">
                <div class="result-icon ${isFraud ? 'fraud' : 'legitimate'}">
                    ${isFraud ? `
                        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <circle cx="12" cy="12" r="10" stroke-width="2"/>
                            <line x1="15" y1="9" x2="9" y2="15" stroke-width="2" stroke-linecap="round"/>
                            <line x1="9" y1="9" x2="15" y2="15" stroke-width="2" stroke-linecap="round"/>
                        </svg>
                    ` : `
                        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <polyline points="22 4 12 14.01 9 11.01" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    `}
                </div>
                <div class="result-info">
                    <h3>${data.prediction_label}</h3>
                    <p>${data.risk_message}</p>
                </div>
            </div>

            <div class="result-details">
                <div class="detail-item">
                    <div class="detail-label">Fraud Probability</div>
                    <div class="detail-value">${(data.fraud_probability * 100).toFixed(2)}%</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Risk Score</div>
                    <div class="detail-value">${data.risk_score.toFixed(2)}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Risk Level</div>
                    <div class="detail-value">${data.risk_level}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Recommendation</div>
                    <div class="detail-value">${data.recommendation}</div>
                </div>
            </div>

            <div class="risk-meter">
                <div class="risk-meter-label">
                    <span>Risk Assessment</span>
                    <span>${data.risk_level}</span>
                </div>
                <div class="risk-meter-bar">
                    <div class="risk-meter-fill ${riskLevel}" style="width: ${data.risk_score}%"></div>
                </div>
            </div>

            <div class="transaction-details">
                <h4>Transaction Details</h4>
                <div class="detail-row">
                    <span>Type</span>
                    <span>${transactionData.type}</span>
                </div>
                <div class="detail-row">
                    <span>Amount</span>
                    <span>R$ ${formatNumber(transactionData.amount)}</span>
                </div>
                <div class="detail-row">
                    <span>Origin Old Balance</span>
                    <span>R$ ${formatNumber(transactionData.oldbalanceOrg)}</span>
                </div>
                <div class="detail-row">
                    <span>Origin New Balance</span>
                    <span>R$ ${formatNumber(transactionData.newbalanceOrig)}</span>
                </div>
                <div class="detail-row">
                    <span>Destination Old Balance</span>
                    <span>R$ ${formatNumber(transactionData.oldbalanceDest)}</span>
                </div>
                <div class="detail-row">
                    <span>Destination New Balance</span>
                    <span>R$ ${formatNumber(transactionData.newbalanceDest)}</span>
                </div>
                ${data.transaction_details.estimated_fee > 0 ? `
                <div class="detail-row">
                    <span>Estimated Fee</span>
                    <span style="color: var(--success); font-weight: 600;">R$ ${formatNumber(data.transaction_details.estimated_fee)}</span>
                </div>
                ` : ''}
            </div>
        </div>
    `;

    resultSection.style.display = 'block';
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Display Error
function displayError(message) {
    resultContent.innerHTML = `
        <div class="result-container">
            <div class="alert alert-error">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <circle cx="12" cy="12" r="10" stroke-width="2"/>
                    <line x1="12" y1="8" x2="12" y2="12" stroke-width="2" stroke-linecap="round"/>
                    <line x1="12" y1="16" x2="12.01" y2="16" stroke-width="2" stroke-linecap="round"/>
                </svg>
                <div>
                    <strong>Error:</strong> ${message}
                </div>
            </div>
        </div>
    `;

    resultSection.style.display = 'block';
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Format Number
function formatNumber(num) {
    return new Intl.NumberFormat('pt-BR', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(num);
}

// Smooth transitions
transactionForm.style.transition = 'transform 0.2s ease';
