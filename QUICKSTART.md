# Fraud Detection API - Quick Start Guide

## Overview

A complete full-stack web application for detecting fraudulent transactions using Machine Learning. Built with Python Flask backend and modern HTML/CSS/JavaScript frontend.

## Features

- **Machine Learning Model**: XGBoost classifier with 99.6% accuracy
- **Beautiful UI**: Modern, responsive web interface
- **Real-time Analysis**: Instant fraud detection results
- **RESTful API**: Easy to integrate with other systems
- **Production Ready**: Includes deployment configurations

## Installation

### Option 1: Automated Installation (Recommended)

**Linux/Mac:**
```bash
chmod +x install.sh
./install.sh
```

**Windows:**
```cmd
install.bat
```

### Option 2: Manual Installation

1. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate virtual environment:**
   ```bash
   # Linux/Mac
   source venv/bin/activate

   # Windows
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the model:**
   ```bash
   cd src
   python train_model.py
   cd ..
   ```

## Running the Application

### Option 1: Using Scripts

**Linux/Mac:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

### Option 2: Manual Start

```bash
source venv/bin/activate  # Or venv\Scripts\activate on Windows
python app.py
```

The application will be available at:
**http://localhost:5000**

## Using the Application

1. Open your browser and go to `http://localhost:5000`
2. Fill in the transaction details:
   - Transaction Type (Payment, Transfer, Cash Out, etc.)
   - Amount
   - Origin account balances (old and new)
   - Destination account balances (old and new)
3. Click "Analyze Transaction"
4. View the fraud detection results with risk score and recommendation

## Sample Data

Click the "Fill Sample Data" button to automatically populate the form with example transaction data.

## API Endpoints

- **GET /health** - Check API health status
- **GET /model_info** - Get model performance metrics
- **POST /predict** - Analyze a single transaction
- **POST /batch_predict** - Analyze multiple transactions

## Example API Request

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "type": "TRANSFER",
    "amount": 250000.00,
    "oldbalanceOrg": 300000.00,
    "newbalanceOrig": 50000.00,
    "oldbalanceDest": 0,
    "newbalanceDest": 250000.00
  }'
```

## Project Structure

```
fraud-detection-api/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── Procfile              # Deployment config
├── runtime.txt           # Python version
├── src/
│   ├── preprocessor.py   # Data preprocessing
│   └── train_model.py    # Model training
├── static/
│   ├── index.html        # Frontend HTML
│   ├── style.css         # Styles
│   └── script.js         # JavaScript
├── models/               # Trained model files
├── install.sh/.bat       # Installation scripts
└── start.sh/.bat         # Start scripts
```

## Technology Stack

**Backend:**
- Python 3.10+
- Flask (Web Framework)
- XGBoost (Machine Learning)
- scikit-learn (Preprocessing)
- pandas/numpy (Data Processing)

**Frontend:**
- HTML5
- CSS3 (Modern, responsive design)
- Vanilla JavaScript (No frameworks)

## Model Performance

- **Balanced Accuracy:** 99.6%
- **Precision:** 100%
- **Recall:** 99.2%
- **F1 Score:** 99.6%

## Troubleshooting

### Port Already in Use
```bash
# Change the port in app.py or use environment variable
export PORT=5001
python app.py
```

### Model Not Found
```bash
# Retrain the model
cd src
python train_model.py
cd ..
```

### Dependencies Installation Failed
```bash
# Upgrade pip first
pip install --upgrade pip

# Then install dependencies
pip install -r requirements.txt
```

## Deployment

The application is ready to deploy to:
- Heroku
- AWS Elastic Beanstalk
- Google Cloud Run
- Azure App Service
- DigitalOcean
- Railway
- Render

## Support

For issues or questions, check the README.md file for detailed documentation.

## License

This project is provided for educational and commercial use.

---

**Built with ❤️ by Blocker Fraud Company**

**Expected Profit: R$ 57,251,574.44**
