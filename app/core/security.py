import time
import re
from typing import Dict, Tuple
from app.core.config import settings

class IPRateLimiter:
    """
    An in-memory sliding-window rate limiter.
    Stores timestamps of requests for each client IP to prevent brute forcing and denial of service.
    """
    def __init__(self, requests_limit: int = 60, window_seconds: int = 60):
        self.limit = requests_limit
        self.window = window_seconds
        # Structure: { ip: [timestamp1, timestamp2, ...] }
        self.history: Dict[str, list] = {}

    def is_allowed(self, ip_address: str) -> Tuple[bool, int]:
        """
        Check if client IP is within rate limits.
        Returns:
            Tuple[bool, int]: (Is request allowed, Remaining requests before block)
        """
        now = time.time()
        cutoff = now - self.window
        
        # Initialize IP list if missing
        if ip_address not in self.history:
            self.history[ip_address] = []
            
        # Clean up older timestamps outside window
        self.history[ip_address] = [t for t in self.history[ip_address] if t > cutoff]
        
        # Check limit
        if len(self.history[ip_address]) < self.limit:
            self.history[ip_address].append(now)
            remaining = self.limit - len(self.history[ip_address])
            return True, remaining
        else:
            # Blocked
            return False, 0

# Global rate limiter instance (can load config limit from settings)
limiter = IPRateLimiter(requests_limit=settings.RATE_LIMIT_PER_MIN, window_seconds=60)

def sanitize_string(val: str) -> str:
    """
    Sanitizes string inputs to prevent HTML/Javascript injection attacks (XSS).
    Removes tags and strips text.
    """
    if not isinstance(val, str):
        return str(val)
    # Strip HTML tags
    clean = re.sub(r'<[^>]*>', '', val)
    # Strip non-alphanumeric/spaces or standard inputs selectively (keep standard words)
    # For safety: remove common scripting characters
    clean = clean.replace('javascript:', '').replace('script', '')
    return clean.strip()
