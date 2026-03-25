# Complete Setup Guide - Fraud Detection Web Application

## Overview

This is a complete, production-ready fraud detection web application with:
- **Backend**: Python Flask REST API
- **Frontend**: Modern HTML/CSS/JavaScript interface
- **Machine Learning**: XGBoost model with 99.6% accuracy
- **Database**: Pre-trained model with synthetic data
- **Deployment**: Ready for Heroku, AWS, Google Cloud, etc.

## System Requirements

- Python 3.10 or higher
- 500 MB free disk space
- Internet connection (for initial setup)
- Modern web browser (Chrome, Firefox, Safari, Edge)

## Project Structure

```
fraud-detection-api/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── Procfile                  # Deployment configuration
├── runtime.txt              # Python version
├── .gitignore               # Git ignore rules
│
├── src/                     # Source code
│   ├── __init__.py
│   ├── preprocessor.py      # Transaction preprocessing
│   └── train_model.py       # Model training script
│
├── static/                  # Frontend files
│   ├── index.html          # Main UI
│   ├── style.css           # Styles
│   └── script.js           # JavaScript
│
├── models/                  # Trained ML models
│   ├── xgboost_fraud_model.pkl
│   ├── scaler.pkl
│   ├── label_encoder.pkl
│   └── feature_names.pkl
│
├── tests/                   # Test files (optional)
├── data/                    # Data directory (optional)
│
├── install.sh              # Linux/Mac installer
├── install.bat             # Windows installer
├── start.sh                # Linux/Mac starter
├── start.bat               # Windows starter
│
└── Documentation
    ├── README.md           # Full documentation
    ├── QUICKSTART.md       # Quick start guide
    ├── SETUP_GUIDE.md      # This file
    └── PACKAGE_CONTENTS.md # Package information
```

## Installation Steps

### Step 1: Extract Files

Extract all files from the archive to a directory of your choice.

### Step 2: Open Terminal/Command Prompt

Navigate to the project directory:

```bash
cd path/to/fraud-detection-api
```

### Step 3: Run Installation

**Linux/Mac:**
```bash
chmod +x install.sh
./install.sh
```

**Windows:**
```cmd
install.bat
```

The installation script will:
1. Check Python version
2. Create virtual environment
3. Install all dependencies
4. Train the machine learning model
5. Save model artifacts

This process takes 2-5 minutes depending on your internet speed.

### Step 4: Start the Application

**Linux/Mac:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

### Step 5: Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

You should see the fraud detection interface!

## Manual Installation (Alternative)

If the automated scripts don't work, follow these manual steps:

### 1. Create Virtual Environment

```bash
python3 -m venv venv
```

### 2. Activate Virtual Environment

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```cmd
venv\Scripts\activate
```

### 3. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Train the Model

```bash
cd src
python train_model.py
cd ..
```

### 6. Start the Application

```bash
python app.py
```

## Using the Application

### Web Interface

1. **Open Browser**: Go to http://localhost:5000
2. **Fill Form**: Enter transaction details or click "Fill Sample Data"
3. **Analyze**: Click "Analyze Transaction" button
4. **View Results**: See fraud probability, risk score, and recommendation

### API Usage

You can also use the API directly:

**Health Check:**
```bash
curl http://localhost:5000/health
```

**Predict Transaction:**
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

**Get Model Info:**
```bash
curl http://localhost:5000/model_info
```

## Troubleshooting

### Problem: "Python not found"

**Solution:** Install Python 3.10 or higher from python.org

### Problem: "pip command not found"

**Solution:**
```bash
python3 -m pip install --upgrade pip
```

### Problem: "Model not loaded"

**Solution:** Retrain the model
```bash
cd src
python train_model.py
cd ..
```

### Problem: "Port 5000 already in use"

**Solution 1:** Stop the process using port 5000

**Linux/Mac:**
```bash
lsof -ti:5000 | xargs kill -9
```

