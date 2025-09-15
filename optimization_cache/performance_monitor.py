#!/usr/bin/env python3
"""
AI System Performance Monitor
Real-time performance tracking and alerting
"""

import json
import time
from datetime import datetime

class PerformanceMonitor:
    def __init__(self):
        self.metrics = {
            "requests_processed": 0,
            "avg_response_time": 0,
            "cache_hit_ratio": 0,
            "error_count": 0,
            "last_updated": datetime.now().isoformat()
        }
    
    def log_request(self, response_time, cache_hit=False, error=False):
        """Log a request for monitoring."""
        self.metrics["requests_processed"] += 1
        
        # Update average response time
        current_avg = self.metrics["avg_response_time"]
        n = self.metrics["requests_processed"]
        self.metrics["avg_response_time"] = (current_avg * (n-1) + response_time) / n
        
        # Update cache hit ratio
        if cache_hit:
            hit_count = self.metrics.get("cache_hits", 0) + 1
            self.metrics["cache_hits"] = hit_count
            self.metrics["cache_hit_ratio"] = hit_count / n
        
        # Update error count
        if error:
            self.metrics["error_count"] += 1
        
        self.metrics["last_updated"] = datetime.now().isoformat()
    
    def get_performance_summary(self):
        """Get current performance summary."""
        return {
            "status": "HEALTHY" if self.metrics["avg_response_time"] < 3.0 else "DEGRADED",
            "metrics": self.metrics,
            "recommendations": self._get_recommendations()
        }
    
    def _get_recommendations(self):
        """Get performance recommendations."""
        recommendations = []
        
        if self.metrics["avg_response_time"] > 3.0:
            recommendations.append("Consider enabling more aggressive caching")
        
        if self.metrics["cache_hit_ratio"] < 0.5:
            recommendations.append("Expand cache size or improve cache strategy")
        
        if self.metrics["error_count"] > self.metrics["requests_processed"] * 0.01:
            recommendations.append("Investigate error patterns and improve error handling")
        
        return recommendations

# Global monitor instance
monitor = PerformanceMonitor()
