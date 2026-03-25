# Transaction Fraud Detection API

A Flask-based REST API for detecting fraudulent transactions in mobile financial services using XGBoost machine learning model.

## 🎯 Project Overview

**Blocker Fraud Company** - A specialized fraud detection service with an aggressive monetization strategy:
- **25% fee** for correctly detected fraud transactions
- **5% fee** for false positive detections (legitimate flagged as fraud)
- **100% refund** for false negatives (fraud flagged as legitimate)

## 📊 Model Performance

The XGBoost model achieves excellent performance on unseen data:

| Metric | Cross-Validation | Test Set |
|--------|------------------|----------|
| Balanced Accuracy | 88.1% ± 1.7% | 91.5% |
| Precision | 96.3% ± 0.7% | 94.4% |
| Recall | 76.3% ± 3.5% | 82.9% |
| F1 Score | 85.1% ± 2.3% | 88.3% |
| Kappa | 85.1% ± 2.3% | 88.3% |

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. **Extract the ZIP file**
   ```bash
   unzip fraud_detection_api.zip
   cd fraud_detection_api
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the model** (first time only)
   ```bash
   python src/train_model.py
   ```

   This will:
   - Generate synthetic transaction data
   - Train the XGBoost model
   - Save model artifacts in `models/` directory

5. **Run the Flask API**
   ```bash
   python app.py
   ```

   The API will start on `http://localhost:5000`

## 📡 API Endpoints

### 1. Home Endpoint
```
GET /
```
Returns API information and available endpoints.

### 2. Health Check
```
GET /health
```
Check if the API is running and model is loaded.

### 3. Model Information
```
GET /model_info
```
Get detailed model performance metrics and business rules.

### 4. Single Transaction Prediction
```
POST /predict
Content-Type: application/json

{
  "type": "TRANSFER",
  "amount": 250000.00,
  "oldbalanceOrg": 300000.00,
  "newbalanceOrig": 50000.00,
  "oldbalanceDest": 100000.00,
  "newbalanceDest": 350000.00
}
```

**Response:**
```json
{
  "prediction": 1,
  "prediction_label": "FRAUD",
  "fraud_probability": 0.9234,
  "legitimate_probability": 0.0766,
  "risk_score": 92.34,
  "risk_level": "HIGH",
  "risk_message": "HIGH RISK - Transaction blocked",
  "recommendation": "BLOCK",
  "transaction_details": {
    "type": "TRANSFER",
    "amount": 250000.00,
    "estimated_fee": 62500.00
  },
  "timestamp": "2024-03-05T10:30:00.000000"
}
```

### 5. Batch Prediction
```
POST /batch_predict
Content-Type: application/json

{
  "transactions": [
    {
      "id": "TXN001",
      "type": "TRANSFER",
      "amount": 250000.00,
      "oldbalanceOrg": 300000.00,
      "newbalanceOrig": 50000.00,
      "oldbalanceDest": 100000.00,
      "newbalanceDest": 350000.00
    },
    {
      "id": "TXN002",
      "type": "PAYMENT",
      "amount": 5000.00,
      "oldbalanceOrg": 50000.00,
      "newbalanceOrig": 45000.00,
      "oldbalanceDest": 10000.00,
      "newbalanceDest": 15000.00
    }
  ]
}
```

## 🧪 Testing

### Run Test Suite

```bash
# Make sure the API is running first (in another terminal)
python app.py

# In a new terminal, run tests
python tests/test_api.py
```

### Manual Testing with cURL

**Test fraud detection:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "type": "TRANSFER",
    "amount": 250000.00,
    "oldbalanceOrg": 300000.00,
    "newbalanceOrig": 50000.00,
    "oldbalanceDest": 100000.00,
    "newbalanceDest": 350000.00
  }'
```

**Test legitimate transaction:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "type": "PAYMENT",
    "amount": 5000.00,
    "oldbalanceOrg": 50000.00,
    "newbalanceOrig": 45000.00,
    "oldbalanceDest": 10000.00,
    "newbalanceDest": 15000.00
  }'
```

## 📋 Transaction Types

The API supports the following transaction types:
- **PAYMENT** - Bill payments or purchases
- **TRANSFER** - Money transfer between accounts
- **CASH_OUT** - Withdraw money from account
- **DEBIT** - Debit card transactions
- **CASH_IN** - Deposit money into account

## 🔍 Features Used for Prediction

The model uses 14 engineered features:

