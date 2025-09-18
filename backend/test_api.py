#!/usr/bin/env python3
"""
Unit tests for Smart Career Guide Backend API
"""

import unittest
import json
import sys
import os
from unittest.mock import patch, MagicMock
import tempfile

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the Flask app
from app import app, validate_email, validate_password, validate_gpa, validate_personality_trait

class TestValidationFunctions(unittest.TestCase):
    """Test validation utility functions"""
    
    def test_validate_email(self):
        """Test email validation"""
        # Valid emails
        self.assertTrue(validate_email("test@example.com"))
        self.assertTrue(validate_email("user.name@domain.co.uk"))
        self.assertTrue(validate_email("student123@university.edu"))
        
        # Invalid emails
        self.assertFalse(validate_email("invalid-email"))
        self.assertFalse(validate_email("@domain.com"))
        self.assertFalse(validate_email("user@"))
        self.assertFalse(validate_email(""))
        self.assertFalse(validate_email(None))
    
    def test_validate_password(self):
        """Test password validation"""
        # Valid passwords
        valid, msg = validate_password("Password123")
        self.assertTrue(valid)
        
        valid, msg = validate_password("MySecure1Pass")
        self.assertTrue(valid)
        
        # Invalid passwords
        valid, msg = validate_password("short1")
        self.assertFalse(valid)
        self.assertIn("8 characters", msg)
        
        valid, msg = validate_password("NoNumbers")
        self.assertFalse(valid)
        self.assertIn("number", msg)
        
        valid, msg = validate_password("12345678")
        self.assertFalse(valid)
        self.assertIn("letter", msg)
    
    def test_validate_gpa(self):
        """Test GPA validation"""
        # Valid GPAs
        self.assertTrue(validate_gpa(3.5))
        self.assertTrue(validate_gpa(4.0))
        self.assertTrue(validate_gpa(0.0))
        self.assertTrue(validate_gpa("3.2"))
        
        # Invalid GPAs
        self.assertFalse(validate_gpa(4.5))
        self.assertFalse(validate_gpa(-1.0))
        self.assertFalse(validate_gpa("invalid"))
        self.assertFalse(validate_gpa(None))
    
    def test_validate_personality_trait(self):
        """Test personality trait validation"""
        # Valid traits
        self.assertTrue(validate_personality_trait(0.5))
        self.assertTrue(validate_personality_trait(0.0))
        self.assertTrue(validate_personality_trait(1.0))
        self.assertTrue(validate_personality_trait("0.7"))
        
        # Invalid traits
        self.assertFalse(validate_personality_trait(1.5))
        self.assertFalse(validate_personality_trait(-0.1))
        self.assertFalse(validate_personality_trait("invalid"))
        self.assertFalse(validate_personality_trait(None))


