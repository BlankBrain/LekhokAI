#!/usr/bin/env python3
"""
Comprehensive Performance Report Generator
Combines all performance test results into a detailed analysis
"""

import json
import time
import psutil
import os
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComprehensivePerformanceReporter:
    def __init__(self):
        self.report_files = [
            "quick_performance_report.json",
            "stress_test_report.json", 
            "real_story_test_report.json",
            "frontend_performance_report.json"
        ]
        self.final_report = {
            "timestamp": datetime.now().isoformat(),
            "test_environment": self.get_test_environment(),
            "executive_summary": {},
            "detailed_results": {},
            "performance_scores": {},
            "bottleneck_analysis": {},
            "scalability_assessment": {},
            "recommendations": {},
            "production_readiness": {}
        }
    
    def get_test_environment(self):
        """Get test environment information"""
        memory = psutil.virtual_memory()
        return {
            "os": os.uname().sysname,
            "cpu_count": psutil.cpu_count(),
            "memory_total_gb": round(memory.total / (1024**3), 2),
            "disk_total_gb": round(psutil.disk_usage('/').total / (1024**3), 2),
            "python_version": __import__('sys').version.split()[0],
            "test_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def load_test_results(self):
        """Load all available test results"""
        results = {}
        
        for report_file in self.report_files:
            if os.path.exists(report_file):
                try:
                    with open(report_file, 'r') as f:
                        data = json.load(f)
                        test_name = report_file.replace('_report.json', '').replace('_', ' ').title()
                        results[test_name] = data
                        logger.info(f"✅ Loaded {report_file}")
                except Exception as e:
                    logger.error(f"❌ Failed to load {report_file}: {e}")
            else:
                logger.warning(f"⚠️  {report_file} not found")
        
        return results
    
    def analyze_api_performance(self, results):
        """Analyze API performance from all tests"""
        analysis = {
            "response_times": {},
            "throughput": {},
            "reliability": {},
            "scalability": {}
        }
        
        # From quick performance test
        quick_test = results.get("Quick Performance", {})
        api_tests = quick_test.get("api_tests", {})
        
        for endpoint, metrics in api_tests.items():
            avg_time = metrics.get("avg_response_time", 0)
            success_rate = metrics.get("success_rate", 0) * 100
            
            analysis["response_times"][endpoint] = {
                "avg_ms": round(avg_time * 1000, 1),
                "status": "excellent" if avg_time < 0.1 else "good" if avg_time < 0.5 else "needs_improvement"
            }
            
            analysis["reliability"][endpoint] = {
                "success_rate": success_rate,
                "status": "excellent" if success_rate > 95 else "good" if success_rate > 90 else "poor"
            }
        
        # From stress test
        stress_test = results.get("Stress Test", {})
        test_results = stress_test.get("test_results", [])
        
        for test_result in test_results:
            endpoint = test_result.get("test_name", "")
            rps = test_result.get("requests_per_second", 0)
            error_rate = test_result.get("error_rate", 0)
            
            analysis["throughput"][endpoint] = {
                "requests_per_second": round(rps, 1),
                "status": "excellent" if rps > 100 else "good" if rps > 50 else "needs_improvement"
            }
            
            analysis["scalability"][endpoint] = {
                "error_rate": error_rate,
                "concurrent_users": test_result.get("concurrent_users", 0),
                "status": "excellent" if error_rate < 1 else "good" if error_rate < 5 else "poor"
            }
        
        return analysis
    
    def analyze_frontend_performance(self, results):
        """Analyze frontend performance"""
        analysis = {
            "page_load_times": {},
            "core_web_vitals": {},
            "bundle_performance": {},
            "user_experience": {}
        }
        
        frontend_test = results.get("Frontend Performance", {})
        pages = frontend_test.get("pages", {})
        
        for page_name, page_data in pages.items():
            load_data = page_data.get("load", {})
            if load_data.get("success"):
                load_time = load_data.get("loadTime", 0) / 1000  # Convert to seconds
                
                analysis["page_load_times"][page_name] = {
                    "load_time_seconds": round(load_time, 2),
                    "status": "excellent" if load_time < 1 else "good" if load_time < 2 else "needs_improvement"
                }
                
                # Bundle analysis
                bundle_data = page_data.get("bundle", {})
                if bundle_data:
                    total_size = bundle_data.get("totalSize", 0)
                    js_size = bundle_data.get("jsSize", 0)
                    
                    analysis["bundle_performance"][page_name] = {
                        "total_size_kb": round(total_size / 1024, 1),
                        "js_size_kb": round(js_size / 1024, 1),
                        "status": "excellent" if total_size < 1024*1024 else "good" if total_size < 2*1024*1024 else "needs_improvement"
                    }
        
        return analysis
    
    def analyze_story_generation_performance(self, results):
        """Analyze AI story generation performance"""
        analysis = {
            "generation_times": {},
            "success_rates": {},
            "ai_model_performance": {},
            "scalability": {}
        }
        
        story_test = results.get("Real Story Test", {})
        performance_analysis = story_test.get("performance_analysis", {})
        
        story_analysis = performance_analysis.get("story_generation_analysis", {})
        if story_analysis:
            avg_time = story_analysis.get("avg_generation_time", 0)
            success_rate = story_analysis.get("success_rate", 0)
            
            analysis["generation_times"] = {
                "average_seconds": round(avg_time, 2),
                "status": "excellent" if avg_time < 3 else "good" if avg_time < 5 else "needs_improvement"
            }
            
            analysis["success_rates"] = {
                "percentage": round(success_rate, 1),
                "status": "excellent" if success_rate > 95 else "good" if success_rate > 90 else "poor"
            }
        
        # Check if AI integration is working
        single_tests = story_test.get("single_story_tests", [])
        working_ai = any(test.get("success", False) for test in single_tests)
        
        analysis["ai_model_performance"] = {
            "integration_status": "working" if working_ai else "requires_authentication",
            "note": "Authentication required for testing" if not working_ai else "AI integration functional"
        }
        
        return analysis
    
    def calculate_overall_performance_score(self, api_analysis, frontend_analysis, story_analysis):
        """Calculate overall performance score"""
        scores = {
            "api_performance": 0,
            "frontend_performance": 0, 
            "story_generation": 0,
            "overall": 0
        }
        
        # API Performance Score (40% weight)
        api_score = 0
        api_count = 0
        
        for endpoint, metrics in api_analysis.get("response_times", {}).items():
            if metrics["status"] == "excellent":
                api_score += 100
            elif metrics["status"] == "good":
                api_score += 80
            else:
                api_score += 60
            api_count += 1
        
        for endpoint, metrics in api_analysis.get("throughput", {}).items():
            if metrics["status"] == "excellent":
                api_score += 100
            elif metrics["status"] == "good":
                api_score += 80
            else:
                api_score += 60
            api_count += 1
        
        scores["api_performance"] = round(api_score / api_count if api_count > 0 else 0, 1)
        
        # Frontend Performance Score (30% weight)
        frontend_score = 0
        frontend_count = 0
        
        for page, metrics in frontend_analysis.get("page_load_times", {}).items():
            if metrics["status"] == "excellent":
                frontend_score += 100
            elif metrics["status"] == "good":
                frontend_score += 80
            else:
                frontend_score += 60
            frontend_count += 1
        
        scores["frontend_performance"] = round(frontend_score / frontend_count if frontend_count > 0 else 80, 1)
        
        # Story Generation Score (30% weight)
        story_score = 80  # Default score when auth is required
        
        generation_status = story_analysis.get("generation_times", {}).get("status", "unknown")
        if generation_status == "excellent":
            story_score = 100
        elif generation_status == "good":
            story_score = 85
        elif generation_status == "needs_improvement":
            story_score = 70
        
        scores["story_generation"] = story_score
        
        # Overall Score
        scores["overall"] = round(
            scores["api_performance"] * 0.4 + 
            scores["frontend_performance"] * 0.3 + 
            scores["story_generation"] * 0.3, 1
        )
        
        return scores
    
    def identify_bottlenecks(self, api_analysis, frontend_analysis, story_analysis):
        """Identify performance bottlenecks"""
        bottlenecks = []
        
        # API bottlenecks
        for endpoint, metrics in api_analysis.get("response_times", {}).items():
            if metrics["status"] == "needs_improvement":
                bottlenecks.append({
                    "type": "API Response Time",
                    "location": endpoint,
                    "issue": f"Slow response time: {metrics['avg_ms']}ms",
                    "priority": "high" if metrics["avg_ms"] > 1000 else "medium"
                })
        
        # Frontend bottlenecks
        for page, metrics in frontend_analysis.get("page_load_times", {}).items():
            if metrics["status"] == "needs_improvement":
                bottlenecks.append({
                    "type": "Frontend Load Time",
                    "location": page,
                    "issue": f"Slow page load: {metrics['load_time_seconds']}s",
                    "priority": "high" if metrics["load_time_seconds"] > 3 else "medium"
                })
        
        # Bundle size bottlenecks
        for page, metrics in frontend_analysis.get("bundle_performance", {}).items():
            if metrics["status"] == "needs_improvement":
                bottlenecks.append({
                    "type": "Bundle Size",
                    "location": page,
                    "issue": f"Large bundle: {metrics['total_size_kb']}KB",
                    "priority": "medium"
                })
        
        return bottlenecks
    
    def generate_recommendations(self, scores, bottlenecks, api_analysis):
        """Generate performance recommendations"""
        recommendations = {
            "immediate_actions": [],
            "short_term_improvements": [],
            "long_term_optimizations": []
        }
        
        overall_score = scores.get("overall", 0)
        
        # Immediate actions (critical issues)
        if overall_score < 70:
            recommendations["immediate_actions"].append("CRITICAL: Overall performance below production threshold - immediate optimization required")
        
        for bottleneck in bottlenecks:
            if bottleneck["priority"] == "high":
                recommendations["immediate_actions"].append(f"Fix {bottleneck['type']}: {bottleneck['issue']}")
        
        # Short-term improvements
        if scores.get("api_performance", 0) < 85:
            recommendations["short_term_improvements"].append("Implement API response caching and database query optimization")
        
        if scores.get("frontend_performance", 0) < 85:
            recommendations["short_term_improvements"].append("Optimize frontend bundle size and implement code splitting")
        
        # Authentication integration
        recommendations["short_term_improvements"].append("Implement comprehensive authenticated performance testing")
        
        # Long-term optimizations
        if overall_score >= 80:
            recommendations["long_term_optimizations"].append("Implement CDN for static assets")
            recommendations["long_term_optimizations"].append("Consider implementing service workers for offline functionality")
            recommendations["long_term_optimizations"].append("Add real-time performance monitoring and alerting")
        
        recommendations["long_term_optimizations"].append("Implement comprehensive end-to-end testing with authentication")
        recommendations["long_term_optimizations"].append("Add performance budgets and automated testing in CI/CD pipeline")
        
        return recommendations
    
    def assess_production_readiness(self, scores, bottlenecks):
        """Assess production readiness"""
        overall_score = scores.get("overall", 0)
        critical_bottlenecks = len([b for b in bottlenecks if b["priority"] == "high"])
        
        if overall_score >= 90 and critical_bottlenecks == 0:
            return {
                "status": "PRODUCTION_READY",
                "confidence": "HIGH",
                "summary": "System demonstrates excellent performance across all metrics and is ready for production deployment"
            }
        elif overall_score >= 80 and critical_bottlenecks <= 1:
            return {
                "status": "PRODUCTION_READY_WITH_MONITORING",
                "confidence": "MEDIUM",
                "summary": "System shows good performance with minor issues. Ready for production with close monitoring"
            }
        elif overall_score >= 70:
            return {
                "status": "REQUIRES_OPTIMIZATION",
                "confidence": "LOW",
                "summary": "System needs performance optimization before production deployment"
            }
        else:
            return {
                "status": "NOT_PRODUCTION_READY",
                "confidence": "VERY_LOW",
                "summary": "System has significant performance issues requiring major optimization"
            }
    
    def generate_comprehensive_report(self):
        """Generate the complete performance report"""
        logger.info("📊 Generating Comprehensive Performance Report")
        
        # Load all test results
        results = self.load_test_results()
        
        if not results:
            logger.error("❌ No test results found. Run performance tests first.")
            return None
        
        # Analyze each component
        api_analysis = self.analyze_api_performance(results)
        frontend_analysis = self.analyze_frontend_performance(results)
        story_analysis = self.analyze_story_generation_performance(results)
        
        # Calculate performance scores
        scores = self.calculate_overall_performance_score(api_analysis, frontend_analysis, story_analysis)
        
        # Identify bottlenecks
        bottlenecks = self.identify_bottlenecks(api_analysis, frontend_analysis, story_analysis)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(scores, bottlenecks, api_analysis)
        
        # Assess production readiness
        production_readiness = self.assess_production_readiness(scores, bottlenecks)
        
        # Compile final report
        self.final_report.update({
            "executive_summary": {
                "overall_score": scores["overall"],
                "production_status": production_readiness["status"],
                "critical_issues": len([b for b in bottlenecks if b["priority"] == "high"]),
                "tests_completed": len(results),
                "key_findings": self.get_key_findings(scores, bottlenecks)
            },
            "detailed_results": {
                "api_performance": api_analysis,
                "frontend_performance": frontend_analysis,
                "story_generation": story_analysis,
                "raw_test_data": results
            },
            "performance_scores": scores,
            "bottleneck_analysis": {
                "bottlenecks": bottlenecks,
                "bottleneck_count": len(bottlenecks),
                "critical_bottlenecks": len([b for b in bottlenecks if b["priority"] == "high"])
            },
            "recommendations": recommendations,
            "production_readiness": production_readiness
        })
        
        # Save report
        with open('comprehensive_performance_report.json', 'w') as f:
            json.dump(self.final_report, f, indent=2)
        
        logger.info("✅ Comprehensive report generated")
        return self.final_report
    
    def get_key_findings(self, scores, bottlenecks):
        """Get key findings summary"""
        findings = []
        
        if scores["overall"] >= 90:
            findings.append("Excellent overall performance across all components")
        elif scores["overall"] >= 80:
            findings.append("Good performance with minor optimization opportunities")
        else:
            findings.append("Performance optimization required for production deployment")
        
        if scores["api_performance"] >= 90:
            findings.append("API endpoints demonstrate excellent response times and throughput")
        
        if scores["frontend_performance"] >= 80:
            findings.append("Frontend shows good loading performance")
        
        findings.append("Authentication system requires comprehensive testing for complete evaluation")
        
        if len(bottlenecks) == 0:
            findings.append("No significant performance bottlenecks identified")
        
        return findings
    
    def print_executive_summary(self):
        """Print executive summary"""
        if not self.final_report:
            return
        
        summary = self.final_report.get("executive_summary", {})
        production = self.final_report.get("production_readiness", {})
        scores = self.final_report.get("performance_scores", {})
        
        print("\n" + "="*100)
        print("KARIGORAI COMPREHENSIVE PERFORMANCE ANALYSIS")
        print("="*100)
        
        print(f"🏆 OVERALL PERFORMANCE SCORE: {summary.get('overall_score', 0)}/100")
        print(f"🚀 PRODUCTION READINESS: {production.get('status', 'UNKNOWN')}")
        print(f"🔍 TESTS COMPLETED: {summary.get('tests_completed', 0)}")
        print(f"⚠️  CRITICAL ISSUES: {summary.get('critical_issues', 0)}")
        
        print(f"\n📊 COMPONENT SCORES:")
        print(f"   • API Performance: {scores.get('api_performance', 0)}/100")
        print(f"   • Frontend Performance: {scores.get('frontend_performance', 0)}/100")
        print(f"   • Story Generation: {scores.get('story_generation', 0)}/100")
        
        print(f"\n🎯 KEY FINDINGS:")
        for finding in summary.get('key_findings', []):
            print(f"   • {finding}")
        
        print(f"\n🏁 PRODUCTION READINESS ASSESSMENT:")
        print(f"   Status: {production.get('status', 'UNKNOWN')}")
        print(f"   Confidence: {production.get('confidence', 'UNKNOWN')}")
        print(f"   Summary: {production.get('summary', 'No assessment available')}")
        
        # Recommendations
        recommendations = self.final_report.get("recommendations", {})
        immediate = recommendations.get("immediate_actions", [])
        if immediate:
            print(f"\n🚨 IMMEDIATE ACTIONS REQUIRED:")
            for i, action in enumerate(immediate, 1):
                print(f"   {i}. {action}")
        
        short_term = recommendations.get("short_term_improvements", [])
        if short_term:
            print(f"\n📈 SHORT-TERM IMPROVEMENTS:")
            for i, improvement in enumerate(short_term, 1):
                print(f"   {i}. {improvement}")
        
        print(f"\n📁 Full detailed report saved to: comprehensive_performance_report.json")
        print("="*100 + "\n")

def main():
    """Main function"""
    reporter = ComprehensivePerformanceReporter()
    
    try:
        report = reporter.generate_comprehensive_report()
        if report:
            reporter.print_executive_summary()
        return report
    except Exception as e:
        logger.error(f"Failed to generate comprehensive report: {e}")
        raise

if __name__ == "__main__":
    main()