"""
Security middleware for Quiz Agent API.
Provides security headers, HTTPS enforcement, and rate limiting.
"""
from fastapi import Request, Response, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import time
from collections import defaultdict
from datetime import datetime, timedelta


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Add security headers to all responses.
    Helps prevent common web vulnerabilities.
    """
    
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        
        # Prevent clickjacking attacks
        response.headers["X-Frame-Options"] = "DENY"
        
        # Enable XSS filter in browsers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Enforce HTTPS for cookies
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # Control referrer information
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Content Security Policy - restrict resource loading
        # Allow CDN domains for Swagger UI and ReDoc documentation
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net https://fonts.googleapis.com blob:; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "img-src 'self' data: https: blob:; "
            "font-src 'self' https://fonts.gstatic.com; "
            "worker-src 'self' blob:; "
            "connect-src 'self' http://localhost:* https://*;"
        )
        
        # Permissions Policy - restrict browser features
        response.headers["Permissions-Policy"] = (
            "geolocation=(), microphone=(), camera=(), payment=()"
        )
        
        # Cache control for sensitive data
        if request.url.path.startswith("/api"):
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        
        return response


class HTTPSRedirectMiddleware(BaseHTTPMiddleware):
    """
    Redirect HTTP requests to HTTPS in production.
    Skip redirect for localhost/development.
    """
    
    def __init__(self, app: ASGIApp, https_only: bool = False):
        super().__init__(app)
        self.https_only = https_only
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Skip redirect for development
        if not self.https_only:
            return await call_next(request)
        
        # Check if request is already HTTPS or from localhost
        is_localhost = request.client.host in ["127.0.0.1", "localhost"]
        is_https = request.headers.get("x-forwarded-proto", "http") == "https"
        
        if is_localhost or is_https:
            return await call_next(request)
        
        # Redirect to HTTPS
        https_url = f"https://{request.headers.get('host', '')}{request.url.path}"
        if request.url.query:
            https_url += f"?{request.url.query}"
        
        return Response(
            content="",
            status_code=status.HTTP_301_MOVED_PERMANENTLY,
            headers={"Location": https_url}
        )


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware to prevent abuse and DoS attacks.
    Limits requests per IP address per time window.
    """
    
    def __init__(
        self,
        app: ASGIApp,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000,
    ):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        
        # Track requests: {ip: [(timestamp, count)]}
        self.minute_requests: dict[str, list] = defaultdict(list)
        self.hour_requests: dict[str, list] = defaultdict(list)
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Get client IP (handle proxied requests)
        client_ip = self._get_client_ip(request)
        
        # Skip rate limiting for health checks
        if request.url.path in ["/", "/health", "/settings"]:
            return await call_next(request)
        
        now = time.time()
        minute_ago = now - 60
        hour_ago = now - 3600
        
        # Clean old entries
        self.minute_requests[client_ip] = [
            t for t in self.minute_requests[client_ip] if t > minute_ago
        ]
        self.hour_requests[client_ip] = [
            t for t in self.hour_requests[client_ip] if t > hour_ago
        ]
        
        # Check rate limits
        if len(self.minute_requests[client_ip]) >= self.requests_per_minute:
            return self._rate_limit_response("Rate limit exceeded. Too many requests per minute.")
        
        if len(self.hour_requests[client_ip]) >= self.requests_per_hour:
            return self._rate_limit_response("Rate limit exceeded. Too many requests per hour.")
        
        # Record this request
        self.minute_requests[client_ip].append(now)
        self.hour_requests[client_ip].append(now)
        
        # Add rate limit headers to response
        response = await call_next(request)
        response.headers["X-RateLimit-Remaining-Minute"] = str(
            self.requests_per_minute - len(self.minute_requests[client_ip])
        )
        response.headers["X-RateLimit-Remaining-Hour"] = str(
            self.requests_per_hour - len(self.hour_requests[client_ip])
        )
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request, handling proxies."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
    
    def _rate_limit_response(self, detail: str) -> JSONResponse:
        """Return 429 Too Many Requests response."""
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": detail},
            headers={"Retry-After": "60"}
        )


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """
    Validate incoming requests for security.
    Checks for malicious patterns in request data.
    """
    
    # Patterns that might indicate XSS or injection attacks
    DANGEROUS_PATTERNS = [
        r"<script[^>]*>",
        r"javascript:",
        r"on\w+\s*=",
        r"<iframe[^>]*>",
        r"<object[^>]*>",
        r"<embed[^>]*>",
    ]
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Validate query parameters
        for key, value in request.query_params.items():
            if self._contains_dangerous_pattern(value):
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"detail": f"Invalid characters in query parameter: {key}"}
                )
        
        # Validate path parameters
        for key, value in request.path_params.items():
            if isinstance(value, str) and self._contains_dangerous_pattern(value):
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"detail": f"Invalid characters in path parameter: {key}"}
                )
        
        return await call_next(request)
    
    def _contains_dangerous_pattern(self, value: str) -> bool:
        """Check if string contains potentially dangerous patterns."""
        import re
        value_lower = value.lower()
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, value_lower, re.IGNORECASE):
                return True
        return False
