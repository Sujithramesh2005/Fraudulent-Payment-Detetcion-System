"""
Transaction Preprocessor Module
Handles data validation, feature engineering, and preprocessing
"""

import numpy as np
from typing import Dict, Tuple, List


class TransactionPreprocessor:
    """Preprocessor for transaction data"""

    VALID_TRANSACTION_TYPES = ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN']

    def __init__(self, label_encoder=None):
        """
        Initialize the preprocessor

        Args:
            label_encoder: Fitted label encoder for transaction types
        """
        self.label_encoder = label_encoder

    def validate_transaction(self, transaction: Dict) -> Tuple[bool, str]:
        """
        Validate transaction data

        Args:
            transaction: Dictionary containing transaction data

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check required fields
        required_fields = ['type', 'amount', 'oldbalanceOrg', 'newbalanceOrig',
                          'oldbalanceDest', 'newbalanceDest']

        for field in required_fields:
            if field not in transaction:
                return False, f"Missing required field: {field}"

        # Validate transaction type
        if transaction['type'] not in self.VALID_TRANSACTION_TYPES:
            return False, f"Invalid transaction type. Must be one of: {', '.join(self.VALID_TRANSACTION_TYPES)}"

        # Validate numeric fields
        numeric_fields = ['amount', 'oldbalanceOrg', 'newbalanceOrig',
                         'oldbalanceDest', 'newbalanceDest']

        for field in numeric_fields:
            try:
                value = float(transaction[field])
                if value < 0:
                    return False, f"Field {field} cannot be negative"
            except (ValueError, TypeError):
                return False, f"Field {field} must be a valid number"

        return True, ""

    def create_features(self, transaction: Dict) -> Dict:
        """
        Create engineered features from transaction data

        Args:
            transaction: Dictionary containing transaction data

        Returns:
            Dictionary with all features
        """
        features = {}

        # Original features
        features['type'] = transaction['type']
        features['amount'] = float(transaction['amount'])
        features['oldbalanceOrg'] = float(transaction['oldbalanceOrg'])
        features['newbalanceOrig'] = float(transaction['newbalanceOrig'])
        features['oldbalanceDest'] = float(transaction['oldbalanceDest'])
        features['newbalanceDest'] = float(transaction['newbalanceDest'])

        # Engineered features

        # 1. Balance errors (actual vs expected balance)
        features['errorBalanceOrig'] = (
            features['newbalanceOrig'] + features['amount'] - features['oldbalanceOrg']
        )
        features['errorBalanceDest'] = (
            features['oldbalanceDest'] + features['amount'] - features['newbalanceDest']
        )

        # 2. Balance changes
        features['balanceChangeOrig'] = features['newbalanceOrig'] - features['oldbalanceOrg']
        features['balanceChangeDest'] = features['newbalanceDest'] - features['oldbalanceDest']

        # 3. Amount ratios
        if features['oldbalanceOrg'] > 0:
            features['amountToOldBalanceOrig'] = features['amount'] / features['oldbalanceOrg']
        else:
            features['amountToOldBalanceOrig'] = 0

        if features['newbalanceOrig'] > 0:
            features['amountToNewBalanceOrig'] = features['amount'] / features['newbalanceOrig']
        else:
            features['amountToNewBalanceOrig'] = 0

        # 4. Zero balance indicators
        features['origBalanceZero'] = 1 if features['oldbalanceOrg'] == 0 else 0
        features['destBalanceZero'] = 1 if features['oldbalanceDest'] == 0 else 0

        # Encode transaction type
        if self.label_encoder is not None:
            features['type_encoded'] = self.label_encoder.transform([features['type']])[0]
        else:
            # Fallback encoding
            type_mapping = {
                'PAYMENT': 0,
                'TRANSFER': 1,
                'CASH_OUT': 2,
                'DEBIT': 3,
                'CASH_IN': 4
            }
            features['type_encoded'] = type_mapping.get(features['type'], 0)

        return features

    def prepare_features(self, features: Dict, feature_names: List[str]) -> np.ndarray:
        """
        Prepare features in the correct order for the model

        Args:
            features: Dictionary of features
            feature_names: List of feature names in the correct order

        Returns:
            Numpy array of features
        """
        return np.array([features.get(name, 0) for name in feature_names])
