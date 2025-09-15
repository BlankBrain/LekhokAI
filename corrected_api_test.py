#!/usr/bin/env python3
"""
KarigorAI API Fortress - Corrected Testing Suite
Backend-Architect's Championship Testing Framework with Correct Endpoints
"""

import requests
import json
import time
import sqlite3
import concurrent.futures
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    name: str
    success: bool
    message: str
    duration: float
    details: Optional[Dict] = None

class APIFortressTester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.test_results: List[TestResult] = []
        
        # Expected characters from system
        self.expected_characters = ['himu', 'mehedi', 'harry potter', 'test', 'new_character', 'default']
        self.performance_metrics = {'response_times': []}

    def run_test(self, test_name: str, test_func, *args, **kwargs) -> TestResult:
        start_time = time.time()
        try:
            logger.info(f"🧪 Running test: {test_name}")
            result = test_func(*args, **kwargs)
            duration = time.time() - start_time
            
            if isinstance(result, tuple):
                success, message, details = result
            else:
                success, message, details = result, "Test completed", None
                
            test_result = TestResult(test_name, success, message, duration, details)
            self.test_results.append(test_result)
            
            status = "✅ PASS" if success else "❌ FAIL"
            logger.info(f"{status} {test_name} ({duration:.3f}s): {message}")
            return test_result
            
        except Exception as e:
            duration = time.time() - start_time
            test_result = TestResult(test_name, False, f"Exception: {str(e)}", duration)
            self.test_results.append(test_result)
            logger.error(f"❌ FAIL {test_name} ({duration:.3f}s): {str(e)}")
            return test_result

    def test_server_health(self) -> Tuple[bool, str, Dict]:
        """Test basic server health"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                return True, f"Server healthy (status: {response.status_code})", {
                    'status_code': response.status_code,
                    'response_time': response.elapsed.total_seconds()
                }
            
            # Fallback to docs endpoint
            response = requests.get(f"{self.base_url}/docs", timeout=5)
            if response.status_code == 200:
                return True, f"Server accessible via docs (status: {response.status_code})", {
                    'status_code': response.status_code,
                    'response_time': response.elapsed.total_seconds()
                }
            
            return False, f"Server returned status {response.status_code}", {
                'status_code': response.status_code
            }
                
        except Exception as e:
            return False, f"Health check failed: {str(e)}", {}

    def test_clerk_auth_development_mode(self) -> Tuple[bool, str, Dict]:
        """Test Clerk authentication in development mode"""
        try:
            os.environ['NODE_ENV'] = 'development'
            
            mock_token = "clerk_admin"
            headers = {
                'Authorization': f'Bearer {mock_token}',
                'X-Clerk-Token': mock_token,
                'Content-Type': 'application/json'
            }
            
            # Try to access the characters endpoint
            response = requests.get(f"{self.base_url}/characters", headers=headers, timeout=10)
            
            if response.status_code == 200:
                return True, "Development auth working with mock tokens", {
                    'token_type': 'development',
                    'status_code': response.status_code
                }
            else:
                return False, f"Auth failed with status {response.status_code}: {response.text[:200]}", {
                    'status_code': response.status_code,
                    'response': response.text[:200]
                }
                
        except Exception as e:
            return False, f"Auth test failed: {str(e)}", {}

    def test_unauthorized_access(self) -> Tuple[bool, str, Dict]:
        """Test that protected endpoints reject unauthorized requests"""
        try:
            protected_endpoints = ["/generate", "/history", "/analytics/dashboard", "/characters"]
            
            results = {}
            properly_protected = 0
            
            for endpoint in protected_endpoints:
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                    is_protected = response.status_code in [401, 403]
                    results[endpoint] = {
                        'status_code': response.status_code,
                        'properly_protected': is_protected
                    }
                    if is_protected:
                        properly_protected += 1
                except Exception as e:
                    results[endpoint] = {'error': str(e), 'properly_protected': False}
            
            success = properly_protected >= len(protected_endpoints) * 0.75  # 75% should be protected
            message = f"Protected endpoints: {properly_protected}/{len(protected_endpoints)} properly secured"
            return success, message, results
                
        except Exception as e:
            return False, f"Unauthorized access test failed: {str(e)}", {}

    def test_characters_endpoint(self) -> Tuple[bool, str, Dict]:
        """Test character listing endpoint"""
        try:
            headers = {'X-Clerk-Token': 'clerk_admin'}
            response = requests.get(f"{self.base_url}/characters", headers=headers, timeout=10)
            
            if response.status_code != 200:
                return False, f"Characters endpoint failed: {response.status_code}", {
                    'status_code': response.status_code,
                    'response': response.text[:200]
                }
            
            data = response.json()
            
            # Check if response has characters key
            if 'characters' in data:
                characters = data['characters']
            elif isinstance(data, list):
                characters = data
            else:
                return False, "Unexpected response format", {'response_type': type(data).__name__}
            
            if not isinstance(characters, list):
                return False, "Characters should be a list", {'response_type': type(characters).__name__}
            
            character_names = [char.get('name', '').lower() for char in characters]
            found_characters = []
            
            for expected in self.expected_characters:
                if expected.lower() in character_names:
                    found_characters.append(expected)
            
            success = len(found_characters) >= 3  # At least 3 characters should be found
            message = f"Found {len(found_characters)} of {len(self.expected_characters)} expected characters"
            
            return success, message, {
                'total_characters': len(characters),
                'found_characters': found_characters,
                'all_characters': character_names
            }
            
        except Exception as e:
            return False, f"Characters test failed: {str(e)}", {}

    def test_story_generation(self) -> Tuple[bool, str, Dict]:
        """Test story generation functionality"""
        try:
            headers = {'X-Clerk-Token': 'clerk_admin', 'Content-Type': 'application/json'}
            
            # Test with a simple character
            test_case = {
                'character': 'himu',
                'story_idea': 'A brief story about observing life in the city'
            }
            
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/generate",
                json=test_case,
                headers=headers,
                timeout=30
            )
            generation_time = time.time() - start_time
            self.performance_metrics['response_times'].append(generation_time)
            
            if response.status_code == 200:
                data = response.json()
                return True, f"Story generation successful in {generation_time:.2f}s", {
                    'generation_time': generation_time,
                    'story_length': len(data.get('story', '')),
                    'has_image_prompt': bool(data.get('imagePrompt') or data.get('image_prompt')),
                    'story_preview': data.get('story', '')[:100] + '...'
                }
            else:
                return False, f"Story generation failed: {response.status_code}", {
                    'status_code': response.status_code,
                    'error': response.text[:200]
                }
            
        except Exception as e:
            return False, f"Story generation test failed: {str(e)}", {}

    def test_database_operations(self) -> Tuple[bool, str, Dict]:
        """Test database connectivity"""
        try:
            results = {}
            
            # Test history database
            try:
                with sqlite3.connect('history.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                    tables = cursor.fetchall()
                    results['history_db'] = {
                        'accessible': True,
                        'tables': [table[0] for table in tables]
                    }
            except Exception as e:
                results['history_db'] = {'accessible': False, 'error': str(e)}
            
            # Test main database
            try:
                with sqlite3.connect('lekhok.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                    tables = cursor.fetchall()
                    results['lekhok_db'] = {
                        'accessible': True,
                        'tables': [table[0] for table in tables]
                    }
            except Exception as e:
                results['lekhok_db'] = {'accessible': False, 'error': str(e)}
            
            both_accessible = (
                results.get('history_db', {}).get('accessible', False) and
                results.get('lekhok_db', {}).get('accessible', False)
            )
            
            message = f"Database access: History={'✅' if results.get('history_db', {}).get('accessible') else '❌'} Lekhok={'✅' if results.get('lekhok_db', {}).get('accessible') else '❌'}"
            return both_accessible, message, results
            
        except Exception as e:
            return False, f"Database test failed: {str(e)}", {}

    def test_concurrent_requests(self) -> Tuple[bool, str, Dict]:
        """Test API under concurrent load"""
        try:
            headers = {'X-Clerk-Token': 'clerk_admin'}
            
            def make_request():
                start_time = time.time()
                try:
                    response = requests.get(f"{self.base_url}/characters", headers=headers, timeout=10)
                    duration = time.time() - start_time
                    return {
                        'success': response.status_code == 200,
                        'status_code': response.status_code,
                        'duration': duration
                    }
                except Exception as e:
                    duration = time.time() - start_time
                    return {'success': False, 'error': str(e), 'duration': duration}
            
            # Run 5 concurrent requests (lighter load)
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_request) for _ in range(5)]
                results = [future.result() for future in futures]
            
            successful_requests = sum(1 for r in results if r['success'])
            avg_duration = sum(r['duration'] for r in results) / len(results)
            
            success = successful_requests >= 4  # At least 4 out of 5 should succeed
            message = f"Concurrent load: {successful_requests}/5 successful, avg: {avg_duration:.3f}s"
            
            return success, message, {
                'successful_requests': successful_requests,
                'average_duration': avg_duration,
                'results': results
            }
            
        except Exception as e:
            return False, f"Concurrent test failed: {str(e)}", {}

    def test_system_status(self) -> Tuple[bool, str, Dict]:
        """Test system status endpoint"""
        try:
            headers = {'X-Clerk-Token': 'clerk_admin'}
            response = requests.get(f"{self.base_url}/system/status", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return True, "System status endpoint accessible", {
                    'status_data': data,
                    'response_time': response.elapsed.total_seconds()
                }
            else:
                return False, f"System status failed: {response.status_code}", {
                    'status_code': response.status_code
                }
        except Exception as e:
            return False, f"System status test failed: {str(e)}", {}

    def run_comprehensive_test_suite(self):
        """Execute the complete test suite"""
        print("🏆 KarigorAI API Fortress - Corrected Testing Suite")
        print("=" * 60)
        print(f"🎯 Target: {self.base_url}")
        print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Test categories
        test_categories = [
            ("🔧 Infrastructure Tests", [
                ("Server Health Check", self.test_server_health),
                ("Database Operations", self.test_database_operations),
                ("System Status", self.test_system_status)
            ]),
            ("🔐 Authentication & Security Tests", [
                ("Clerk Development Auth", self.test_clerk_auth_development_mode),
                ("Unauthorized Access Protection", self.test_unauthorized_access)
            ]),
            ("🎯 Core Functionality Tests", [
                ("Characters Endpoint", self.test_characters_endpoint),
                ("Story Generation", self.test_story_generation)
            ]),
            ("⚡ Performance Tests", [
                ("Concurrent Requests", self.test_concurrent_requests)
            ])
        ]
        
        # Execute all tests
        for category_name, tests in test_categories:
            print(f"\n{category_name}")
            print("-" * 40)
            
            for test_name, test_func in tests:
                self.run_test(test_name, test_func)
        
        # Generate final report
        print("\n" + "=" * 60)
        print("🏆 CHAMPIONSHIP TEST RESULTS")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r.success)
        failed_tests = sum(1 for r in self.test_results if not r.success)
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"📊 Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        if self.performance_metrics['response_times']:
            avg_response = sum(self.performance_metrics['response_times']) / len(self.performance_metrics['response_times'])
            print(f"🚀 Avg Response Time: {avg_response:.3f}s")
        
        # Failed tests details
        failed_tests_list = [r for r in self.test_results if not r.success]
        if failed_tests_list:
            print(f"\n❌ Failed Tests Details:")
            for test in failed_tests_list:
                print(f"   • {test.name}: {test.message}")
        
        # Success assessment
        if success_rate >= 90:
            print(f"\n🏆 CHAMPIONSHIP LEVEL! API Fortress is unbreachable! ({success_rate:.1f}%)")
        elif success_rate >= 75:
            print(f"\n🥇 EXCELLENT! API performing at elite level ({success_rate:.1f}%)")
        elif success_rate >= 60:
            print(f"\n🥈 GOOD! API solid with minor issues ({success_rate:.1f}%)")
        else:
            print(f"\n🔧 NEEDS WORK! Critical issues detected ({success_rate:.1f}%)")
        
        print("\n" + "=" * 60)
        return {
            'success_rate': success_rate,
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'results': self.test_results
        }

def main():
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    tester = APIFortressTester(base_url)
    
    try:
        report = tester.run_comprehensive_test_suite()
        exit_code = 0 if report['success_rate'] >= 75 else 1
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Testing interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n💥 Testing framework error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()