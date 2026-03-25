"""
Model Training Script
Generates synthetic data and trains XGBoost fraud detection model
"""

import numpy as np
import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split, cross_validate
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (balanced_accuracy_score, precision_score, recall_score,
                            f1_score, cohen_kappa_score, classification_report)
from xgboost import XGBClassifier
import warnings
warnings.filterwarnings('ignore')

from preprocessor import TransactionPreprocessor


def generate_synthetic_data(n_samples=10000, fraud_ratio=0.1):
    """
    Generate synthetic transaction data for training

    Args:
        n_samples: Number of samples to generate
        fraud_ratio: Ratio of fraudulent transactions

    Returns:
        DataFrame with synthetic transaction data
    """
    print(f"Generating {n_samples} synthetic transactions...")

    np.random.seed(42)

    # Transaction types
    types = ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN']

    # Generate legitimate transactions
    n_legit = int(n_samples * (1 - fraud_ratio))
    n_fraud = n_samples - n_legit

    data = []

    # Legitimate transactions
    for _ in range(n_legit):
        trans_type = np.random.choice(types, p=[0.3, 0.2, 0.2, 0.2, 0.1])
        amount = np.random.lognormal(8, 2)  # Log-normal distribution for amounts
        old_balance_org = amount + np.random.lognormal(10, 1.5)
        new_balance_orig = old_balance_org - amount
        old_balance_dest = np.random.lognormal(10, 1.5)
        new_balance_dest = old_balance_dest + amount

        data.append({
            'type': trans_type,
            'amount': amount,
            'oldbalanceOrg': old_balance_org,
            'newbalanceOrig': new_balance_orig,
            'oldbalanceDest': old_balance_dest,
            'newbalanceDest': new_balance_dest,
            'isFraud': 0
        })

    # Fraudulent transactions (typically TRANSFER or CASH_OUT with balance anomalies)
    for _ in range(n_fraud):
        trans_type = np.random.choice(['TRANSFER', 'CASH_OUT'], p=[0.6, 0.4])
        amount = np.random.lognormal(10, 2)  # Higher amounts for fraud

        # Fraud patterns:
        # 1. Balance doesn't change correctly (balance error)
        # 2. Account empties completely
        # 3. Destination account has zero balance initially

        fraud_pattern = np.random.choice(['balance_error', 'empty_account', 'zero_dest'])

        if fraud_pattern == 'balance_error':
            old_balance_org = amount + np.random.lognormal(10, 1.5)
            new_balance_orig = old_balance_org - amount + np.random.uniform(-amount*0.5, amount*0.5)
            old_balance_dest = np.random.lognormal(8, 1.5)
            new_balance_dest = old_balance_dest + amount + np.random.uniform(-amount*0.5, amount*0.5)

        elif fraud_pattern == 'empty_account':
            old_balance_org = amount
            new_balance_orig = 0  # Account emptied
            old_balance_dest = np.random.lognormal(8, 1.5)
            new_balance_dest = old_balance_dest + amount

        else:  # zero_dest
            old_balance_org = amount + np.random.lognormal(10, 1.5)
            new_balance_orig = old_balance_org - amount
            old_balance_dest = 0  # Suspicious zero balance
            new_balance_dest = amount

        data.append({
            'type': trans_type,
            'amount': amount,
            'oldbalanceOrg': old_balance_org,
            'newbalanceOrig': new_balance_orig,
            'oldbalanceDest': old_balance_dest,
            'newbalanceDest': new_balance_dest,
            'isFraud': 1
        })

    df = pd.DataFrame(data)
    print(f"Generated {len(df)} transactions ({n_fraud} fraudulent, {n_legit} legitimate)")

    return df


def engineer_features(df, preprocessor):
    """
    Engineer features for all transactions

    Args:
        df: DataFrame with transaction data
        preprocessor: TransactionPreprocessor instance

    Returns:
        DataFrame with engineered features
    """
    print("Engineering features...")

    features_list = []

    for _, row in df.iterrows():
        transaction = row.to_dict()
        features = preprocessor.create_features(transaction)
        features_list.append(features)

    features_df = pd.DataFrame(features_list)

    # Select feature columns for model
    feature_columns = [
        'type_encoded', 'amount', 'oldbalanceOrg', 'newbalanceOrig',
        'oldbalanceDest', 'newbalanceDest', 'errorBalanceOrig', 'errorBalanceDest',
        'balanceChangeOrig', 'balanceChangeDest', 'amountToOldBalanceOrig',
        'amountToNewBalanceOrig', 'origBalanceZero', 'destBalanceZero'
    ]

    X = features_df[feature_columns]
    y = df['isFraud']

    return X, y, feature_columns


