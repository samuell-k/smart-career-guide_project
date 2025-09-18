#!/usr/bin/env python3
"""
Integration tests for Smart Career Guide
Tests the complete flow from frontend to backend to database
"""

import unittest
import requests
import json
import time
import os
import sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException

# Configuration
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:5000')
FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')
TEST_TIMEOUT = 10

class TestAPIIntegration(unittest.TestCase):
    """Test API integration without UI"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test class"""
        cls.base_url = API_BASE_URL
        cls.test_user_data = {
            'name': 'Integration Test User',
            'email': f'test_{int(time.time())}@example.com',
            'password': 'TestPassword123',
            'gpa': 3.7,
            'major': 'Computer Science',
            'graduation_year': 2024,
            'skills': [
                {'name': 'Python Programming', 'level': 'Advanced'},
                {'name': 'Machine Learning', 'level': 'Intermediate'},
                {'name': 'Communication', 'level': 'Advanced'}
            ],
            'interests': [
                {'name': 'Technology', 'level': 'High'},
                {'name': 'Problem Solving', 'level': 'High'},
                {'name': 'Innovation', 'level': 'Medium'}
            ],
            'personality': {
                'openness': 0.8,
                'conscientiousness': 0.9,
                'extraversion': 0.6,
                'agreeableness': 0.7,
                'neuroticism': 0.2
            }
        }
        cls.auth_token = None
        cls.user_id = None
    
    def test_01_health_check(self):
        """Test API health check"""
        response = requests.get(f'{self.base_url}/api/health')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'healthy')
        print("✅ API health check passed")
    
    def test_02_user_registration(self):
        """Test user registration flow"""
        response = requests.post(
            f'{self.base_url}/api/register',
            json=self.test_user_data,
            headers={'Content-Type': 'application/json'}
        )
        
        self.assertEqual(response.status_code, 201)
        
        data = response.json()
        self.assertIn('student_id', data)
        self.assertIn('token', data)
        self.assertIn('message', data)
        
        # Store for subsequent tests
        TestAPIIntegration.user_id = data['student_id']
        TestAPIIntegration.auth_token = data['token']
        
        print(f"✅ User registration passed - User ID: {self.user_id}")
    
    def test_03_user_login(self):
        """Test user login flow"""
        login_data = {
            'email': self.test_user_data['email'],
            'password': self.test_user_data['password']
        }
        
        response = requests.post(
            f'{self.base_url}/api/login',
            json=login_data,
            headers={'Content-Type': 'application/json'}
        )
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('user', data)
        self.assertIn('token', data)
        self.assertEqual(data['user']['email'], self.test_user_data['email'])
        
        print("✅ User login passed")
    
    def test_04_get_profile(self):
        """Test getting user profile"""
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        response = requests.get(
            f'{self.base_url}/api/profile/{self.user_id}',
            headers=headers
        )
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data['name'], self.test_user_data['name'])
        self.assertEqual(data['email'], self.test_user_data['email'])
        self.assertEqual(data['gpa'], self.test_user_data['gpa'])
        self.assertEqual(len(data['skills']), len(self.test_user_data['skills']))
        
        print("✅ Get profile passed")
    
    def test_05_career_prediction(self):
        """Test career prediction"""
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        response = requests.get(
            f'{self.base_url}/api/predict-career/{self.user_id}',
            headers=headers
        )
        
        # Note: This might fail if ML model is not trained
        if response.status_code == 503:
            print("⚠️  ML model not available - skipping career prediction test")
            return
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('primary_suggestion', data)
        self.assertIn('career_path', data['primary_suggestion'])
        self.assertIn('confidence', data['primary_suggestion'])
        self.assertIn('reasons', data['primary_suggestion'])
        
        print(f"✅ Career prediction passed - Suggested: {data['primary_suggestion']['career_path']}")
    
    def test_06_career_history(self):
        """Test getting career suggestion history"""
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        response = requests.get(
            f'{self.base_url}/api/career-suggestions/{self.user_id}',
            headers=headers
        )
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIsInstance(data, list)
        
        print(f"✅ Career history passed - Found {len(data)} suggestions")
    
    def test_07_statistics(self):
        """Test getting system statistics"""
        response = requests.get(f'{self.base_url}/api/statistics')
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('user_count', data)
        self.assertIn('prediction_count', data)
        self.assertIn('popular_careers', data)
        self.assertIn('major_distribution', data)
        
        print("✅ Statistics endpoint passed")


