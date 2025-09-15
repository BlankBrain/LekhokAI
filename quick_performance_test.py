#!/usr/bin/env python3
"""
Quick Performance Test for KarigorAI
Focused performance analysis with key metrics
"""

import asyncio
import aiohttp
import time
import json
import psutil
import requests
from concurrent.futures import ThreadPoolExecutor
import statistics
import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QuickPerformanceTest:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self.frontend_base = "http://localhost:3000"
        self.results = {
            "timestamp": time.time(),
            "system_info": self.get_system_info(),
            "api_tests": {},
            "frontend_tests": {},
            "database_tests": {},
            "story_generation_tests": {},
            "performance_score": 0,
            "recommendations": []
        }

    def get_system_info(self):
        """Get current system information"""
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        return {
            "cpu_count": psutil.cpu_count(),
            "memory_total_gb": round(memory.total / (1024**3), 2),
            "memory_used_gb": round(memory.used / (1024**3), 2),
            "memory_percent": memory.percent,
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "disk_used_gb": round(disk.used / (1024**3), 2),
            "disk_percent": disk.percent,
            "cpu_percent": psutil.cpu_percent(interval=1)
        }

    def test_api_endpoint(self, endpoint, method="GET", payload=None, iterations=5):
        """Test API endpoint performance"""
        logger.info(f"Testing {method} {endpoint}")
        
        url = f"{self.api_base}{endpoint}"
        response_times = []
        status_codes = []
        errors = []
        
        for i in range(iterations):
            start_time = time.time()
            try:
                if method == "GET":
                    response = requests.get(url, timeout=30)
                elif method == "POST":
                    response = requests.post(url, json=payload, timeout=30)
                
                response_time = time.time() - start_time
                response_times.append(response_time)
                status_codes.append(response.status_code)
                
                logger.info(f"  {i+1}/{iterations}: {response_time:.3f}s - {response.status_code}")
                
            except Exception as e:
                errors.append(str(e))
                logger.error(f"  {i+1}/{iterations}: Error - {e}")
        
        if response_times:
            return {
                "endpoint": endpoint,
                "method": method,
                "iterations": iterations,
                "success_rate": len(response_times) / iterations,
                "avg_response_time": statistics.mean(response_times),
                "min_response_time": min(response_times),
                "max_response_time": max(response_times),
                "median_response_time": statistics.median(response_times),
                "status_codes": status_codes,
                "errors": errors
            }
        else:
            return {
                "endpoint": endpoint,
                "method": method,
                "success_rate": 0,
                "errors": errors
            }

    def test_frontend_performance(self):
        """Test frontend performance"""
        logger.info("Testing frontend performance")
        
        start_time = time.time()
        try:
            response = requests.get(self.frontend_base, timeout=10)
            load_time = time.time() - start_time
            
            return {
                "success": True,
                "load_time": load_time,
                "status_code": response.status_code,
                "response_size": len(response.content),
                "response_time_score": "excellent" if load_time < 1 else "good" if load_time < 2 else "needs_improvement"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "load_time": time.time() - start_time
            }

    def test_story_generation(self):
        """Test story generation performance"""
        logger.info("Testing story generation")
        
        test_payload = {
            "story_idea": "A quick adventure story for performance testing",
            "character": "himu"
        }
        
        # Test single story generation
        single_test = self.test_api_endpoint("/generate", "POST", test_payload, 1)
        
        # Test with shorter payload for speed
        quick_payload = {
            "story_idea": "Quick test",
            "character": "himu"
        }
        
        quick_test = self.test_api_endpoint("/generate", "POST", quick_payload, 2)
        
        return {
            "single_generation": single_test,
            "quick_generations": quick_test
        }

    def test_database_performance(self):
        """Test database via API endpoints that use database"""
        logger.info("Testing database performance via API")
        
        # Test history endpoint (reads from database)
        history_test = self.test_api_endpoint("/history", "GET", iterations=3)
        
        # Test characters endpoint (reads from database)
        characters_test = self.test_api_endpoint("/characters", "GET", iterations=3)
        
        return {
            "history_read": history_test,
            "characters_read": characters_test
        }

    def calculate_performance_score(self):
        """Calculate overall performance score"""
        score = 100
        recommendations = []
        
        # API Performance (40% of total score)
        api_score = 100
        if "health" in self.results["api_tests"]:
            health_test = self.results["api_tests"]["health"]
            if health_test.get("avg_response_time", 1) > 0.5:
                api_score -= 20
                recommendations.append("Health endpoint response time > 500ms - optimize basic API responses")
        
        if "characters" in self.results["api_tests"]:
            chars_test = self.results["api_tests"]["characters"]
            if chars_test.get("avg_response_time", 1) > 1.0:
                api_score -= 15
                recommendations.append("Characters endpoint slow - consider caching character data")
        
        # Frontend Performance (20% of total score)
        frontend_score = 100
        frontend_test = self.results["frontend_tests"]
        if frontend_test.get("success"):
            if frontend_test.get("load_time", 10) > 3:
                frontend_score -= 50
                recommendations.append("Frontend load time > 3s - optimize bundle size and server-side rendering")
            elif frontend_test.get("load_time", 10) > 1.5:
                frontend_score -= 25
                recommendations.append("Frontend load time > 1.5s - consider performance optimizations")
        else:
            frontend_score = 0
            recommendations.append("Frontend failed to load - check Next.js configuration and dependencies")
        
        # Story Generation Performance (30% of total score)
        generation_score = 100
        if "story_generation_tests" in self.results:
            gen_tests = self.results["story_generation_tests"]
            if "single_generation" in gen_tests:
                single_gen = gen_tests["single_generation"]
                avg_time = single_gen.get("avg_response_time", 30)
                if avg_time > 10:
                    generation_score -= 50
                    recommendations.append("Story generation > 10s - optimize AI model calls and processing")
                elif avg_time > 5:
                    generation_score -= 25
                    recommendations.append("Story generation > 5s - consider response streaming or caching")
        
        # System Resources (10% of total score)
        system_score = 100
        system_info = self.results["system_info"]
        if system_info.get("memory_percent", 0) > 90:
            system_score -= 30
            recommendations.append("High memory usage - monitor for memory leaks")
        elif system_info.get("memory_percent", 0) > 80:
            system_score -= 15
            recommendations.append("Moderate memory usage - monitor resource consumption")
        
        if system_info.get("cpu_percent", 0) > 80:
            system_score -= 20
            recommendations.append("High CPU usage - optimize computational tasks")
        
        # Calculate weighted average
        overall_score = (
            api_score * 0.4 + 
            frontend_score * 0.2 + 
            generation_score * 0.3 + 
            system_score * 0.1
        )
        
        self.results["performance_score"] = round(overall_score, 1)
        self.results["component_scores"] = {
            "api": api_score,
            "frontend": frontend_score,
            "story_generation": generation_score,
            "system": system_score
        }
        self.results["recommendations"] = recommendations
        
        return overall_score, recommendations

    def run_quick_tests(self):
        """Run all performance tests quickly"""
        logger.info("🚀 Starting Quick Performance Tests for KarigorAI")
        
        # Test basic API endpoints (high priority)
        logger.info("📊 Testing Core API Endpoints")
        self.results["api_tests"]["health"] = self.test_api_endpoint("/health")
        self.results["api_tests"]["characters"] = self.test_api_endpoint("/characters")
        self.results["api_tests"]["history"] = self.test_api_endpoint("/history")
        self.results["api_tests"]["system_status"] = self.test_api_endpoint("/system/status")
        
        # Test frontend
        logger.info("🌐 Testing Frontend Performance")
        self.results["frontend_tests"] = self.test_frontend_performance()
        
        # Test database performance via API
        logger.info("🗄️ Testing Database Performance")
        self.results["database_tests"] = self.test_database_performance()
        
        # Test story generation (most important)
        logger.info("✨ Testing Story Generation Performance")
        self.results["story_generation_tests"] = self.test_story_generation()
        
        # Calculate performance score
        logger.info("📈 Calculating Performance Score")
        score, recommendations = self.calculate_performance_score()
        
        # Update system info at the end
        self.results["final_system_info"] = self.get_system_info()
        
        return self.results

    def print_summary(self):
        """Print performance test summary"""
        print("\n" + "="*80)
        print("KARIGORAI QUICK PERFORMANCE TEST RESULTS")
        print("="*80)
        
        score = self.results.get("performance_score", 0)
        print(f"🏆 Overall Performance Score: {score}/100")
        
        if score >= 90:
            print("🟢 Status: EXCELLENT - Production ready with optimal performance")
        elif score >= 80:
            print("🟡 Status: GOOD - Production ready with minor optimizations needed")
        elif score >= 70:
            print("🟠 Status: ACCEPTABLE - Some performance issues need attention")
        elif score >= 60:
            print("🔴 Status: POOR - Significant performance problems")
        else:
            print("⛔ Status: CRITICAL - Major performance issues")
        
        # Component scores
        print("\n📊 Component Scores:")
        component_scores = self.results.get("component_scores", {})
        for component, score in component_scores.items():
            status = "🟢" if score >= 90 else "🟡" if score >= 80 else "🟠" if score >= 70 else "🔴"
            print(f"   {status} {component.title()}: {score}/100")
        
        # Key metrics
        print("\n⚡ Key Performance Metrics:")
        
        # API response times
        api_tests = self.results.get("api_tests", {})
        if "health" in api_tests:
            health_time = api_tests["health"].get("avg_response_time", 0)
            print(f"   • Health endpoint: {health_time:.3f}s")
        
        if "characters" in api_tests:
            chars_time = api_tests["characters"].get("avg_response_time", 0)
            print(f"   • Characters endpoint: {chars_time:.3f}s")
        
        # Frontend load time
        frontend = self.results.get("frontend_tests", {})
        if frontend.get("success"):
            load_time = frontend.get("load_time", 0)
            print(f"   • Frontend load time: {load_time:.3f}s")
        
        # Story generation time
        story_tests = self.results.get("story_generation_tests", {})
        if "single_generation" in story_tests:
            single_gen = story_tests["single_generation"]
            gen_time = single_gen.get("avg_response_time", 0)
            print(f"   • Story generation time: {gen_time:.3f}s")
        
        # System resources
        system_info = self.results.get("system_info", {})
        print(f"   • Memory usage: {system_info.get('memory_percent', 0):.1f}%")
        print(f"   • CPU usage: {system_info.get('cpu_percent', 0):.1f}%")
        
        # Recommendations
        recommendations = self.results.get("recommendations", [])
        if recommendations:
            print("\n💡 Performance Recommendations:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
        
        print("\n📁 Full report saved to: quick_performance_report.json")
        print("="*80 + "\n")

def main():
    """Main function"""
    test = QuickPerformanceTest()
    
    try:
        results = test.run_quick_tests()
        
        # Save results
        with open('quick_performance_report.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        test.print_summary()
        
        return results
        
    except KeyboardInterrupt:
        logger.info("Performance testing interrupted by user")
        return None
    except Exception as e:
        logger.error(f"Performance testing failed: {e}")
        raise

if __name__ == "__main__":
    main()