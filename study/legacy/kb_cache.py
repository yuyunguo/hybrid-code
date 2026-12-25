"""
Knowledge Base Cache for Performance Optimization

This module provides caching for the large KB (74,874 codes) to avoid
reloading it on every EnhancedAgentAuditor initialization.

Performance improvements:
1. In-memory cache: Reduces KB load time from 5-10 seconds to <1ms for subsequent loads
2. Binary serialization: Uses pickle format for 2-3x faster loading than JSON

Binary cache format:
- Automatically creates .pkl file alongside .json file
- First load: Reads JSON, creates binary cache
- Subsequent loads: Reads binary cache (much faster)
- Falls back to JSON if binary cache unavailable
"""

import json
import os
import pickle
from typing import Dict, Optional
from threading import Lock

# Global cache with thread safety
_kb_cache: Dict[str, Dict] = {}
_cache_lock = Lock()
_cache_file_path: Optional[str] = None


def _get_binary_cache_path(json_path: str) -> str:
    """Get path for binary cache file."""
    return json_path.replace('.json', '.pkl')


def _load_from_json(json_path: str) -> Dict[str, Dict]:
    """Load KB from JSON file."""
    with open(json_path, 'r', encoding='utf-8') as f:
        rules_list = json.load(f)
        return {r['code']: r for r in rules_list}


def _load_from_binary(binary_path: str) -> Optional[Dict[str, Dict]]:
    """Load KB from binary pickle file."""
    try:
        with open(binary_path, 'rb') as f:
            return pickle.load(f)
    except (FileNotFoundError, pickle.UnpicklingError, EOFError):
        return None


def _save_binary_cache(kb_dict: Dict[str, Dict], binary_path: str):
    """Save KB to binary cache file."""
    try:
        with open(binary_path, 'wb') as f:
            pickle.dump(kb_dict, f, protocol=pickle.HIGHEST_PROTOCOL)
    except Exception as e:
        # Don't fail if cache write fails - JSON is still available
        print(f"[KB_CACHE] ⚠️ Failed to write binary cache: {e}")


def get_cached_kb(rules_path: str) -> Dict[str, Dict]:
    """
    Get KB from cache or load from file if not cached.
    
    This function uses a multi-tier caching strategy:
    1. In-memory cache (fastest, <1ms)
    2. Binary cache file (.pkl, 2-3x faster than JSON)
    3. JSON file (slowest, but always available)
    
    Binary cache is automatically created on first load for faster subsequent loads.
    
    Args:
        rules_path: Path to KB JSON file
        
    Returns:
        Dictionary mapping code to KB entry
    """
    global _kb_cache, _cache_file_path
    
    # Normalize path for cache key
    normalized_path = os.path.abspath(rules_path)
    
    with _cache_lock:
        # Tier 1: Check in-memory cache
        if normalized_path in _kb_cache:
            return _kb_cache[normalized_path]
        
        # Find the actual file path
        if not os.path.exists(normalized_path):
            base_dir = os.path.dirname(os.path.abspath(__file__))
            src_path = os.path.join(base_dir, "icd10_rules.json")
            if os.path.exists(src_path):
                normalized_path = os.path.abspath(src_path)
            else:
                parent_dir = os.path.dirname(base_dir)
                src_path = os.path.join(parent_dir, "src", "icd10_rules.json")
                if os.path.exists(src_path):
                    normalized_path = os.path.abspath(src_path)
        
        if not os.path.exists(normalized_path):
            print(f"[KB_CACHE] ⚠️ Rules file not found: {normalized_path}")
            return {}
        
        # Tier 2: Try binary cache first (faster than JSON)
        binary_path = _get_binary_cache_path(normalized_path)
        kb_dict = _load_from_binary(binary_path)
        
        if kb_dict is not None:
            # Check if binary cache is newer than JSON (or JSON doesn't exist)
            if os.path.exists(normalized_path):
                json_mtime = os.path.getmtime(normalized_path)
                if os.path.exists(binary_path):
                    binary_mtime = os.path.getmtime(binary_path)
                    if binary_mtime >= json_mtime:
                        # Binary cache is up to date
                        _kb_cache[normalized_path] = kb_dict
                        _cache_file_path = normalized_path
                        return kb_dict
                    # Binary cache is outdated, regenerate it
                    print(f"[KB_CACHE] Binary cache outdated, regenerating...")
        
        # Tier 3: Load from JSON (slowest, but always available)
        try:
            kb_dict = _load_from_json(normalized_path)
            
            # Save to binary cache for next time
            _save_binary_cache(kb_dict, binary_path)
            
            # Cache in memory
            _kb_cache[normalized_path] = kb_dict
            _cache_file_path = normalized_path
            
            return kb_dict
            
        except Exception as e:
            print(f"[KB_CACHE] ⚠️ Failed to load rules: {e}")
            return {}


def clear_cache():
    """Clear the KB cache (useful for testing or when KB is updated)."""
    global _kb_cache
    with _cache_lock:
        _kb_cache.clear()


def clear_binary_cache(rules_path: str = None):
    """
    Clear binary cache file(s).
    
    Args:
        rules_path: Path to JSON file (if None, clears all .pkl files in src/)
    """
    if rules_path:
        binary_path = _get_binary_cache_path(rules_path)
        if os.path.exists(binary_path):
            os.remove(binary_path)
            print(f"[KB_CACHE] Cleared binary cache: {binary_path}")
    else:
        # Clear all .pkl files in src directory
        base_dir = os.path.dirname(os.path.abspath(__file__))
        for file in os.listdir(base_dir):
            if file.endswith('.pkl'):
                os.remove(os.path.join(base_dir, file))
                print(f"[KB_CACHE] Cleared binary cache: {file}")


def get_cache_info() -> Dict:
    """Get information about the cache."""
    global _kb_cache, _cache_file_path
    with _cache_lock:
        info = {
            "cached_files": list(_kb_cache.keys()),
            "cache_size": sum(len(kb) for kb in _kb_cache.values()),
            "current_file": _cache_file_path
        }
        
        # Check for binary cache files
        if _cache_file_path:
            binary_path = _get_binary_cache_path(_cache_file_path)
            if os.path.exists(binary_path):
                info["binary_cache_exists"] = True
                info["binary_cache_size_mb"] = os.path.getsize(binary_path) / 1024 / 1024
            else:
                info["binary_cache_exists"] = False
        
        return info
