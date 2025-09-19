import requests
import sys
import json
from datetime import datetime

class PythonTestAPITester:
    def __init__(self, base_url="https://codetest-az.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.user_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, use_admin=False):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        # Use admin token if specified
        token_to_use = self.admin_token if use_admin else self.token
        if token_to_use:
            headers['Authorization'] = f'Bearer {token_to_use}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)

            print(f"   Response Status: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response: {response_data}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_admin_initialization(self):
        """Test admin user creation"""
        print("\n" + "="*50)
        print("TESTING ADMIN INITIALIZATION")
        print("="*50)
        
        success, response = self.run_test(
            "Initialize Admin User",
            "POST",
            "init/admin",
            200
        )
        return success

    def test_user_registration(self):
        """Test user registration"""
        print("\n" + "="*50)
        print("TESTING USER REGISTRATION")
        print("="*50)
        
        user_data = {
            "name": "Test İstifadəçi",
            "email": "test@example.com",
            "password": "test123"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=user_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            if 'user' in response:
                self.user_id = response['user']['id']
            print(f"   ✅ Token obtained: {self.token[:20]}...")
            return True
        return False

    def test_user_login(self):
        """Test user login"""
        print("\n" + "="*50)
        print("TESTING USER LOGIN")
        print("="*50)
        
        login_data = {
            "email": "test@example.com",
            "password": "test123"
        }
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   ✅ Login successful, token: {self.token[:20]}...")
            return True
        return False

    def test_admin_login(self):
        """Test admin login"""
        print("\n" + "="*50)
        print("TESTING ADMIN LOGIN")
        print("="*50)
        
        admin_data = {
            "email": "admin@pythontest.az",
            "password": "admin123"
        }
        
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data=admin_data
        )
        
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            print(f"   ✅ Admin login successful, token: {self.admin_token[:20]}...")
            return True
        return False

    def test_get_current_user(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        return success

    def test_start_test(self):
        """Test starting a test"""
        print("\n" + "="*50)
        print("TESTING TEST SYSTEM")
        print("="*50)
        
        categories = ['python_syntax', 'algorithms', 'oop', 'data_structures']
        
        for category in categories:
            success, response = self.run_test(
                f"Start Test - {category}",
                "GET",
                f"test/start/{category}",
                200
            )
            
            if success and 'questions' in response:
                questions = response['questions']
                print(f"   ✅ {category} test has {len(questions)} questions")
                if len(questions) == 8:
                    print(f"   ✅ Correct number of questions (8)")
                else:
                    print(f"   ⚠️  Expected 8 questions, got {len(questions)}")
                
                # Test submitting this test
                answers = ['A'] * len(questions)  # Submit all A answers
                submit_success, submit_response = self.run_test(
                    f"Submit Test - {category}",
                    "POST",
                    "test/submit",
                    200,
                    data={
                        "category": category,
                        "answers": answers
                    }
                )
                
                if submit_success:
                    print(f"   ✅ Test submission successful")
                    if 'score' in submit_response:
                        print(f"   📊 Score: {submit_response['score']}/{submit_response.get('total', 8)}")
                
            else:
                print(f"   ❌ Failed to start {category} test")
        
        return True

    def test_admin_endpoints(self):
        """Test admin-only endpoints"""
        print("\n" + "="*50)
        print("TESTING ADMIN ENDPOINTS")
        print("="*50)
        
        # Test statistics
        success, response = self.run_test(
            "Admin Statistics",
            "GET",
            "admin/statistics",
            200,
            use_admin=True
        )
        
        if success:
            stats = response
            print(f"   📊 Total Users: {stats.get('total_users', 'N/A')}")
            print(f"   📊 Total Tests: {stats.get('total_tests', 'N/A')}")
            print(f"   📊 Total Questions: {stats.get('total_questions', 'N/A')}")
            
            # Check if we have the expected 40 questions (10 per category)
            total_questions = stats.get('total_questions', 0)
            if total_questions >= 40:
                print(f"   ✅ Expected questions count (40+): {total_questions}")
            else:
                print(f"   ⚠️  Expected 40+ questions, got {total_questions}")
        
        # Test get all users
        success, response = self.run_test(
            "Admin Get All Users",
            "GET",
            "admin/users",
            200,
            use_admin=True
        )
        
        if success:
            users = response
            print(f"   👥 Total users found: {len(users)}")
            for user in users:
                print(f"   👤 User: {user.get('name', 'N/A')} ({user.get('email', 'N/A')}) - Role: {user.get('role', 'N/A')}")
        
        # Test get all results
        success, response = self.run_test(
            "Admin Get All Results",
            "GET",
            "admin/results",
            200,
            use_admin=True
        )
        
        if success:
            results = response
            print(f"   📝 Total test results: {len(results)}")
        
        return True

    def test_questions_endpoint(self):
        """Test questions endpoint"""
        print("\n" + "="*50)
        print("TESTING QUESTIONS ENDPOINTS")
        print("="*50)
        
        categories = ['python_syntax', 'algorithms', 'oop', 'data_structures']
        
        for category in categories:
            success, response = self.run_test(
                f"Get Questions - {category}",
                "GET",
                f"questions/category/{category}",
                200
            )
            
            if success:
                questions = response
                print(f"   📝 {category}: {len(questions)} questions available")
        
        # Test admin get all questions
        success, response = self.run_test(
            "Admin Get All Questions",
            "GET",
            "questions",
            200,
            use_admin=True
        )
        
        if success:
            all_questions = response
            print(f"   📝 Total questions in database: {len(all_questions)}")
        
        return True

def main():
    print("🚀 Starting Python Test Website API Testing")
    print("=" * 60)
    
    tester = PythonTestAPITester()
    
    # Test sequence
    tests = [
        ("Admin Initialization", tester.test_admin_initialization),
        ("User Registration", tester.test_user_registration),
        ("User Login", tester.test_user_login),
        ("Get Current User", tester.test_get_current_user),
        ("Admin Login", tester.test_admin_login),
        ("Questions Endpoints", tester.test_questions_endpoint),
        ("Test System", tester.test_start_test),
        ("Admin Endpoints", tester.test_admin_endpoints),
    ]
    
    failed_tests = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            if not result:
                failed_tests.append(test_name)
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            failed_tests.append(test_name)
    
    # Print final results
    print("\n" + "="*60)
    print("📊 FINAL TEST RESULTS")
    print("="*60)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%")
    
    if failed_tests:
        print(f"\n❌ Failed Test Categories: {', '.join(failed_tests)}")
        return 1
    else:
        print(f"\n✅ All test categories completed successfully!")
        return 0

if __name__ == "__main__":
    sys.exit(main())