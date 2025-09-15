#!/usr/bin/env python3
"""
KarigorAI Performance Testing Suite
Comprehensive performance analysis and load testing
"""

import asyncio
import aiohttp
import time
import json
import psutil
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
import sqlite3
import logging
from datetime import datetime
import subprocess
import sys
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('performance_test.log')
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    endpoint: str
    method: str
    response_time: float
    status_code: int
    success: bool
    error_message: str = ""
    payload_size: int = 0
    response_size: int = 0

@dataclass
class SystemMetrics:
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    disk_percent: float
    network_io: Dict[str, int]

class PerformanceTestSuite:
    def __init__(self):
        self.api_base_url = "http://localhost:8000"
        self.frontend_url = "http://localhost:3000"
        self.test_results: List[TestResult] = []
        self.system_metrics: List[SystemMetrics] = []
        self.auth_token = None
        
    async def setup_auth(self) -> bool:
        """Setup authentication for testing"""
        try:
            # For now, we'll test without auth or use mock data
            # In production, implement proper Clerk token generation
            logger.info("Auth setup complete (using mock auth for testing)")
            return True
        except Exception as e:
            logger.error(f"Auth setup failed: {e}")
            return False

    def capture_system_metrics(self):
        """Capture current system performance metrics"""
        try:
            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            network = psutil.net_io_counters()._asdict()
            
            metrics = SystemMetrics(
                timestamp=datetime.now(),
                cpu_percent=cpu,
                memory_percent=memory.percent,
                memory_used_gb=memory.used / (1024**3),
                disk_percent=disk.percent,
                network_io=network
            )
            
            self.system_metrics.append(metrics)
            return metrics
        except Exception as e:
            logger.error(f"Failed to capture system metrics: {e}")
            return None

    async def test_endpoint(self, session: aiohttp.ClientSession, endpoint: str, 
                          method: str = "GET", payload: Dict = None) -> TestResult:
        """Test a single endpoint and measure performance"""
        start_time = time.time()
        url = f"{self.api_base_url}{endpoint}"
        
        try:
            headers = {
                "Content-Type": "application/json",
                "User-Agent": "KarigorAI-Performance-Test/1.0"
            }
            
            if method == "GET":
                async with session.get(url, headers=headers) as response:
                    response_text = await response.text()
                    response_time = time.time() - start_time
                    
                    return TestResult(
                        endpoint=endpoint,
                        method=method,
                        response_time=response_time,
                        status_code=response.status,
                        success=200 <= response.status < 300,
                        payload_size=0,
                        response_size=len(response_text)
                    )
            elif method == "POST":
                payload_json = json.dumps(payload) if payload else "{}"
                async with session.post(url, data=payload_json, headers=headers) as response:
                    response_text = await response.text()
                    response_time = time.time() - start_time
                    
                    return TestResult(
                        endpoint=endpoint,
                        method=method,
                        response_time=response_time,
                        status_code=response.status,
                        success=200 <= response.status < 300,
                        payload_size=len(payload_json),
                        response_size=len(response_text)
                    )
                    
        except Exception as e:
            response_time = time.time() - start_time
            return TestResult(
                endpoint=endpoint,
                method=method,
                response_time=response_time,
                status_code=0,
                success=False,
                error_message=str(e)
            )

    async def load_test_endpoint(self, endpoint: str, concurrent_users: int = 10, 
                               duration_seconds: int = 30, method: str = "GET", 
                               payload: Dict = None) -> List[TestResult]:
        """Load test a specific endpoint with concurrent users"""
        logger.info(f"Load testing {endpoint} with {concurrent_users} concurrent users for {duration_seconds}s")
        
        results = []
        start_time = time.time()
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            connector=aiohttp.TCPConnector(limit=100, limit_per_host=50)
        ) as session:
            
            tasks = []
            while time.time() - start_time < duration_seconds:
                # Create batch of concurrent requests
                for _ in range(concurrent_users):
                    task = asyncio.create_task(
                        self.test_endpoint(session, endpoint, method, payload)
                    )
                    tasks.append(task)
                
                # Wait for batch completion or small delay
                if len(tasks) >= concurrent_users:
                    batch_results = await asyncio.gather(*tasks[:concurrent_users], return_exceptions=True)
                    for result in batch_results:
                        if isinstance(result, TestResult):
                            results.append(result)
                    tasks = tasks[concurrent_users:]
                
                await asyncio.sleep(0.1)  # Small delay between batches
            
            # Process remaining tasks
            if tasks:
                remaining_results = await asyncio.gather(*tasks, return_exceptions=True)
                for result in remaining_results:
                    if isinstance(result, TestResult):
                        results.append(result)
        
        return results

    async def test_story_generation_performance(self) -> List[TestResult]:
        """Test story generation under various load conditions"""
        logger.info("Testing story generation performance")
        
        test_payloads = [
            {
                "story_idea": "A short story about friendship",
                "character": "himu"
            },
            {
                "story_idea": "An adventure in the mountains with challenges and discoveries",
                "character": "default_character_for_mvp"
            },
            {
                "story_idea": "A tale of love and loss in a small village during harvest season",
                "character": "himu"
            }
        ]
        
        results = []
        
        # Test with different concurrent loads
        for concurrent_users in [1, 3, 5, 10]:
            for payload in test_payloads:
                load_results = await self.load_test_endpoint(
                    "/generate", 
                    concurrent_users=concurrent_users, 
                    duration_seconds=20,
                    method="POST", 
                    payload=payload
                )
                results.extend(load_results)
                
                # Capture system metrics during load
                self.capture_system_metrics()
                
                # Brief cooldown between tests
                await asyncio.sleep(5)
        
        return results

    async def test_api_endpoints_performance(self) -> List[TestResult]:
        """Test all API endpoints for performance"""
        logger.info("Testing all API endpoints")
        
        endpoints_to_test = [
            ("/health", "GET"),
            ("/characters", "GET"),
            ("/history", "GET"),
            ("/system/status", "GET"),
            ("/auth/check", "GET"),
        ]
        
        results = []
        
        async with aiohttp.ClientSession() as session:
            # Test each endpoint individually first
            for endpoint, method in endpoints_to_test:
                for _ in range(10):  # 10 requests per endpoint
                    result = await self.test_endpoint(session, endpoint, method)
                    results.append(result)
                    self.capture_system_metrics()
                    await asyncio.sleep(0.1)
            
            # Load test critical endpoints
            for endpoint, method in [("/health", "GET"), ("/characters", "GET")]:
                load_results = await self.load_test_endpoint(
                    endpoint, concurrent_users=20, duration_seconds=15, method=method
                )
                results.extend(load_results)
        
        return results

    def test_database_performance(self) -> Dict[str, Any]:
        """Test database query performance"""
        logger.info("Testing database performance")
        
        db_metrics = {
            "history_db": {},
            "lekhok_db": {}
        }
        
        # Test history database
        try:
            conn = sqlite3.connect('history.db')
            cursor = conn.cursor()
            
            # Test read performance
            start_time = time.time()
            cursor.execute("SELECT COUNT(*) FROM history")
            count_result = cursor.fetchone()
            read_time = time.time() - start_time
            
            # Test complex query performance
            start_time = time.time()
            cursor.execute("""
                SELECT character, COUNT(*) as story_count, 
                       AVG(input_tokens) as avg_input_tokens,
                       AVG(output_tokens) as avg_output_tokens
                FROM history 
                GROUP BY character 
                ORDER BY story_count DESC
            """)
            complex_results = cursor.fetchall()
            complex_query_time = time.time() - start_time
            
            db_metrics["history_db"] = {
                "total_records": count_result[0] if count_result else 0,
                "simple_read_time": read_time,
                "complex_query_time": complex_query_time,
                "complex_results_count": len(complex_results)
            }
            
            conn.close()
            
        except Exception as e:
            logger.error(f"History database test failed: {e}")
            db_metrics["history_db"]["error"] = str(e)
        
        # Test lekhok database
        try:
            conn = sqlite3.connect('lekhok.db')
            cursor = conn.cursor()
            
            start_time = time.time()
            cursor.execute("SELECT COUNT(*) FROM characters")
            count_result = cursor.fetchone()
            read_time = time.time() - start_time
            
            db_metrics["lekhok_db"] = {
                "total_characters": count_result[0] if count_result else 0,
                "read_time": read_time
            }
            
            conn.close()
            
        except Exception as e:
            logger.error(f"Lekhok database test failed: {e}")
            db_metrics["lekhok_db"]["error"] = str(e)
        
        return db_metrics

    def test_frontend_performance(self) -> Dict[str, Any]:
        """Test frontend performance using basic checks"""
        logger.info("Testing frontend performance")
        
        frontend_metrics = {}
        
        try:
            # Test frontend availability and basic performance
            start_time = time.time()
            import requests
            response = requests.get(self.frontend_url, timeout=10)
            response_time = time.time() - start_time
            
            frontend_metrics = {
                "response_time": response_time,
                "status_code": response.status_code,
                "response_size": len(response.content),
                "success": response.status_code == 200
            }
            
        except Exception as e:
            logger.error(f"Frontend test failed: {e}")
            frontend_metrics = {
                "error": str(e),
                "success": False
            }
        
        return frontend_metrics

    def analyze_results(self, results: List[TestResult]) -> Dict[str, Any]:
        """Analyze test results and generate performance metrics"""
        if not results:
            return {"error": "No results to analyze"}
        
        # Group results by endpoint
        endpoint_groups = {}
        for result in results:
            key = f"{result.method} {result.endpoint}"
            if key not in endpoint_groups:
                endpoint_groups[key] = []
            endpoint_groups[key].append(result)
        
        analysis = {}
        
        for endpoint, endpoint_results in endpoint_groups.items():
            successful_results = [r for r in endpoint_results if r.success]
            failed_results = [r for r in endpoint_results if not r.success]
            
            if successful_results:
                response_times = [r.response_time for r in successful_results]
                
                endpoint_analysis = {
                    "total_requests": len(endpoint_results),
                    "successful_requests": len(successful_results),
                    "failed_requests": len(failed_results),
                    "success_rate": len(successful_results) / len(endpoint_results) * 100,
                    "response_times": {
                        "min": min(response_times),
                        "max": max(response_times),
                        "mean": statistics.mean(response_times),
                        "median": statistics.median(response_times),
                        "p95": statistics.quantiles(response_times, n=20)[18] if len(response_times) >= 20 else max(response_times),
                        "p99": statistics.quantiles(response_times, n=100)[98] if len(response_times) >= 100 else max(response_times)
                    }
                }
                
                if any(r.response_size for r in successful_results):
                    response_sizes = [r.response_size for r in successful_results if r.response_size > 0]
                    if response_sizes:
                        endpoint_analysis["response_size"] = {
                            "min": min(response_sizes),
                            "max": max(response_sizes),
                            "mean": statistics.mean(response_sizes)
                        }
            else:
                endpoint_analysis = {
                    "total_requests": len(endpoint_results),
                    "successful_requests": 0,
                    "failed_requests": len(failed_results),
                    "success_rate": 0,
                    "errors": [r.error_message for r in failed_results if r.error_message]
                }
            
            analysis[endpoint] = endpoint_analysis
        
        return analysis

    def generate_performance_report(self, all_results: List[TestResult], 
                                  db_metrics: Dict, frontend_metrics: Dict) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "test_duration": "Multiple test phases",
            "system_info": {
                "cpu_count": psutil.cpu_count(),
                "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
                "python_version": sys.version,
                "platform": sys.platform
            }
        }
        
        # Analyze API results
        api_analysis = self.analyze_results(all_results)
        report["api_performance"] = api_analysis
        
        # Database performance
        report["database_performance"] = db_metrics
        
        # Frontend performance
        report["frontend_performance"] = frontend_metrics
        
        # System metrics summary
        if self.system_metrics:
            cpu_values = [m.cpu_percent for m in self.system_metrics]
            memory_values = [m.memory_percent for m in self.system_metrics]
            
            report["system_performance"] = {
                "cpu_usage": {
                    "min": min(cpu_values),
                    "max": max(cpu_values),
                    "mean": statistics.mean(cpu_values)
                },
                "memory_usage": {
                    "min": min(memory_values),
                    "max": max(memory_values),
                    "mean": statistics.mean(memory_values)
                },
                "samples_taken": len(self.system_metrics)
            }
        
        # Performance scores and recommendations
        report["performance_assessment"] = self.assess_performance(api_analysis, db_metrics, frontend_metrics)
        
        return report

    def assess_performance(self, api_analysis: Dict, db_metrics: Dict, frontend_metrics: Dict) -> Dict[str, Any]:
        """Assess overall performance and provide recommendations"""
        
        assessment = {
            "overall_score": 0,
            "api_score": 0,
            "database_score": 0,
            "frontend_score": 0,
            "recommendations": [],
            "critical_issues": [],
            "bottlenecks": []
        }
        
        # API Performance Assessment
        api_issues = []
        api_score = 100
        
        for endpoint, metrics in api_analysis.items():
            if "response_times" in metrics:
                mean_time = metrics["response_times"]["mean"]
                p95_time = metrics["response_times"]["p95"]
                success_rate = metrics["success_rate"]
                
                # Check response time targets
                if "/generate" in endpoint and mean_time > 5.0:
                    api_issues.append(f"{endpoint}: Story generation too slow (avg: {mean_time:.2f}s)")
                    api_score -= 20
                elif mean_time > 0.5 and "/generate" not in endpoint:
                    api_issues.append(f"{endpoint}: API response too slow (avg: {mean_time:.2f}s)")
                    api_score -= 10
                
                # Check success rate
                if success_rate < 95:
                    api_issues.append(f"{endpoint}: Low success rate ({success_rate:.1f}%)")
                    api_score -= 15
        
        assessment["api_score"] = max(0, api_score)
        assessment["api_issues"] = api_issues
        
        # Database Performance Assessment
        db_score = 100
        db_issues = []
        
        for db_name, metrics in db_metrics.items():
            if "error" in metrics:
                db_issues.append(f"{db_name}: Database error - {metrics['error']}")
                db_score -= 50
            else:
                if "simple_read_time" in metrics and metrics["simple_read_time"] > 0.1:
                    db_issues.append(f"{db_name}: Slow read performance ({metrics['simple_read_time']:.3f}s)")
                    db_score -= 20
                
                if "complex_query_time" in metrics and metrics["complex_query_time"] > 0.5:
                    db_issues.append(f"{db_name}: Slow complex queries ({metrics['complex_query_time']:.3f}s)")
                    db_score -= 20
        
        assessment["database_score"] = max(0, db_score)
        assessment["database_issues"] = db_issues
        
        # Frontend Performance Assessment
        frontend_score = 100
        frontend_issues = []
        
        if "error" in frontend_metrics:
            frontend_issues.append(f"Frontend error: {frontend_metrics['error']}")
            frontend_score = 0
        elif "response_time" in frontend_metrics:
            response_time = frontend_metrics["response_time"]
            if response_time > 2.0:
                frontend_issues.append(f"Slow page load time: {response_time:.2f}s")
                frontend_score -= 30
            elif response_time > 1.0:
                frontend_issues.append(f"Moderate page load time: {response_time:.2f}s")
                frontend_score -= 15
        
        assessment["frontend_score"] = max(0, frontend_score)
        assessment["frontend_issues"] = frontend_issues
        
        # Overall Assessment
        assessment["overall_score"] = (assessment["api_score"] + assessment["database_score"] + assessment["frontend_score"]) / 3
        
        # Generate Recommendations
        recommendations = []
        
        if assessment["overall_score"] < 70:
            assessment["critical_issues"].append("System performance below acceptable threshold")
        
        if assessment["api_score"] < 80:
            recommendations.append("Optimize API response times and implement caching")
        
        if assessment["database_score"] < 80:
            recommendations.append("Add database indexes and optimize query performance")
        
        if assessment["frontend_score"] < 80:
            recommendations.append("Optimize frontend bundle size and implement code splitting")
        
        # Specific optimizations
        if any("slow" in issue.lower() for issue in api_issues):
            recommendations.append("Consider implementing Redis caching for frequently accessed data")
            recommendations.append("Add connection pooling for database connections")
        
        if len([r for r in all_results if r.endpoint == "/generate"]) > 0:
            generate_results = [r for r in all_results if r.endpoint == "/generate" and r.success]
            if generate_results:
                avg_gen_time = statistics.mean([r.response_time for r in generate_results])
                if avg_gen_time > 3.0:
                    recommendations.append("Optimize Google Gemini API calls and implement streaming responses")
        
        assessment["recommendations"] = recommendations
        
        return assessment

    async def run_comprehensive_tests(self):
        """Run the complete performance test suite"""
        logger.info("Starting comprehensive performance testing suite")
        
        # Setup
        await self.setup_auth()
        
        all_results = []
        
        # Capture initial system state
        initial_metrics = self.capture_system_metrics()
        logger.info(f"Initial system state: CPU: {initial_metrics.cpu_percent}%, Memory: {initial_metrics.memory_percent}%")
        
        # Test 1: API Endpoints Performance
        logger.info("=== Phase 1: API Endpoints Performance ===")
        api_results = await self.test_api_endpoints_performance()
        all_results.extend(api_results)
        
        # Test 2: Story Generation Performance
        logger.info("=== Phase 2: Story Generation Performance ===")
        story_results = await self.test_story_generation_performance()
        all_results.extend(story_results)
        
        # Test 3: Database Performance
        logger.info("=== Phase 3: Database Performance ===")
        db_metrics = self.test_database_performance()
        
        # Test 4: Frontend Performance
        logger.info("=== Phase 4: Frontend Performance ===")
        frontend_metrics = self.test_frontend_performance()
        
        # Generate comprehensive report
        logger.info("=== Generating Performance Report ===")
        report = self.generate_performance_report(all_results, db_metrics, frontend_metrics)
        
        # Save report
        with open('performance_report.json', 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info("Performance testing complete. Report saved to performance_report.json")
        
        return report

async def main():
    """Main function to run performance tests"""
    test_suite = PerformanceTestSuite()
    
    try:
        report = await test_suite.run_comprehensive_tests()
        
        # Print summary
        print("\n" + "="*80)
        print("KARIGORAI PERFORMANCE TEST RESULTS")
        print("="*80)
        
        assessment = report.get("performance_assessment", {})
        print(f"Overall Performance Score: {assessment.get('overall_score', 0):.1f}/100")
        print(f"API Score: {assessment.get('api_score', 0):.1f}/100")
        print(f"Database Score: {assessment.get('database_score', 0):.1f}/100")
        print(f"Frontend Score: {assessment.get('frontend_score', 0):.1f}/100")
        
        if assessment.get('critical_issues'):
            print("\nCRITICAL ISSUES:")
            for issue in assessment['critical_issues']:
                print(f"  ⚠️  {issue}")
        
        if assessment.get('recommendations'):
            print("\nRECOMMENDations:")
            for rec in assessment['recommendations']:
                print(f"  💡 {rec}")
        
        print(f"\nDetailed report saved to: performance_report.json")
        print("="*80)
        
        return report
        
    except KeyboardInterrupt:
        logger.info("Performance testing interrupted by user")
        return None
    except Exception as e:
        logger.error(f"Performance testing failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())