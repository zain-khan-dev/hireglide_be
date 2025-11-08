import hashlib
import hmac
import time
import logging
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
import secrets
import jwt
from cryptography.fernet import Fernet

from config.settings import Settings


class AuthUtils:
    """
    Authentication utilities for API access and session management.
    Handles token generation, validation, and session management for various APIs.
    """
    
    def __init__(self):
        self.settings = Settings()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.secret_key = self.settings.SECRET_KEY.encode() if self.settings.SECRET_KEY else Fernet.generate_key()
        self.cipher_suite = Fernet(self.secret_key) if isinstance(self.secret_key, bytes) else None
    
    def generate_apollo_signature(self, operation_name: str, variables: Dict) -> str:
        """
        Generate Apollo GraphQL signature for API requests.
        
        Args:
            operation_name (str): Name of the GraphQL operation
            variables (Dict): GraphQL variables
            
        Returns:
            str: Generated signature
        """
        try:
            # Create a string from operation name and variables
            data_string = f"{operation_name}{str(variables)}"
            
            # Create HMAC signature using secret key
            signature = hmac.new(
                self.settings.SECRET_KEY.encode() if self.settings.SECRET_KEY else b'default_secret',
                data_string.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return signature
        except Exception as e:
            self.logger.error(f"Error generating Apollo signature: {str(e)}")
            return ""
    
    def create_session_token(self, user_id: str, expiration_hours: int = 24) -> str:
        """
        Create a session token for user authentication.
        
        Args:
            user_id (str): User identifier
            expiration_hours (int): Token expiration in hours
            
        Returns:
            str: JWT token
        """
        try:
            payload = {
                "user_id": user_id,
                "exp": datetime.utcnow() + timedelta(hours=expiration_hours),
                "iat": datetime.utcnow()
            }
            
            token = jwt.encode(
                payload, 
                self.settings.SECRET_KEY, 
                algorithm="HS256"
            )
            
            return token
        except Exception as e:
            self.logger.error(f"Error creating session token: {str(e)}")
            raise
    
    def validate_session_token(self, token: str) -> Optional[Dict]:
        """
        Validate a session token.
        
        Args:
            token (str): JWT token to validate
            
        Returns:
            Optional[Dict]: Token payload if valid, None if invalid
        """
        try:
            payload = jwt.decode(
                token, 
                self.settings.SECRET_KEY, 
                algorithms=["HS256"]
            )
            return payload
        except jwt.ExpiredSignatureError:
            self.logger.warning("Session token has expired")
            return None
        except jwt.InvalidTokenError:
            self.logger.warning("Invalid session token")
            return None
    
    def encrypt_sensitive_data(self, data: str) -> Optional[str]:
        """
        Encrypt sensitive data using Fernet encryption.
        
        Args:
            data (str): Data to encrypt
            
        Returns:
            Optional[str]: Encrypted data or None if encryption fails
        """
        if not self.cipher_suite:
            self.logger.error("Cipher suite not initialized")
            return None
            
        try:
            encrypted_data = self.cipher_suite.encrypt(data.encode())
            return encrypted_data.decode()
        except Exception as e:
            self.logger.error(f"Error encrypting data: {str(e)}")
            return None
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> Optional[str]:
        """
        Decrypt sensitive data using Fernet encryption.
        
        Args:
            encrypted_data (str): Encrypted data to decrypt
            
        Returns:
            Optional[str]: Decrypted data or None if decryption fails
        """
        if not self.cipher_suite:
            self.logger.error("Cipher suite not initialized")
            return None
            
        try:
            decrypted_data = self.cipher_suite.decrypt(encrypted_data.encode())
            return decrypted_data.decode()
        except Exception as e:
            self.logger.error(f"Error decrypting data: {str(e)}")
            return None
    
    def generate_csrf_token(self) -> str:
        """
        Generate a CSRF token for form protection.
        
        Returns:
            str: CSRF token
        """
        return secrets.token_urlsafe(32)
    
    def validate_csrf_token(self, token: str, expected_token: str) -> bool:
        """
        Validate a CSRF token.
        
        Args:
            token (str): Token to validate
            expected_token (str): Expected token value
            
        Returns:
            bool: True if valid, False otherwise
        """
        return secrets.compare_digest(token, expected_token)
    
    def hash_password(self, password: str) -> str:
        """
        Hash a password using PBKDF2.
        
        Args:
            password (str): Password to hash
            
        Returns:
            str: Hashed password
        """
        salt = secrets.token_bytes(32)
        pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 1000)
        return salt + pwdhash
    
    def verify_password(self, password: str, hashed_password: bytes) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            password (str): Password to verify
            hashed_password (bytes): Stored hash
            
        Returns:
            bool: True if password matches, False otherwise
        """
        salt = hashed_password[:32]
        stored_hash = hashed_password[32:]
        pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        return secrets.compare_digest(pwdhash, stored_hash)
    
    def generate_api_key(self) -> str:
        """
        Generate a unique API key.
        
        Returns:
            str: API key
        """
        return secrets.token_urlsafe(32)
    
    def validate_api_key_format(self, api_key: str) -> bool:
        """
        Validate the format of an API key.
        
        Args:
            api_key (str): API key to validate
            
        Returns:
            bool: True if valid format, False otherwise
        """
        # API keys should be URL-safe base64 encoded strings of at least 32 bytes
        import re
        pattern = r'^[A-Za-z0-9\-_]+$'
        return bool(re.match(pattern, api_key)) and len(api_key) >= 43  # 32 bytes base64 encoded is ~43 chars
    
    def create_api_signature(self, method: str, url: str, body: str = "", timestamp: Optional[int] = None) -> str:
        """
        Create an API signature for request authentication.
        
        Args:
            method (str): HTTP method (GET, POST, etc.)
            url (str): Request URL
            body (str): Request body (for POST/PUT requests)
            timestamp (int): Timestamp for the request (defaults to now)
            
        Returns:
            str: API signature
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        # Create a string to sign
        string_to_sign = f"{method.upper()}{url}{body}{timestamp}"
        
        # Create HMAC signature
        signature = hmac.new(
            self.settings.API_SECRET_KEY.encode() if self.settings.API_SECRET_KEY else b'default_secret',
            string_to_sign.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    def validate_api_signature(self, signature: str, method: str, url: str, body: str = "", timestamp: int = None) -> bool:
        """
        Validate an API signature.
        
        Args:
            signature (str): Signature to validate
            method (str): HTTP method
            url (str): Request URL
            body (str): Request body
            timestamp (int): Request timestamp (optional, defaults to now)
            
        Returns:
            bool: True if signature is valid, False otherwise
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        # Check if timestamp is within acceptable range (5 minutes)
        current_time = int(time.time())
        if abs(current_time - timestamp) > 300:  # 5 minutes
            self.logger.warning("API signature timestamp is outside acceptable range")
            return False
        
        expected_signature = self.create_api_signature(method, url, body, timestamp)
        return secrets.compare_digest(signature, expected_signature)