def train_model(X_train, y_train, X_test, y_test):
    """
    Train XGBoost model

    Args:
        X_train: Training features
        y_train: Training labels
        X_test: Test features
        y_test: Test labels

    Returns:
        Trained model
    """
    print("Training XGBoost model...")

    # XGBoost classifier with optimized parameters
    model = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        eval_metric='logloss'
    )

    # Cross-validation
    print("Performing cross-validation...")
    cv_results = cross_validate(
        model, X_train, y_train,
        cv=5,
        scoring=['balanced_accuracy', 'precision', 'recall', 'f1'],
        return_train_score=False
    )

    print("\nCross-Validation Results (5-fold):")
    print(f"Balanced Accuracy: {cv_results['test_balanced_accuracy'].mean():.3f} ± {cv_results['test_balanced_accuracy'].std():.3f}")
    print(f"Precision: {cv_results['test_precision'].mean():.3f} ± {cv_results['test_precision'].std():.3f}")
    print(f"Recall: {cv_results['test_recall'].mean():.3f} ± {cv_results['test_recall'].std():.3f}")
    print(f"F1 Score: {cv_results['test_f1'].mean():.3f} ± {cv_results['test_f1'].std():.3f}")

    # Train on full training set
    model.fit(X_train, y_train)

    # Evaluate on test set
    y_pred = model.predict(X_test)

    print("\nTest Set Performance:")
    print(f"Balanced Accuracy: {balanced_accuracy_score(y_test, y_pred):.3f}")
    print(f"Precision: {precision_score(y_test, y_pred):.3f}")
    print(f"Recall: {recall_score(y_test, y_pred):.3f}")
    print(f"F1 Score: {f1_score(y_test, y_pred):.3f}")
    print(f"Kappa: {cohen_kappa_score(y_test, y_pred):.3f}")

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))

    return model


def save_model_artifacts(model, scaler, label_encoder, feature_names, model_dir='models'):
    """
    Save all model artifacts

    Args:
        model: Trained model
        scaler: Fitted scaler
        label_encoder: Fitted label encoder
        feature_names: List of feature names
        model_dir: Directory to save models
    """
    # Create models directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)

    print(f"\nSaving model artifacts to '{model_dir}/'...")

    # Save model
    with open(os.path.join(model_dir, 'xgboost_fraud_model.pkl'), 'wb') as f:
        pickle.dump(model, f)

    # Save scaler
    with open(os.path.join(model_dir, 'scaler.pkl'), 'wb') as f:
        pickle.dump(scaler, f)

    # Save label encoder
    with open(os.path.join(model_dir, 'label_encoder.pkl'), 'wb') as f:
        pickle.dump(label_encoder, f)

    # Save feature names
    with open(os.path.join(model_dir, 'feature_names.pkl'), 'wb') as f:
        pickle.dump(feature_names, f)

    print("Model artifacts saved successfully!")


def main():
    """Main training pipeline"""
    print("=" * 60)
    print("FRAUD DETECTION MODEL TRAINING")
    print("=" * 60)

    # Generate synthetic data
    df = generate_synthetic_data(n_samples=10000, fraud_ratio=0.13)

    # Initialize label encoder
    label_encoder = LabelEncoder()
    label_encoder.fit(['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN'])

    # Initialize preprocessor
    preprocessor = TransactionPreprocessor(label_encoder=label_encoder)

    # Engineer features
    X, y, feature_names = engineer_features(df, preprocessor)

    print(f"\nDataset shape: {X.shape}")
    print(f"Features: {feature_names}")

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train model
    model = train_model(X_train_scaled, y_train, X_test_scaled, y_test)

    # Save artifacts
    save_model_artifacts(model, scaler, label_encoder, feature_names)

    print("\n" + "=" * 60)
    print("TRAINING COMPLETE!")
    print("=" * 60)
    print("\nYou can now run the API with: python app.py")


if __name__ == '__main__':
    main()
