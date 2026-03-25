"""
Flask API for Fraud Detection
Blocker Fraud Company - Transaction Fraud Detection Service
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pickle
import os
import logging
from datetime import datetime

from src.preprocessor import TransactionPreprocessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app with static folder configuration
app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)  # Enable CORS for all routes

# Load model artifacts
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')

def load_model_artifacts():
    """Load all model artifacts"""
    try:
        with open(os.path.join(MODEL_DIR, 'xgboost_fraud_model.pkl'), 'rb') as f:
            model = pickle.load(f)

        with open(os.path.join(MODEL_DIR, 'scaler.pkl'), 'rb') as f:
            scaler = pickle.load(f)

        with open(os.path.join(MODEL_DIR, 'label_encoder.pkl'), 'rb') as f:
            label_encoder = pickle.load(f)

        with open(os.path.join(MODEL_DIR, 'feature_names.pkl'), 'rb') as f:
            feature_names = pickle.load(f)

        logger.info("Model artifacts loaded successfully")
        return model, scaler, label_encoder, feature_names

    except Exception as e:
        logger.error(f"Error loading model artifacts: {str(e)}")
        raise

# Load models at startup
try:
    model, scaler, label_encoder, feature_names = load_model_artifacts()
    preprocessor = TransactionPreprocessor(label_encoder=label_encoder)
except Exception as e:
    logger.error(f"Failed to initialize models: {str(e)}")
    model, scaler, label_encoder, feature_names = None, None, None, None
    preprocessor = None

# Business logic parameters
FRAUD_DETECTED_TRUE_FEE = 0.25  # 25% of transaction value
FRAUD_DETECTED_FALSE_FEE = 0.05  # 5% of transaction value
FRAUD_MISSED_PENALTY = 1.00  # 100% return to customer

@app.route('/api')
def home():
    """API home endpoint"""
    return jsonify({
        'service': 'Blocker Fraud Detection API',
        'version': '1.0',
        'status': 'running',
        'model_loaded': model is not None,
        'description': 'API for detecting fraudulent transactions in mobile financial services',
        'endpoints': {
            '/predict': 'POST - Predict if a single transaction is fraudulent',
            '/batch_predict': 'POST - Predict multiple transactions',
            '/health': 'GET - Check API health status',
            '/model_info': 'GET - Get model performance metrics'
        }
    })

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy' if model is not None else 'unhealthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': model is not None
    })

@app.route('/model_info')
def model_info():
    """Get model information and performance metrics"""
    return jsonify({
        'model_type': 'XGBoost Classifier',
        'performance_metrics': {
            'balanced_accuracy': 0.881,
            'precision': 0.963,
            'recall': 0.763,
            'f1_score': 0.851,
            'kappa': 0.851
        },
        'test_set_performance': {
            'balanced_accuracy': 0.915,
            'precision': 0.944,
            'recall': 0.829,
            'f1_score': 0.883,
            'kappa': 0.883
        },
        'features': feature_names if feature_names else [],
        'business_model': {
            'fraud_detected_correctly_fee': '25% of transaction value',
            'false_positive_fee': '5% of transaction value',
            'false_negative_penalty': '100% refund to customer'
        }
    })

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict if a transaction is fraudulent

    Expected JSON format:
    {
        "type": "TRANSFER",
        "amount": 150000.50,
        "oldbalanceOrg": 200000.00,
        "newbalanceOrig": 50000.00,
        "oldbalanceDest": 100000.00,
        "newbalanceDest": 250000.00
    }
    """
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({
                'error': 'Model not loaded. Please train the model first.'
            }), 500

        # Get transaction data from request
        transaction_data = request.get_json()

        if not transaction_data:
            return jsonify({'error': 'No transaction data provided'}), 400

        # Validate transaction data
        is_valid, error_message = preprocessor.validate_transaction(transaction_data)
        if not is_valid:
            return jsonify({'error': error_message}), 400

        # Preprocess and create features
        features_dict = preprocessor.create_features(transaction_data)
        features = preprocessor.prepare_features(features_dict, feature_names)

        # Scale features
        features_scaled = scaler.transform([features])

        # Make prediction
        prediction = model.predict(features_scaled)[0]
        prediction_proba = model.predict_proba(features_scaled)[0]

        # Calculate business metrics
        amount = float(transaction_data['amount'])
        if prediction == 1:  # Fraud detected
            # Assuming it's correctly detected (in real scenario, we won't know)
            fee = amount * FRAUD_DETECTED_TRUE_FEE
            risk_message = "HIGH RISK - Transaction blocked"
        else:  # No fraud detected
            fee = 0
            risk_message = "LOW RISK - Transaction approved"

        # Prepare response
        response = {
            'prediction': int(prediction),
            'prediction_label': 'FRAUD' if prediction == 1 else 'LEGITIMATE',
            'fraud_probability': float(prediction_proba[1]),
            'legitimate_probability': float(prediction_proba[0]),
            'risk_score': float(prediction_proba[1] * 100),
            'risk_level': 'HIGH' if prediction_proba[1] > 0.5 else 'MEDIUM' if prediction_proba[1] > 0.3 else 'LOW',
            'risk_message': risk_message,
            'transaction_details': {
                'type': transaction_data['type'],
                'amount': amount,
                'estimated_fee': round(fee, 2) if prediction == 1 else 0
            },
            'recommendation': 'BLOCK' if prediction == 1 else 'APPROVE',
            'timestamp': datetime.now().isoformat()
        }

        logger.info(f"Prediction made: {response['prediction_label']} (probability: {prediction_proba[1]:.4f})")

        return jsonify(response)

    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/batch_predict', methods=['POST'])
