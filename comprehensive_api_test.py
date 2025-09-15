#!/usr/bin/env python3
"""
KarigorAI API Fortress - Comprehensive Testing Suite
Backend-Architect's Championship Testing Framework

Tests all critical aspects:
- Authentication & Security
- Core API Endpoints
- Story Generation System
- Database Operations
- Performance & Load Testing
- Error Handling
"""

import requests
import json
import time
import sqlite3
import concurrent.futures
import threading
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    """Test result data structure"""
    name: str
    success: bool
    message: str
    duration: float
    details: Optional[Dict] = None

class APIFortressTester:
    """Comprehensive API testing framework"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.test_results: List[TestResult] = []
        self.auth_tokens = {}
        
        # Test credentials
        self.test_users = {
            'admin': {
                'email': 'mehedi@karigor.ai',
                'password': '12345678',
                'expected_role': 'super_admin'
            },
            'regular': {
                'email': 'test@karigor.ai', 
                'password': 'testpass123',
                'expected_role': 'general_user'
            }
        }
        
        # Expected characters from system
        self.expected_characters = [
            'himu', 'mehedi', 'harry potter', 'test', 'new_character', 'default'
        ]
        
        # Performance metrics
        self.performance_metrics = {
            'response_times': [],
            'concurrent_requests': [],
            'database_operations': []
        }

    def run_test(self, test_name: str, test_func, *args, **kwargs) -> TestResult:
        """Execute a single test with timing and error handling"""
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
        """Test basic server health and connectivity"""
        try:
            # Test the docs endpoint instead of root
            response = requests.get(f"{self.base_url}/docs", timeout=5)
            
            if response.status_code == 200:
                return True, f"Server healthy (status: {response.status_code})", {
                    'status_code': response.status_code,
                    'response_time': response.elapsed.total_seconds()
                }
            else:
                return False, f"Server returned status {response.status_code}", {
                    'status_code': response.status_code
                }
                
        except requests.exceptions.ConnectionError:
            return False, "Server not reachable - connection refused", {}
        except requests.exceptions.Timeout:
            return False, "Server timeout", {}
        except Exception as e:
            return False, f"Health check failed: {str(e)}", {}

    def test_clerk_auth_development_mode(self) -> Tuple[bool, str, Dict]:
        """Test Clerk authentication in development mode with mock tokens"""
        try:
            # Set environment variable for development mode
            os.environ['NODE_ENV'] = 'development'
            
            # Test development mode authentication
            mock_token = "clerk_admin"
            headers = {
                'Authorization': f'Bearer {mock_token}',
                'X-Clerk-Token': mock_token,
                'Content-Type': 'application/json'
            }
            
            # Try to access a protected endpoint
            response = requests.get(f"{self.base_url}/api/characters", headers=headers, timeout=10)
            
            if response.status_code == 200:
                return True, "Development auth working with mock tokens", {
                    'token_type': 'development',
                    'status_code': response.status_code
                }
            else:
                return False, f"Auth failed with status {response.status_code}", {
                    'status_code': response.status_code,
                    'response': response.text[:200]
                }
                
        except Exception as e:
            return False, f"Auth test failed: {str(e)}", {}

    def test_unauthorized_access(self) -> Tuple[bool, str, Dict]:
        """Test that protected endpoints reject unauthorized requests"""
        try:
            protected_endpoints = [
                "/api/generate",
                "/api/history", 
                "/api/admin/analytics"
            ]
            
            results = {}
            all_rejected = True
            
            for endpoint in protected_endpoints:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                results[endpoint] = {
                    'status_code': response.status_code,
                    'rejected': response.status_code in [401, 403]
                }
                
                if not results[endpoint]['rejected']:
                    all_rejected = False
            
            if all_rejected:
                return True, "All protected endpoints properly reject unauthorized access", results
            else:
                return False, "Some endpoints allow unauthorized access", results
                
        except Exception as e:
            return False, f"Unauthorized access test failed: {str(e)}", {}

    def test_characters_endpoint(self) -> Tuple[bool, str, Dict]:
        """Test character listing endpoint"""
        try:
            # Use development token
            headers = {'X-Clerk-Token': 'clerk_admin'}
            response = requests.get(f"{self.base_url}/api/characters", headers=headers, timeout=10)
            
            if response.status_code != 200:
                return False, f"Characters endpoint failed: {response.status_code}", {
                    'status_code': response.status_code,
                    'response': response.text[:200]
                }
            
            data = response.json()
            
            if not isinstance(data, list):
                return False, "Characters endpoint should return a list", {
                    'response_type': type(data).__name__
                }
            
            character_names = [char.get('name', '').lower() for char in data]
            found_characters = []
            missing_characters = []
            
            for expected in self.expected_characters:
                if expected.lower() in character_names:
                    found_characters.append(expected)
                else:
                    missing_characters.append(expected)
            
            success = len(missing_characters) == 0
            message = f"Found {len(found_characters)}/{len(self.expected_characters)} expected characters"
            
            return success, message, {
                'total_characters': len(data),
                'found_characters': found_characters,
                'missing_characters': missing_characters,
                'all_characters': character_names
            }
            
        except Exception as e:
            return False, f"Characters test failed: {str(e)}", {}

    def test_story_generation(self) -> Tuple[bool, str, Dict]:
        """Test story generation functionality"""
        try:
            headers = {'X-Clerk-Token': 'clerk_admin'}
            
            # Test story generation with different characters
            test_cases = [
                {
                    'character': 'himu',
                    'story_idea': 'A day in the life of Himu observing people in Dhaka'
                },
                {
                    'character': 'default',
                    'story_idea': 'A magical adventure in a mysterious forest'
                }
            ]
            
            results = {}
            all_successful = True
            
            for i, case in enumerate(test_cases):
                start_time = time.time()
                
                payload = {
                    'story_idea': case['story_idea'],
                    'character': case['character']
                }
                
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                
                generation_time = time.time() - start_time
                self.performance_metrics['response_times'].append(generation_time)
                
                if response.status_code == 200:
                    data = response.json()
                    results[f"case_{i+1}"] = {
                        'success': True,
                        'character': case['character'],
                        'generation_time': generation_time,
                        'story_length': len(data.get('story', '')),
                        'has_image_prompt': bool(data.get('image_prompt')),
                        'story_preview': data.get('story', '')[:100] + '...'
                    }
                else:
                    all_successful = False
                    results[f"case_{i+1}"] = {
                        'success': False,
                        'character': case['character'],
                        'status_code': response.status_code,
                        'error': response.text[:200]
                    }
            
            avg_time = sum(self.performance_metrics['response_times']) / len(self.performance_metrics['response_times'])
            message = f"Story generation tested - Average time: {avg_time:.2f}s"
            
            return all_successful, message, {
                'test_results': results,
                'average_generation_time': avg_time,
                'performance_acceptable': avg_time < 15.0  # 15 second threshold
            }
            
        except Exception as e:
            return False, f"Story generation test failed: {str(e)}", {}

    def test_database_operations(self) -> Tuple[bool, str, Dict]:
        """Test database connectivity and operations"""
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
                results['history_db'] = {
                    'accessible': False,
                    'error': str(e)
                }
            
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
                results['lekhok_db'] = {
                    'accessible': False,
                    'error': str(e)
                }
            
            # Check if both databases are accessible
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
                    response = requests.get(f"{self.base_url}/api/characters", headers=headers, timeout=10)
                    duration = time.time() - start_time
                    return {
                        'success': response.status_code == 200,
                        'status_code': response.status_code,
                        'duration': duration
                    }
                except Exception as e:
                    duration = time.time() - start_time
                    return {
                        'success': False,
                        'error': str(e),
                        'duration': duration
                    }
            
            # Run 10 concurrent requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(make_request) for _ in range(10)]
                results = [future.result() for future in futures]
            
            successful_requests = sum(1 for r in results if r['success'])
            avg_duration = sum(r['duration'] for r in results) / len(results)
            max_duration = max(r['duration'] for r in results)
            
            self.performance_metrics['concurrent_requests'] = results
            
            success = successful_requests >= 8  # Allow 2 failures out of 10
            message = f"Concurrent load: {successful_requests}/10 successful, avg: {avg_duration:.3f}s, max: {max_duration:.3f}s"
            
            return success, message, {
                'total_requests': len(results),
                'successful_requests': successful_requests,
                'average_duration': avg_duration,
                'max_duration': max_duration,
                'results': results
            }
            
        except Exception as e:
            return False, f"Concurrent test failed: {str(e)}", {}

    def test_error_handling(self) -> Tuple[bool, str, Dict]:
        """Test API error handling for malformed requests"""
        try:
            headers = {'X-Clerk-Token': 'clerk_admin'}
            test_cases = []
            
            # Test malformed JSON
            try:
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    data="invalid json",
                    headers={**headers, 'Content-Type': 'application/json'},
                    timeout=10
                )
                test_cases.append({
                    'test': 'malformed_json',
                    'status_code': response.status_code,
                    'proper_error': response.status_code in [400, 422]
                })
            except Exception as e:
                test_cases.append({
                    'test': 'malformed_json',
                    'error': str(e),
                    'proper_error': False
                })
            
            # Test missing required fields
            try:
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json={},  # Empty payload
                    headers=headers,
                    timeout=10
                )
                test_cases.append({
                    'test': 'missing_fields',
                    'status_code': response.status_code,
                    'proper_error': response.status_code in [400, 422]
                })
            except Exception as e:
                test_cases.append({
                    'test': 'missing_fields',
                    'error': str(e),
                    'proper_error': False
                })
            
            # Test invalid character
            try:
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json={
                        'story_idea': 'Test story',
                        'character': 'nonexistent_character'
                    },
                    headers=headers,
                    timeout=10
                )
                test_cases.append({
                    'test': 'invalid_character',
                    'status_code': response.status_code,
                    'proper_error': response.status_code in [400, 404]
                })
            except Exception as e:
                test_cases.append({
                    'test': 'invalid_character',
                    'error': str(e),
                    'proper_error': False
                })
            
            proper_errors = sum(1 for case in test_cases if case.get('proper_error', False))
            total_tests = len(test_cases)
            
            success = proper_errors >= total_tests * 0.8  # 80% should handle errors properly
            message = f"Error handling: {proper_errors}/{total_tests} tests returned proper error codes"
            
            return success, message, {
                'test_cases': test_cases,
                'proper_error_handling_rate': proper_errors / total_tests if total_tests > 0 else 0
            }
            
        except Exception as e:
            return False, f"Error handling test failed: {str(e)}", {}

    def test_api_documentation(self) -> Tuple[bool, str, Dict]:
        """Test API documentation endpoints"""
        try:
            # Test OpenAPI/Swagger docs
            docs_endpoints = [
                '/docs',
                '/redoc', 
                '/openapi.json'
            ]
            
            results = {}
            accessible_docs = 0
            
            for endpoint in docs_endpoints:
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                    accessible = response.status_code == 200
                    results[endpoint] = {
                        'accessible': accessible,
                        'status_code': response.status_code
                    }
                    if accessible:
                        accessible_docs += 1
                except Exception as e:
                    results[endpoint] = {
                        'accessible': False,
                        'error': str(e)
                    }
            
            success = accessible_docs >= 2  # At least 2 out of 3 should be accessible
            message = f"API documentation: {accessible_docs}/{len(docs_endpoints)} endpoints accessible"
            
            return success, message, results
            
        except Exception as e:
            return False, f"Documentation test failed: {str(e)}", {}

    def generate_performance_report(self) -> Dict:
        """Generate comprehensive performance report"""
        report = {
            'summary': {
                'total_tests': len(self.test_results),
                'passed_tests': sum(1 for r in self.test_results if r.success),
                'failed_tests': sum(1 for r in self.test_results if not r.success),
                'average_test_duration': sum(r.duration for r in self.test_results) / len(self.test_results) if self.test_results else 0
            },
            'performance_metrics': self.performance_metrics,
            'test_results': [
                {
                    'name': r.name,
                    'success': r.success,
                    'message': r.message,
                    'duration': r.duration
                }
                for r in self.test_results
            ]
        }
        
        # Calculate success rate
        if report['summary']['total_tests'] > 0:
            report['summary']['success_rate'] = (
                report['summary']['passed_tests'] / report['summary']['total_tests'] * 100
            )
        else:
            report['summary']['success_rate'] = 0
        
        return report

    def run_comprehensive_test_suite(self):
        """Execute the complete test suite with championship precision"""
        print("🏆 KarigorAI API Fortress - Championship Testing Suite")
        print("=" * 60)
        print(f"🎯 Target: {self.base_url}")
        print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Test categories with their tests
        test_categories = [
            ("🔧 Infrastructure Tests", [
                ("Server Health Check", self.test_server_health),
                ("API Documentation", self.test_api_documentation),
                ("Database Operations", self.test_database_operations)
            ]),
            ("🔐 Authentication & Security Tests", [
                ("Clerk Development Auth", self.test_clerk_auth_development_mode),
                ("Unauthorized Access Protection", self.test_unauthorized_access)
            ]),
            ("🎯 Core Functionality Tests", [
                ("Characters Endpoint", self.test_characters_endpoint),
                ("Story Generation", self.test_story_generation)
            ]),
            ("⚡ Performance & Load Tests", [
                ("Concurrent Requests", self.test_concurrent_requests),
                ("Error Handling", self.test_error_handling)
            ])
        ]
        
        # Execute all test categories
        for category_name, tests in test_categories:
            print(f"\n{category_name}")
            print("-" * 40)
            
            for test_name, test_func in tests:
                self.run_test(test_name, test_func)
        
        # Generate final report
        print("\n" + "=" * 60)
        print("🏆 CHAMPIONSHIP TEST RESULTS")
        print("=" * 60)
        
        report = self.generate_performance_report()
        
        # Summary statistics
        print(f"📊 Total Tests: {report['summary']['total_tests']}")
        print(f"✅ Passed: {report['summary']['passed_tests']}")
        print(f"❌ Failed: {report['summary']['failed_tests']}")
        print(f"📈 Success Rate: {report['summary']['success_rate']:.1f}%")
        print(f"⏱️  Average Duration: {report['summary']['average_test_duration']:.3f}s")
        
        # Performance metrics
        if self.performance_metrics['response_times']:
            avg_response = sum(self.performance_metrics['response_times']) / len(self.performance_metrics['response_times'])
            print(f"🚀 Avg Response Time: {avg_response:.3f}s")
        
        # Failed tests details
        failed_tests = [r for r in self.test_results if not r.success]
        if failed_tests:
            print(f"\n❌ Failed Tests Details:")
            for test in failed_tests:
                print(f"   • {test.name}: {test.message}")
        
        # Success assessment
        success_rate = report['summary']['success_rate']
        if success_rate >= 95:
            print(f"\n🏆 CHAMPIONSHIP LEVEL! API Fortress is unbreachable! ({success_rate:.1f}%)")
        elif success_rate >= 85:
            print(f"\n🥇 EXCELLENT! API performing at elite level ({success_rate:.1f}%)")
        elif success_rate >= 75:
            print(f"\n🥈 GOOD! API solid with minor issues ({success_rate:.1f}%)")
        else:
            print(f"\n🔧 NEEDS WORK! Critical issues detected ({success_rate:.1f}%)")
        
        print("\n" + "=" * 60)
        return report

def main():
    """Main testing execution"""
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    else:
        base_url = "http://localhost:8000"
    
    tester = APIFortressTester(base_url)
    
    try:
        report = tester.run_comprehensive_test_suite()
        
        # Save detailed report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = f"api_test_report_{timestamp}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📋 Detailed report saved: {report_file}")
        
        # Exit with appropriate code
        success_rate = report['summary']['success_rate']
        exit_code = 0 if success_rate >= 85 else 1
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Testing interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n💥 Testing framework error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()