class TestAPIEndpoints(unittest.TestCase):
    """Test API endpoints"""
    
    def setUp(self):
        """Set up test client"""
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.config['JWT_SECRET_KEY'] = 'test-jwt-secret'
        self.client = app.test_client()
        self.ctx = app.app_context()
        self.ctx.push()
    
    def tearDown(self):
        """Clean up after tests"""
        self.ctx.pop()
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('timestamp', data)
        self.assertIn('model_loaded', data)
        self.assertEqual(data['status'], 'healthy')
    
    @patch('app.get_db_connection')
    def test_register_endpoint_validation(self, mock_db):
        """Test registration endpoint validation"""
        # Test missing data
        response = self.client.post('/api/register')
        self.assertEqual(response.status_code, 400)
        
        # Test invalid email
        invalid_data = {
            'name': 'Test User',
            'email': 'invalid-email',
            'password': 'Password123',
            'gpa': 3.5,
            'major': 'Computer Science',
            'graduation_year': 2024,
            'skills': [{'name': 'Python', 'level': 'Intermediate'}],
            'interests': [{'name': 'Technology', 'level': 'High'}],
            'personality': {
                'openness': 0.7,
                'conscientiousness': 0.8,
                'extraversion': 0.6,
                'agreeableness': 0.7,
                'neuroticism': 0.3
            }
        }
        
        response = self.client.post('/api/register',
                                  data=json.dumps(invalid_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)
        
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertIn('email', data['error'].lower())
    
    @patch('app.get_db_connection')
    def test_register_endpoint_success(self, mock_db):
        """Test successful registration"""
        # Mock database connection
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 1
        mock_cursor.fetchone.return_value = None  # No existing user
        mock_conn.cursor.return_value = mock_cursor
        mock_db.return_value = mock_conn
        
        valid_data = {
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'Password123',
            'gpa': 3.5,
            'major': 'Computer Science',
            'graduation_year': 2024,
            'skills': [{'name': 'Python', 'level': 'Intermediate'}],
            'interests': [{'name': 'Technology', 'level': 'High'}],
            'personality': {
                'openness': 0.7,
                'conscientiousness': 0.8,
                'extraversion': 0.6,
                'agreeableness': 0.7,
                'neuroticism': 0.3
            }
        }
        
        response = self.client.post('/api/register',
                                  data=json.dumps(valid_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertIn('message', data)
        self.assertIn('student_id', data)
        self.assertIn('token', data)
    
    @patch('app.get_db_connection')
    def test_login_endpoint_validation(self, mock_db):
        """Test login endpoint validation"""
        # Test missing data
        response = self.client.post('/api/login')
        self.assertEqual(response.status_code, 400)
        
        # Test invalid email format
        invalid_data = {
            'email': 'invalid-email',
            'password': 'password'
        }
        
        response = self.client.post('/api/login',
                                  data=json.dumps(invalid_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    @patch('app.get_db_connection')
    @patch('app.bcrypt.checkpw')
    def test_login_endpoint_success(self, mock_bcrypt, mock_db):
        """Test successful login"""
        # Mock database connection
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.side_effect = [
            {  # User data
                'id': 1,
                'name': 'Test User',
                'email': 'test@example.com',
                'password': 'hashed_password',
                'gpa': 3.5,
                'major': 'Computer Science',
                'graduation_year': 2024
            },
            [],  # Skills
            [],  # Interests
            {  # Personality
                'openness': 0.7,
                'conscientiousness': 0.8,
                'extraversion': 0.6,
                'agreeableness': 0.7,
                'neuroticism': 0.3
            }
        ]
        mock_cursor.fetchall.side_effect = [[], []]  # Skills and interests
        mock_conn.cursor.return_value = mock_cursor
        mock_db.return_value = mock_conn
        mock_bcrypt.return_value = True  # Password matches
        
        login_data = {
            'email': 'test@example.com',
            'password': 'Password123'
        }
        
        response = self.client.post('/api/login',
                                  data=json.dumps(login_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('user', data)
        self.assertIn('token', data)
        self.assertIn('message', data)
    
    def test_statistics_endpoint(self):
        """Test statistics endpoint"""
        with patch('app.get_db_connection') as mock_db:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            mock_cursor.fetchone.side_effect = [
                {'user_count': 10},
                {'prediction_count': 25}
            ]
            mock_cursor.fetchall.side_effect = [
                [('Software Developer', 5), ('Data Scientist', 3)],  # Popular careers
                [('Computer Science', 4), ('Engineering', 3)]  # Major distribution
            ]
            mock_conn.cursor.return_value = mock_cursor
            mock_db.return_value = mock_conn
            
            response = self.client.get('/api/statistics')
            self.assertEqual(response.status_code, 200)
            
            data = json.loads(response.data)
            self.assertIn('user_count', data)
            self.assertIn('prediction_count', data)
            self.assertIn('popular_careers', data)
            self.assertIn('major_distribution', data)
            self.assertIn('model_status', data)


class TestMLModelIntegration(unittest.TestCase):
    """Test ML model integration"""
    
    def setUp(self):
        """Set up test environment"""
        app.config['TESTING'] = True
        self.client = app.test_client()
        self.ctx = app.app_context()
        self.ctx.push()
    
    def tearDown(self):
        """Clean up after tests"""
        self.ctx.pop()
    
    @patch('app.model_loaded', True)
    @patch('app.get_db_connection')
    @patch('app.model')
    @patch('app.scaler')
    @patch('app.label_encoder')
    def test_career_prediction_endpoint(self, mock_label_encoder, mock_scaler, mock_model, mock_db):
        """Test career prediction endpoint"""
        # Mock database connection
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.side_effect = [
            {  # Student data
                'gpa': 3.5,
                'major': 'Computer Science',
                'graduation_year': 2024
            },
            {  # Personality data
                'openness': 0.7,
                'conscientiousness': 0.8,
                'extraversion': 0.6,
                'agreeableness': 0.7,
                'neuroticism': 0.3
            }
        ]
        mock_cursor.fetchall.side_effect = [[], []]  # Skills and interests
        mock_conn.cursor.return_value = mock_cursor
        mock_db.return_value = mock_conn
        
        # Mock ML model
        mock_scaler.transform.return_value = [[0.5, 0.7, 0.8, 0.6, 0.7, 0.3, 0, 2024]]
        mock_model.predict_proba.return_value = [[0.1, 0.8, 0.1]]
        mock_model.predict.return_value = [1]
        mock_label_encoder.inverse_transform.return_value = ['Software Developer']
        
        # Create a mock token
        with patch('app.verify_token') as mock_verify:
            mock_verify.return_value = 1  # User ID
            
            headers = {'Authorization': 'Bearer mock_token'}
            response = self.client.get('/api/predict-career/1', headers=headers)
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            self.assertIn('primary_suggestion', data)
            self.assertIn('alternative_suggestions', data)


if __name__ == '__main__':
    # Create a test suite
    test_suite = unittest.TestSuite()

    # Add test classes using TestLoader
    loader = unittest.TestLoader()
    test_suite.addTests(loader.loadTestsFromTestCase(TestValidationFunctions))
    test_suite.addTests(loader.loadTestsFromTestCase(TestAPIEndpoints))
    test_suite.addTests(loader.loadTestsFromTestCase(TestMLModelIntegration))

    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