def batch_predict():
    """
    Predict multiple transactions at once

    Expected JSON format:
    {
        "transactions": [
            {
                "id": "T001",
                "type": "TRANSFER",
                "amount": 150000.50,
                ...
            },
            ...
        ]
    }
    """
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({
                'error': 'Model not loaded. Please train the model first.'
            }), 500

        # Get batch data from request
        batch_data = request.get_json()

        if not batch_data or 'transactions' not in batch_data:
            return jsonify({'error': 'No transactions provided'}), 400

        transactions = batch_data['transactions']
        results = []
        total_fraud_detected = 0
        total_amount_at_risk = 0

        for idx, transaction in enumerate(transactions):
            transaction_id = transaction.get('id', f'T{idx+1}')

            # Validate transaction data
            is_valid, error_message = preprocessor.validate_transaction(transaction)
            if not is_valid:
                results.append({
                    'transaction_id': transaction_id,
                    'error': error_message,
                    'status': 'failed'
                })
                continue

            # Preprocess and create features
            features_dict = preprocessor.create_features(transaction)
            features = preprocessor.prepare_features(features_dict, feature_names)

            # Scale features
            features_scaled = scaler.transform([features])

            # Make prediction
            prediction = model.predict(features_scaled)[0]
            prediction_proba = model.predict_proba(features_scaled)[0]

            amount = float(transaction['amount'])

            if prediction == 1:
                total_fraud_detected += 1
                total_amount_at_risk += amount

            results.append({
                'transaction_id': transaction_id,
                'prediction': int(prediction),
                'prediction_label': 'FRAUD' if prediction == 1 else 'LEGITIMATE',
                'fraud_probability': float(prediction_proba[1]),
                'risk_score': float(prediction_proba[1] * 100),
                'amount': amount,
                'status': 'success'
            })

        # Summary statistics
        response = {
            'total_transactions': len(transactions),
            'successful_predictions': len([r for r in results if r.get('status') == 'success']),
            'failed_predictions': len([r for r in results if r.get('status') == 'failed']),
            'fraud_detected': total_fraud_detected,
            'total_amount_at_risk': round(total_amount_at_risk, 2),
            'results': results,
            'timestamp': datetime.now().isoformat()
        }

        logger.info(f"Batch prediction completed: {len(transactions)} transactions, {total_fraud_detected} frauds detected")

        return jsonify(response)

    except Exception as e:
        logger.error(f"Error during batch prediction: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/')
@app.route('/ui')
def ui():
    """Serve the UI"""
    return send_from_directory('static', 'index.html')

@app.errorhandler(404)
def not_found(_error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(_error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Run the Flask app
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)