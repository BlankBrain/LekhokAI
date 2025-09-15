#!/bin/bash
# AI System Cache Manager
# Cleans old cache files and optimizes storage

CACHE_DIR="optimization_cache"

# Clean old story cache (keep last 100)
find "$CACHE_DIR/stories" -name "*.json" -type f | sort -r | tail -n +101 | xargs rm -f

# Clean old context cache (older than 1 hour) 
find "$CACHE_DIR/contexts" -name "*.pkl" -type f -mmin +60 -delete

# Clean old image cache (older than 24 hours)
find "$CACHE_DIR/images" -name "*.b64" -type f -mmin +1440 -delete

echo "Cache cleanup completed: $(date)"