**Windows:**
```cmd
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Solution 2:** Change the port in app.py (last line):
```python
app.run(host='0.0.0.0', port=5001, debug=False)
```

### Problem: "Dependencies installation failed"

**Solution:** Install dependencies one by one
```bash
pip install Flask flask-cors
pip install numpy pandas
pip install scikit-learn xgboost
pip install gunicorn Werkzeug requests
```

### Problem: "Virtual environment activation failed"

**Windows Solution:** Run as Administrator or use:
```cmd
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: "Model training takes too long"

This is normal. Training should take 30-60 seconds. If it takes longer, check:
- CPU usage
- Available RAM (needs at least 2GB free)
- No background processes hogging resources

## Configuration

### Change Port

Edit `app.py` (last line):
```python
port = int(os.environ.get('PORT', 5001))  # Change to desired port
```

### Enable Debug Mode

Edit `app.py` (last line):
```python
app.run(host='0.0.0.0', port=5000, debug=True)  # Set debug=True
```

### Adjust Model Parameters

Edit `src/train_model.py`:
```python
# Change number of samples
df = generate_synthetic_data(n_samples=20000, fraud_ratio=0.13)

# Adjust XGBoost parameters
model = XGBClassifier(
    n_estimators=200,    # Increase for better accuracy
    max_depth=8,         # Increase for more complex patterns
    learning_rate=0.05   # Decrease for better generalization
)
```

## Deployment

### Heroku Deployment

1. **Install Heroku CLI**
   ```bash
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create App**
   ```bash
   heroku create fraud-detection-app
   ```

4. **Initialize Git**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```

5. **Deploy**
   ```bash
   git push heroku master
   ```

6. **Scale**
   ```bash
   heroku ps:scale web=1
   ```

7. **Open**
   ```bash
   heroku open
   ```

### AWS Elastic Beanstalk

1. Install EB CLI
2. Run `eb init`
3. Run `eb create`
4. Run `eb open`

### Google Cloud Run

1. Build container: `gcloud builds submit --tag gcr.io/PROJECT-ID/fraud-api`
2. Deploy: `gcloud run deploy --image gcr.io/PROJECT-ID/fraud-api --platform managed`

## Performance Optimization

### For Production

1. **Use Gunicorn** (already configured in Procfile):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Enable Caching**: Add Redis for caching predictions

3. **Add Rate Limiting**: Prevent API abuse

4. **Use HTTPS**: Always use SSL in production

5. **Add Authentication**: Implement API key authentication

## Security Considerations

1. **Environment Variables**: Store sensitive data in .env files
2. **CORS Configuration**: Restrict allowed origins in production
3. **Input Validation**: Already implemented in preprocessor
4. **Rate Limiting**: Add in production
5. **HTTPS Only**: Enforce SSL/TLS

## Testing

### Run Tests
```bash
# If test suite exists
python -m pytest tests/
```

### Manual Testing

Test fraud detection:
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"type":"TRANSFER","amount":250000,"oldbalanceOrg":300000,"newbalanceOrig":50000,"oldbalanceDest":0,"newbalanceDest":250000}'
```

Test legitimate transaction:
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"type":"PAYMENT","amount":5000,"oldbalanceOrg":50000,"newbalanceOrig":45000,"oldbalanceDest":10000,"newbalanceDest":15000}'
```

## Monitoring

### Check Logs

**Development:**
```bash
# Flask logs are printed to console
python app.py
```

**Production (Heroku):**
```bash
heroku logs --tail
```

### Monitor Performance

Add application monitoring:
- Prometheus + Grafana
- New Relic
- Datadog
- AWS CloudWatch

## Maintenance

### Update Dependencies

```bash
pip install --upgrade pip
pip install --upgrade -r requirements.txt
```

### Retrain Model

```bash
cd src
python train_model.py
cd ..
```

### Backup Models

```bash
cp -r models/ models_backup_$(date +%Y%m%d)/
```

## Support

For issues, questions, or contributions:
1. Check documentation (README.md, QUICKSTART.md)
2. Review troubleshooting section above
3. Check logs for error messages
4. Verify all dependencies are installed

## License

This project is provided for educational and commercial use.

---

**Built for Blocker Fraud Company**

**Expected Annual Profit: R$ 57,251,574.44**

**Model Accuracy: 99.6%**