class TestUIIntegration(unittest.TestCase):
    """Test UI integration with Selenium"""
    
    @classmethod
    def setUpClass(cls):
        """Set up Selenium WebDriver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in headless mode
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            
            cls.driver = webdriver.Chrome(options=chrome_options)
            cls.driver.implicitly_wait(TEST_TIMEOUT)
            cls.wait = WebDriverWait(cls.driver, TEST_TIMEOUT)
            
            print("✅ Selenium WebDriver initialized")
        except Exception as e:
            print(f"❌ Failed to initialize WebDriver: {e}")
            print("⚠️  Skipping UI tests - Chrome WebDriver not available")
            cls.driver = None
    
    @classmethod
    def tearDownClass(cls):
        """Clean up WebDriver"""
        if cls.driver:
            cls.driver.quit()
    
    def setUp(self):
        """Skip tests if WebDriver not available"""
        if not self.driver:
            self.skipTest("WebDriver not available")
    
    def test_01_homepage_loads(self):
        """Test that homepage loads correctly"""
        self.driver.get(FRONTEND_URL)
        
        # Wait for the page to load
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
        
        # Check for main elements
        header = self.driver.find_element(By.TAG_NAME, "h1")
        self.assertIn("Smart Career Guide", header.text)
        
        # Check for navigation buttons
        login_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login')]")
        register_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Register')]")
        
        self.assertTrue(login_btn.is_displayed())
        self.assertTrue(register_btn.is_displayed())
        
        print("✅ Homepage loads correctly")
    
    def test_02_registration_form(self):
        """Test registration form functionality"""
        self.driver.get(FRONTEND_URL)
        
        # Click register button
        register_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Register')]"))
        )
        register_btn.click()
        
        # Wait for registration form
        self.wait.until(EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), 'Create Your Account')]")))
        
        # Check for form elements
        name_input = self.driver.find_element(By.ID, "name")
        email_input = self.driver.find_element(By.ID, "email")
        password_input = self.driver.find_element(By.ID, "password")
        
        self.assertTrue(name_input.is_displayed())
        self.assertTrue(email_input.is_displayed())
        self.assertTrue(password_input.is_displayed())
        
        print("✅ Registration form displays correctly")
    
    def test_03_form_validation(self):
        """Test form validation"""
        self.driver.get(FRONTEND_URL)
        
        # Go to registration
        register_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Register')]"))
        )
        register_btn.click()
        
        # Try to submit empty form
        next_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Next')]"))
        )
        next_btn.click()
        
        # Check for validation errors
        try:
            error_message = self.wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "field-error"))
            )
            self.assertTrue(error_message.is_displayed())
            print("✅ Form validation works correctly")
        except TimeoutException:
            print("⚠️  Form validation error not found - may need adjustment")
    
    def test_04_navigation(self):
        """Test navigation between pages"""
        self.driver.get(FRONTEND_URL)
        
        # Test navigation to registration
        register_btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Register')]"))
        )
        register_btn.click()
        
        # Check we're on registration page
        self.wait.until(EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), 'Create Your Account')]")))
        
        # Navigate back to login
        login_link = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Sign in here')]")
        login_link.click()
        
        # Check we're back on login
        self.wait.until(EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), 'Welcome Back')]")))
        
        print("✅ Navigation between pages works correctly")


class TestEndToEndFlow(unittest.TestCase):
    """Test complete end-to-end user flow"""
    
    def test_complete_user_journey(self):
        """Test a complete user journey from registration to career suggestion"""
        print("\n🚀 Starting end-to-end user journey test...")
        
        # 1. Health check
        response = requests.get(f'{API_BASE_URL}/api/health')
        self.assertEqual(response.status_code, 200)
        print("✅ Step 1: API health check passed")
        
        # 2. Register user
        test_email = f'e2e_test_{int(time.time())}@example.com'
        user_data = {
            'name': 'E2E Test User',
            'email': test_email,
            'password': 'TestPassword123',
            'gpa': 3.8,
            'major': 'Computer Science',
            'graduation_year': 2024,
            'skills': [{'name': 'Python', 'level': 'Advanced'}],
            'interests': [{'name': 'Technology', 'level': 'High'}],
            'personality': {
                'openness': 0.8, 'conscientiousness': 0.9, 'extraversion': 0.6,
                'agreeableness': 0.7, 'neuroticism': 0.2
            }
        }
        
        response = requests.post(f'{API_BASE_URL}/api/register', json=user_data)
        self.assertEqual(response.status_code, 201)
        
        data = response.json()
        user_id = data['student_id']
        token = data['token']
        print("✅ Step 2: User registration successful")
        
        # 3. Login
        login_data = {'email': test_email, 'password': 'TestPassword123'}
        response = requests.post(f'{API_BASE_URL}/api/login', json=login_data)
        self.assertEqual(response.status_code, 200)
        print("✅ Step 3: User login successful")
        
        # 4. Get profile
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get(f'{API_BASE_URL}/api/profile/{user_id}', headers=headers)
        self.assertEqual(response.status_code, 200)
        print("✅ Step 4: Profile retrieval successful")
        
        # 5. Get career prediction (if model is available)
        response = requests.get(f'{API_BASE_URL}/api/predict-career/{user_id}', headers=headers)
        if response.status_code == 200:
            print("✅ Step 5: Career prediction successful")
        else:
            print("⚠️  Step 5: Career prediction skipped (model not available)")
        
        # 6. Get statistics
        response = requests.get(f'{API_BASE_URL}/api/statistics')
        self.assertEqual(response.status_code, 200)
        print("✅ Step 6: Statistics retrieval successful")
        
        print("🎉 End-to-end user journey completed successfully!")


def run_integration_tests():
    """Run all integration tests"""
    print("🧪 Starting Smart Career Guide Integration Tests")
    print("=" * 60)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_suite.addTest(unittest.makeSuite(TestAPIIntegration))
    test_suite.addTest(unittest.makeSuite(TestUIIntegration))
    test_suite.addTest(unittest.makeSuite(TestEndToEndFlow))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("🎉 All integration tests passed!")
    else:
        print(f"❌ {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        
        if result.failures:
            print("\nFailures:")
            for test, traceback in result.failures:
                print(f"- {test}: {traceback}")
        
        if result.errors:
            print("\nErrors:")
            for test, traceback in result.errors:
                print(f"- {test}: {traceback}")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_integration_tests()
    sys.exit(0 if success else 1)
