#!/usr/bin/env python3
"""
KarigorAI Stress Test Suite
Load testing with concurrent users and real story generation
"""

import asyncio
import aiohttp
import time
import json
import psutil
import statistics
from concurrent.futures import ThreadPoolExecutor
import logging
import threading
from dataclasses import dataclass
from typing import List
import signal
import sys

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class StressTestResult:
    test_name: str
    concurrent_users: int
    total_requests: int
    successful_requests: int
    failed_requests: int
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    requests_per_second: float
    error_rate: float

class StressTestSuite:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self.results = []
        self.monitoring_active = False
        self.system_metrics = []
        
    def capture_system_metrics(self):
        """Continuously capture system metrics during load tests"""
        while self.monitoring_active:
            try:
                cpu = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                
                self.system_metrics.append({
                    "timestamp": time.time(),
                    "cpu_percent": cpu,
                    "memory_percent": memory.percent,
                    "memory_used_gb": memory.used / (1024**3)
                })
            except:
                pass
            time.sleep(1)

    async def load_test_endpoint(self, endpoint: str, concurrent_users: int, 
                               test_duration: int, method: str = "GET", 
                               payload: dict = None) -> StressTestResult:
        """Load test an endpoint with concurrent users"""
        
        logger.info(f"🔥 Load testing {endpoint} with {concurrent_users} users for {test_duration}s")
        
        # Start system monitoring
        self.monitoring_active = True
        monitor_thread = threading.Thread(target=self.capture_system_metrics)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        results = []
        start_time = time.time()
        
        connector = aiohttp.TCPConnector(limit=concurrent_users*2, limit_per_host=concurrent_users)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            
            async def make_request():
                request_start = time.time()
                try:
                    url = f"{self.api_base}{endpoint}"
                    headers = {"Content-Type": "application/json"}
                    
                    if method == "GET":
                        async with session.get(url, headers=headers) as response:
                            await response.text()
                            return {
                                "success": True,
                                "response_time": time.time() - request_start,
                                "status_code": response.status
                            }
                    elif method == "POST":
                        async with session.post(url, json=payload, headers=headers) as response:
                            await response.text()
                            return {
                                "success": True,
                                "response_time": time.time() - request_start,
                                "status_code": response.status
                            }
                except Exception as e:
                    return {
                        "success": False,
                        "response_time": time.time() - request_start,
                        "error": str(e)
                    }
            
            # Generate concurrent load
            tasks = []
            while time.time() - start_time < test_duration:
                # Create batch of concurrent requests
                batch_tasks = []
                for _ in range(concurrent_users):
                    task = asyncio.create_task(make_request())
                    batch_tasks.append(task)
                
                # Execute batch
                batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
                
                for result in batch_results:
                    if isinstance(result, dict):
                        results.append(result)
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.1)
        
        # Stop monitoring
        self.monitoring_active = False
        
        # Analyze results
        total_requests = len(results)
        successful_requests = sum(1 for r in results if r.get("success", False))
        failed_requests = total_requests - successful_requests
        
        if successful_requests > 0:
            response_times = [r["response_time"] for r in results if r.get("success", False)]
            avg_response_time = statistics.mean(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
        else:
            avg_response_time = min_response_time = max_response_time = 0
        
        actual_duration = time.time() - start_time
        requests_per_second = total_requests / actual_duration if actual_duration > 0 else 0
        error_rate = (failed_requests / total_requests * 100) if total_requests > 0 else 100
        
        result = StressTestResult(
            test_name=f"{method} {endpoint}",
            concurrent_users=concurrent_users,
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            requests_per_second=requests_per_second,
            error_rate=error_rate
        )
        
        self.results.append(result)
        
        logger.info(f"   ✅ Completed: {successful_requests}/{total_requests} requests, "
                   f"{requests_per_second:.1f} RPS, {avg_response_time:.3f}s avg")
        
        return result

    async def test_api_scalability(self):
        """Test API endpoints with increasing load"""
        logger.info("📈 Testing API Scalability")
        
        # Test health endpoint scalability
        for users in [1, 5, 10, 20]:
            await self.load_test_endpoint("/health", users, 10)
            await asyncio.sleep(2)  # Cool down between tests
        
        # Test system status endpoint under load
        await self.load_test_endpoint("/system/status", 5, 10)

    async def test_frontend_under_load(self):
        """Test frontend performance under concurrent load"""
        logger.info("🌐 Testing Frontend Under Load")
        
        import aiohttp
        
        async def test_frontend_request():
            try:
                async with aiohttp.ClientSession() as session:
                    start_time = time.time()
                    async with session.get("http://localhost:3000") as response:
                        await response.text()
                        return {
                            "success": True,
                            "response_time": time.time() - start_time,
                            "status_code": response.status
                        }
            except Exception as e:
                return {
                    "success": False,
                    "response_time": time.time() - start_time,
                    "error": str(e)
                }
        
        # Test with multiple concurrent users
        for users in [5, 10, 15]:
            logger.info(f"Testing frontend with {users} concurrent users")
            
            tasks = []
            for _ in range(users):
                task = asyncio.create_task(test_frontend_request())
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            successful = sum(1 for r in results if isinstance(r, dict) and r.get("success"))
            avg_time = statistics.mean([r["response_time"] for r in results 
                                      if isinstance(r, dict) and r.get("success")])
            
            logger.info(f"   Frontend: {successful}/{users} successful, avg {avg_time:.3f}s")

    def measure_database_performance(self):
        """Test database performance by checking file access times"""
        logger.info("🗄️ Testing Database Performance")
        
        import sqlite3
        import os
        
        db_results = {}
        
        # Test history database
        if os.path.exists("history.db"):
            try:
                start_time = time.time()
                conn = sqlite3.connect("history.db")
                cursor = conn.cursor()
                
                # Test simple query
                cursor.execute("SELECT COUNT(*) FROM history")
                count = cursor.fetchone()[0]
                simple_query_time = time.time() - start_time
                
                # Test complex query
                start_time = time.time()
                cursor.execute("""
                    SELECT character, COUNT(*) as story_count,
                           AVG(input_tokens) as avg_input,
                           AVG(output_tokens) as avg_output
                    FROM history 
                    GROUP BY character 
                    ORDER BY story_count DESC
                    LIMIT 10
                """)
                results = cursor.fetchall()
                complex_query_time = time.time() - start_time
                
                conn.close()
                
                db_results["history_db"] = {
                    "total_records": count,
                    "simple_query_time": simple_query_time,
                    "complex_query_time": complex_query_time,
                    "status": "healthy"
                }
                
                logger.info(f"   History DB: {count} records, simple: {simple_query_time:.3f}s, complex: {complex_query_time:.3f}s")
                
            except Exception as e:
                db_results["history_db"] = {"error": str(e), "status": "error"}
                logger.error(f"   History DB error: {e}")
        
        return db_results

    def run_memory_stress_test(self):
        """Monitor memory usage during operations"""
        logger.info("🧠 Memory Stress Test")
        
        initial_memory = psutil.virtual_memory()
        
        # Simulate memory-intensive operations
        memory_hogs = []
        try:
            for i in range(10):
                # Create some data structures
                data = list(range(100000))
                memory_hogs.append(data)
                
                current_memory = psutil.virtual_memory()
                logger.info(f"   Step {i+1}: Memory usage {current_memory.percent:.1f}% "
                           f"({current_memory.used / (1024**3):.2f}GB)")
                
                if current_memory.percent > 90:
                    logger.warning("   Memory usage critical - stopping test")
                    break
                
                time.sleep(0.5)
        
        finally:
            # Clean up
            del memory_hogs
            
        final_memory = psutil.virtual_memory()
        logger.info(f"   Memory test complete: {final_memory.percent:.1f}% usage")

    def generate_stress_test_report(self):
        """Generate comprehensive stress test report"""
        
        report = {
            "timestamp": time.time(),
            "test_results": [],
            "system_metrics_summary": {},
            "database_performance": {},
            "performance_assessment": {},
            "recommendations": []
        }
        
        # Add test results
        for result in self.results:
            report["test_results"].append({
                "test_name": result.test_name,
                "concurrent_users": result.concurrent_users,
                "total_requests": result.total_requests,
                "successful_requests": result.successful_requests,
                "failed_requests": result.failed_requests,
                "avg_response_time": result.avg_response_time,
                "min_response_time": result.min_response_time,
                "max_response_time": result.max_response_time,
                "requests_per_second": result.requests_per_second,
                "error_rate": result.error_rate
            })
        
        # System metrics summary
        if self.system_metrics:
            cpu_values = [m["cpu_percent"] for m in self.system_metrics]
            memory_values = [m["memory_percent"] for m in self.system_metrics]
            
            report["system_metrics_summary"] = {
                "cpu_usage": {
                    "min": min(cpu_values),
                    "max": max(cpu_values),
                    "avg": statistics.mean(cpu_values)
                },
                "memory_usage": {
                    "min": min(memory_values),
                    "max": max(memory_values),
                    "avg": statistics.mean(memory_values)
                },
                "samples_count": len(self.system_metrics)
            }
        
        # Performance assessment
        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results if r.error_rate < 5)
        
        if total_tests > 0:
            avg_rps = statistics.mean([r.requests_per_second for r in self.results])
            avg_response_time = statistics.mean([r.avg_response_time for r in self.results])
            avg_error_rate = statistics.mean([r.error_rate for r in self.results])
            
            report["performance_assessment"] = {
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "success_rate": (successful_tests / total_tests) * 100,
                "avg_requests_per_second": avg_rps,
                "avg_response_time": avg_response_time,
                "avg_error_rate": avg_error_rate
            }
            
            # Generate recommendations
            recommendations = []
            
            if avg_error_rate > 5:
                recommendations.append("High error rate detected - investigate server stability")
            
            if avg_response_time > 1:
                recommendations.append("High response times - consider performance optimizations")
            
            if avg_rps < 50:
                recommendations.append("Low throughput - consider scaling or optimization")
            
            if self.system_metrics:
                max_cpu = max([m["cpu_percent"] for m in self.system_metrics])
                max_memory = max([m["memory_percent"] for m in self.system_metrics])
                
                if max_cpu > 80:
                    recommendations.append("High CPU usage detected - optimize CPU-intensive operations")
                
                if max_memory > 85:
                    recommendations.append("High memory usage detected - check for memory leaks")
            
            report["recommendations"] = recommendations
        
        return report

    async def run_comprehensive_stress_tests(self):
        """Run all stress tests"""
        logger.info("🚀 Starting Comprehensive Stress Testing Suite")
        
        try:
            # API scalability tests
            await self.test_api_scalability()
            
            # Frontend load tests
            await self.test_frontend_under_load()
            
            # Database performance tests
            db_results = self.measure_database_performance()
            
            # Memory stress test
            self.run_memory_stress_test()
            
            # Generate and save report
            report = self.generate_stress_test_report()
            report["database_performance"] = db_results
            
            with open('stress_test_report.json', 'w') as f:
                json.dump(report, f, indent=2)
            
            # Print summary
            self.print_stress_test_summary(report)
            
            return report
            
        except KeyboardInterrupt:
            logger.info("Stress testing interrupted by user")
            return None
        except Exception as e:
            logger.error(f"Stress testing failed: {e}")
            raise

    def print_stress_test_summary(self, report):
        """Print stress test summary"""
        print("\n" + "="*80)
        print("KARIGORAI STRESS TEST RESULTS")
        print("="*80)
        
        assessment = report.get("performance_assessment", {})
        
        if assessment:
            success_rate = assessment.get("success_rate", 0)
            avg_rps = assessment.get("avg_requests_per_second", 0)
            avg_response_time = assessment.get("avg_response_time", 0)
            
            print(f"🎯 Overall Success Rate: {success_rate:.1f}%")
            print(f"⚡ Average Throughput: {avg_rps:.1f} requests/second")
            print(f"⏱️  Average Response Time: {avg_response_time:.3f} seconds")
            
            if success_rate >= 95 and avg_response_time < 1:
                print("🟢 Status: EXCELLENT - System handles load very well")
            elif success_rate >= 90 and avg_response_time < 2:
                print("🟡 Status: GOOD - System performs well under load")
            elif success_rate >= 80:
                print("🟠 Status: ACCEPTABLE - Some performance degradation under load")
            else:
                print("🔴 Status: POOR - System struggles under load")
        
        # System metrics
        system_summary = report.get("system_metrics_summary", {})
        if system_summary:
            cpu_max = system_summary.get("cpu_usage", {}).get("max", 0)
            memory_max = system_summary.get("memory_usage", {}).get("max", 0)
            
            print(f"\n📊 System Resource Usage:")
            print(f"   • Peak CPU Usage: {cpu_max:.1f}%")
            print(f"   • Peak Memory Usage: {memory_max:.1f}%")
        
        # Test results summary
        print(f"\n🧪 Load Test Results:")
        for result in report.get("test_results", []):
            name = result["test_name"]
            users = result["concurrent_users"]
            rps = result["requests_per_second"]
            error_rate = result["error_rate"]
            avg_time = result["avg_response_time"]
            
            status = "🟢" if error_rate < 5 else "🟡" if error_rate < 15 else "🔴"
            print(f"   {status} {name} ({users} users): {rps:.1f} RPS, {avg_time:.3f}s avg, {error_rate:.1f}% errors")
        
        # Recommendations
        recommendations = report.get("recommendations", [])
        if recommendations:
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
        
        print(f"\n📁 Full stress test report saved to: stress_test_report.json")
        print("="*80 + "\n")

async def main():
    """Main function"""
    suite = StressTestSuite()
    
    def signal_handler(sig, frame):
        logger.info("Stress test interrupted")
        suite.monitoring_active = False
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        await suite.run_comprehensive_stress_tests()
    except Exception as e:
        logger.error(f"Stress testing failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())