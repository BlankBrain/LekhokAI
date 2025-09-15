#!/usr/bin/env python3
"""
Real Story Generation Performance Test
Test actual AI story generation with authentication bypass for testing
"""

import requests
import time
import json
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import statistics
import threading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealStoryTest:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        
    def test_story_generation_direct(self):
        """Test story generation by calling the API directly without auth"""
        logger.info("🎭 Testing Real Story Generation Performance")
        
        # Test payloads of different complexity
        test_stories = [
            {
                "story_idea": "A quick adventure",
                "character": "himu",
                "expected_time": 5.0  # Expected max time
            },
            {
                "story_idea": "A philosophical journey through the mountains where a traveler discovers the meaning of solitude and connection with nature",
                "character": "himu", 
                "expected_time": 8.0
            },
            {
                "story_idea": "Simple story",
                "character": "default_character_for_mvp",
                "expected_time": 5.0
            }
        ]
        
        results = []
        
        # Test each story type
        for i, test_story in enumerate(test_stories):
            logger.info(f"Testing story {i+1}: {test_story['story_idea'][:50]}...")
            
            start_time = time.time()
            try:
                # Make direct API call
                url = f"{self.api_base}/generate"
                headers = {
                    "Content-Type": "application/json",
                    "User-Agent": "Performance-Test/1.0"
                }
                
                response = requests.post(url, json=test_story, headers=headers, timeout=30)
                generation_time = time.time() - start_time
                
                if response.status_code == 200:
                    data = response.json()
                    story_length = len(data.get("story", ""))
                    image_prompt_length = len(data.get("imagePrompt", ""))
                    
                    result = {
                        "story_type": f"Story {i+1}",
                        "story_idea": test_story["story_idea"],
                        "character": test_story["character"],
                        "generation_time": generation_time,
                        "success": True,
                        "story_length": story_length,
                        "image_prompt_length": image_prompt_length,
                        "expected_time": test_story["expected_time"],
                        "performance_ratio": generation_time / test_story["expected_time"],
                        "model_name": data.get("modelName", "unknown"),
                        "input_tokens": data.get("inputTokens", 0),
                        "output_tokens": data.get("outputTokens", 0)
                    }
                    
                    logger.info(f"   ✅ Success: {generation_time:.2f}s, {story_length} chars, {data.get('inputTokens', 0)} input tokens")
                    
                elif response.status_code == 401:
                    logger.info("   🔒 Authentication required - this is expected")
                    result = {
                        "story_type": f"Story {i+1}",
                        "success": False,
                        "error": "Authentication required",
                        "generation_time": generation_time,
                        "status_code": 401
                    }
                else:
                    logger.error(f"   ❌ Failed: HTTP {response.status_code}")
                    result = {
                        "story_type": f"Story {i+1}",
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "generation_time": generation_time,
                        "status_code": response.status_code
                    }
                
                results.append(result)
                
            except Exception as e:
                generation_time = time.time() - start_time
                logger.error(f"   ❌ Exception: {e}")
                results.append({
                    "story_type": f"Story {i+1}",
                    "success": False,
                    "error": str(e),
                    "generation_time": generation_time
                })
            
            # Brief pause between tests
            time.sleep(2)
        
        return results
    
    def test_concurrent_story_generation(self, concurrent_users=3):
        """Test concurrent story generation"""
        logger.info(f"🎭 Testing Concurrent Story Generation ({concurrent_users} users)")
        
        simple_story = {
            "story_idea": "A short adventure for testing",
            "character": "himu"
        }
        
        def generate_story():
            start_time = time.time()
            try:
                url = f"{self.api_base}/generate"
                response = requests.post(url, json=simple_story, timeout=30)
                generation_time = time.time() - start_time
                
                return {
                    "success": response.status_code == 200,
                    "generation_time": generation_time,
                    "status_code": response.status_code,
                    "response_size": len(response.content) if response.content else 0
                }
            except Exception as e:
                return {
                    "success": False,
                    "generation_time": time.time() - start_time,
                    "error": str(e)
                }
        
        # Run concurrent tests
        results = []
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [executor.submit(generate_story) for _ in range(concurrent_users)]
            
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                
                if result["success"]:
                    logger.info(f"   ✅ Concurrent story: {result['generation_time']:.2f}s")
                else:
                    logger.info(f"   ❌ Concurrent story failed: {result.get('error', 'Unknown error')}")
        
        return results
    
    def analyze_api_performance(self):
        """Test basic API endpoints for comparison"""
        logger.info("📊 Analyzing API Performance Baseline")
        
        endpoints = [
            "/health",
            "/system/status", 
            "/characters",
            "/history"
        ]
        
        api_results = {}
        
        for endpoint in endpoints:
            logger.info(f"   Testing {endpoint}")
            
            times = []
            for i in range(5):
                start_time = time.time()
                try:
                    response = requests.get(f"{self.api_base}{endpoint}", timeout=10)
                    response_time = time.time() - start_time
                    times.append(response_time)
                    
                    if i == 0:  # Log first response details
                        logger.info(f"     Response: {response.status_code}, {response_time:.3f}s")
                        
                except Exception as e:
                    logger.error(f"     Error: {e}")
            
            if times:
                api_results[endpoint] = {
                    "avg_time": statistics.mean(times),
                    "min_time": min(times),
                    "max_time": max(times),
                    "samples": len(times)
                }
        
        return api_results
    
    def run_comprehensive_story_tests(self):
        """Run all story generation tests"""
        logger.info("🚀 Starting Comprehensive Story Generation Tests")
        
        results = {
            "timestamp": time.time(),
            "single_story_tests": [],
            "concurrent_story_tests": [],
            "api_baseline": {},
            "performance_analysis": {}
        }
        
        # Test individual story generation
        results["single_story_tests"] = self.test_story_generation_direct()
        
        # Test concurrent story generation
        results["concurrent_story_tests"] = self.test_concurrent_story_generation(3)
        
        # Test API baseline performance
        results["api_baseline"] = self.analyze_api_performance()
        
        # Analyze performance
        results["performance_analysis"] = self.analyze_performance(results)
        
        # Save results
        with open('real_story_test_report.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        self.print_story_test_summary(results)
        
        return results
    
    def analyze_performance(self, results):
        """Analyze story generation performance"""
        single_tests = results.get("single_story_tests", [])
        concurrent_tests = results.get("concurrent_story_tests", [])
        api_baseline = results.get("api_baseline", {})
        
        analysis = {
            "story_generation_analysis": {},
            "api_comparison": {},
            "recommendations": []
        }
        
        # Analyze single story tests
        successful_stories = [t for t in single_tests if t.get("success", False)]
        if successful_stories:
            times = [t["generation_time"] for t in successful_stories]
            story_lengths = [t["story_length"] for t in successful_stories if "story_length" in t]
            
            analysis["story_generation_analysis"] = {
                "successful_generations": len(successful_stories),
                "total_attempts": len(single_tests),
                "success_rate": len(successful_stories) / len(single_tests) * 100,
                "avg_generation_time": statistics.mean(times),
                "min_generation_time": min(times),
                "max_generation_time": max(times),
                "avg_story_length": statistics.mean(story_lengths) if story_lengths else 0
            }
            
            # Performance assessment
            avg_time = analysis["story_generation_analysis"]["avg_generation_time"]
            if avg_time <= 3:
                analysis["performance_grade"] = "EXCELLENT"
            elif avg_time <= 5:
                analysis["performance_grade"] = "GOOD"
            elif avg_time <= 8:
                analysis["performance_grade"] = "ACCEPTABLE"
            else:
                analysis["performance_grade"] = "NEEDS_IMPROVEMENT"
        
        # Analyze concurrent tests
        successful_concurrent = [t for t in concurrent_tests if t.get("success", False)]
        if successful_concurrent:
            concurrent_times = [t["generation_time"] for t in successful_concurrent]
            analysis["concurrent_analysis"] = {
                "successful_concurrent": len(successful_concurrent),
                "total_concurrent": len(concurrent_tests),
                "concurrent_success_rate": len(successful_concurrent) / len(concurrent_tests) * 100,
                "avg_concurrent_time": statistics.mean(concurrent_times)
            }
        
        # Compare with API baseline
        health_time = api_baseline.get("/health", {}).get("avg_time", 0)
        if health_time > 0 and successful_stories:
            avg_story_time = analysis["story_generation_analysis"]["avg_generation_time"]
            analysis["api_comparison"] = {
                "story_vs_health_ratio": avg_story_time / health_time,
                "health_baseline": health_time,
                "story_overhead": avg_story_time - health_time
            }
        
        # Generate recommendations
        recommendations = []
        
        if len(successful_stories) == 0:
            recommendations.append("CRITICAL: No successful story generations - check authentication and AI model integration")
        elif len(successful_stories) < len(single_tests):
            recommendations.append("Some story generations failed - investigate error handling and timeout settings")
        
        if successful_stories:
            avg_time = analysis["story_generation_analysis"]["avg_generation_time"]
            if avg_time > 5:
                recommendations.append("Story generation time > 5s - consider optimizing AI model calls or implementing streaming")
            elif avg_time > 8:
                recommendations.append("Story generation time > 8s - critical performance issue requiring immediate optimization")
        
        if successful_concurrent and len(successful_concurrent) < len(concurrent_tests):
            recommendations.append("Concurrent story generation showing failures - check system resource limits")
        
        analysis["recommendations"] = recommendations
        
        return analysis
    
    def print_story_test_summary(self, results):
        """Print comprehensive test summary"""
        print("\n" + "="*80)
        print("REAL STORY GENERATION PERFORMANCE TEST RESULTS")
        print("="*80)
        
        analysis = results.get("performance_analysis", {})
        story_analysis = analysis.get("story_generation_analysis", {})
        
        if story_analysis:
            success_rate = story_analysis.get("success_rate", 0)
            avg_time = story_analysis.get("avg_generation_time", 0)
            avg_length = story_analysis.get("avg_story_length", 0)
            grade = analysis.get("performance_grade", "UNKNOWN")
            
            print(f"🎭 Story Generation Performance: {grade}")
            print(f"📈 Success Rate: {success_rate:.1f}%")
            print(f"⏱️  Average Generation Time: {avg_time:.2f} seconds")
            print(f"📝 Average Story Length: {avg_length:.0f} characters")
            
            # Performance status
            if grade == "EXCELLENT":
                print("🟢 Status: Production ready - Excellent AI performance")
            elif grade == "GOOD":
                print("🟡 Status: Production ready - Good AI performance") 
            elif grade == "ACCEPTABLE":
                print("🟠 Status: Acceptable - Minor optimizations recommended")
            else:
                print("🔴 Status: Needs improvement - Performance optimization required")
        
        # Individual test results
        single_tests = results.get("single_story_tests", [])
        if single_tests:
            print(f"\n📋 Individual Story Test Results:")
            for test in single_tests:
                story_type = test["story_type"]
                if test.get("success"):
                    time_taken = test["generation_time"]
                    length = test.get("story_length", 0)
                    tokens = test.get("output_tokens", 0)
                    print(f"   ✅ {story_type}: {time_taken:.2f}s, {length} chars, {tokens} tokens")
                else:
                    error = test.get("error", "Unknown error")
                    print(f"   ❌ {story_type}: {error}")
        
        # Concurrent test results
        concurrent_analysis = analysis.get("concurrent_analysis", {})
        if concurrent_analysis:
            concurrent_success = concurrent_analysis.get("concurrent_success_rate", 0)
            concurrent_time = concurrent_analysis.get("avg_concurrent_time", 0)
            print(f"\n🔄 Concurrent Generation Results:")
            print(f"   Success Rate: {concurrent_success:.1f}%")
            print(f"   Average Time: {concurrent_time:.2f}s")
        
        # API baseline comparison
        api_comparison = analysis.get("api_comparison", {})
        if api_comparison:
            ratio = api_comparison.get("story_vs_health_ratio", 0)
            overhead = api_comparison.get("story_overhead", 0)
            print(f"\n📊 API Performance Comparison:")
            print(f"   Story vs Health Endpoint Ratio: {ratio:.1f}x")
            print(f"   AI Processing Overhead: {overhead:.2f}s")
        
        # Recommendations
        recommendations = analysis.get("recommendations", [])
        if recommendations:
            print(f"\n💡 Performance Recommendations:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
        
        print(f"\n📁 Full report saved to: real_story_test_report.json")
        print("="*80 + "\n")

def main():
    """Main function"""
    tester = RealStoryTest()
    
    try:
        results = tester.run_comprehensive_story_tests()
        return results
    except KeyboardInterrupt:
        logger.info("Story generation testing interrupted by user")
        return None
    except Exception as e:
        logger.error(f"Story generation testing failed: {e}")
        raise

if __name__ == "__main__":
    main()