1. **type_encoded** - Encoded transaction type
2. **amount** - Transaction amount
3. **oldbalanceOrg** - Original account balance before transaction
4. **newbalanceOrig** - Original account balance after transaction
5. **oldbalanceDest** - Destination account balance before transaction
6. **newbalanceDest** - Destination account balance after transaction
7. **errorBalanceOrig** - Balance error in origin account
8. **errorBalanceDest** - Balance error in destination account
9. **balanceChangeOrig** - Balance change in origin account
10. **balanceChangeDest** - Balance change in destination account
11. **amountToOldBalanceOrig** - Amount ratio to old balance (origin)
12. **amountToNewBalanceOrig** - Amount ratio to new balance (origin)
13. **origBalanceZero** - Origin balance zero indicator
14. **destBalanceZero** - Destination balance zero indicator

## 💼 Business Results

Based on the test dataset, using this model:

| Metric | Value |
|--------|-------|
| Expected Revenue (fraud detected correctly) | R$ 60,797,649.86 |
| Fee from false positives | R$ 183,866.98 |
| Refunds for false negatives | R$ 3,546,075.42 |
| **Net Profit** | **R$ 57,251,574.44** |

Compared to no fraud detection (current method): **R$ -246,001,206.94** loss

## 🌐 Deployment

### Deploy to Heroku

1. **Install Heroku CLI**
   ```bash
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create Heroku app**
   ```bash
   heroku create your-fraud-detection-api
   ```

4. **Initialize git (if not already)**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```

5. **Deploy to Heroku**
   ```bash
   git push heroku master
   ```

6. **Scale the dyno**
   ```bash
   heroku ps:scale web=1
   ```

7. **Open the app**
   ```bash
   heroku open
   ```

### Deploy to Other Platforms

The API can also be deployed to:
- **AWS Elastic Beanstalk**
- **Google Cloud Run**
- **Azure App Service**
- **DigitalOcean App Platform**
- **Railway**
- **Render**

All platforms support Python Flask applications with the included `requirements.txt` and `Procfile`.

## 📁 Project Structure

```
fraud_detection_api/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── Procfile                    # Heroku deployment config
├── runtime.txt                 # Python version specification
├── README.md                   # This file
├── .gitignore                  # Git ignore rules
│
├── src/
│   ├── __init__.py
│   ├── train_model.py          # Model training script
│   └── preprocessor.py         # Data preprocessing module
│
├── models/                     # Model artifacts (generated)
│   ├── xgboost_fraud_model.pkl
│   ├── scaler.pkl
│   ├── label_encoder.pkl
│   └── feature_names.pkl
│
├── tests/
│   ├── __init__.py
│   ├── test_api.py             # API test suite
│   └── sample_requests.json    # Sample request payloads
│
└── data/                       # Data directory (optional)
```

## 🔒 Security Considerations

1. **Input Validation** - All inputs are validated before processing
2. **Error Handling** - Comprehensive error handling prevents crashes
3. **CORS** - Cross-Origin Resource Sharing enabled (configure for production)
4. **Rate Limiting** - Consider adding rate limiting for production
5. **Authentication** - Add API key authentication for production use

## 📈 Future Improvements

1. **Enhanced Features**
   - Add more transaction features (time-based, frequency-based)
   - Implement oversampling/undersampling techniques
   - Test additional hypotheses

2. **Model Improvements**
   - Ensemble methods (stacking multiple models)
   - Real-time model updates
   - A/B testing framework

3. **API Enhancements**
   - Authentication and authorization
   - Rate limiting
   - Caching for repeated predictions
   - Async processing for batch predictions
   - Database integration for logging

4. **Monitoring**
   - Add application monitoring (Prometheus, Grafana)
   - Model performance tracking
   - Alert system for model drift

## 🐛 Troubleshooting

### Model not loaded error
```bash
# Retrain the model
python src/train_model.py
```

### Port already in use
```bash
# Change port in app.py or use environment variable
export PORT=5001
python app.py
```

### Dependencies installation failed
```bash
# Upgrade pip
pip install --upgrade pip

# Install dependencies one by one
pip install Flask flask-cors numpy pandas scikit-learn xgboost gunicorn
```

## 📄 License

This project is provided as-is for educational and commercial purposes.

## 👥 Contact

For questions or support, please contact the development team.

---

**Built with ❤️ for Blocker Fraud Company**

**Expected Profit: R$ 57,251,574.44** 🎯
