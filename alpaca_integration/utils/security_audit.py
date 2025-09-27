"""
Security audit and penetration testing utilities for the Alpaca paper trading integration.
"""
import os
import re
import logging
import secrets
import hashlib
import base64
from typing import Dict, List, Any, Optional, Set, Tuple
import json
import ssl
import socket
from datetime import datetime, timedelta

import requests
from fastapi import Request, Response
from fastapi.security import APIKeyHeader
from jose import jwt
from passlib.context import CryptContext

from ..config import settings

logger = logging.getLogger(__name__)

class SecurityAuditor:
    """
    Security audit and penetration testing utilities.
    Implements security checks, vulnerability scanning, and secure coding practices.
    """
    
    def __init__(self):
        """Initialize security auditor."""
        # Password hashing
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # JWT settings
        self.jwt_secret = os.environ.get("JWT_SECRET", settings.API_KEY)
        self.jwt_algorithm = "HS256"
        self.jwt_expiration = 30  # minutes
        
        # Security check results
        self.security_checks = {}
        
        logger.info("Security auditor initialized")
    
    def run_security_audit(self) -> Dict[str, Any]:
        """
        Run comprehensive security audit
        
        Returns:
            Audit results
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "checks": {}
        }
        
        # API key security
        results["checks"]["api_key_security"] = self.check_api_key_security()
        
        # Environment variables
        results["checks"]["environment_variables"] = self.check_environment_variables()
        
        # Dependency vulnerabilities
        results["checks"]["dependencies"] = self.check_dependencies()
        
        # SSL/TLS configuration
        results["checks"]["ssl_tls"] = self.check_ssl_tls()
        
        # Input validation
        results["checks"]["input_validation"] = self.check_input_validation()
        
        # Authentication and authorization
        results["checks"]["auth"] = self.check_authentication()
        
        # Rate limiting
        results["checks"]["rate_limiting"] = self.check_rate_limiting()
        
        # CORS configuration
        results["checks"]["cors"] = self.check_cors()
        
        # Logging and monitoring
        results["checks"]["logging"] = self.check_logging()
        
        # Calculate overall score
        total_score = 0
        max_score = 0
        
        for check_name, check_result in results["checks"].items():
            if "score" in check_result:
                total_score += check_result["score"]
                max_score += 10  # Each check has max score of 10
        
        results["overall_score"] = round(total_score / max_score * 100) if max_score > 0 else 0
        results["risk_level"] = self._get_risk_level(results["overall_score"])
        
        # Store results
        self.security_checks = results
        
        return results
    
    def check_api_key_security(self) -> Dict[str, Any]:
        """
        Check API key security
        
        Returns:
            Check results
        """
        results = {
            "name": "API Key Security",
            "issues": [],
            "recommendations": []
        }
        
        # Check API key length
        api_key = settings.API_KEY
        if not api_key:
            results["issues"].append("API key is not set")
            results["recommendations"].append("Set a strong API key in environment variables")
            results["score"] = 0
            return results
        
        if len(api_key) < 32:
            results["issues"].append("API key is too short")
            results["recommendations"].append("Use an API key with at least 32 characters")
        
        # Check API key entropy
        entropy = self._calculate_entropy(api_key)
        if entropy < 4.0:
            results["issues"].append("API key has low entropy")
            results["recommendations"].append("Use a more random API key with higher entropy")
        
        # Check if API key is stored securely
        if "API_KEY" in os.environ:
            # Good: stored in environment variable
            pass
        else:
            results["issues"].append("API key may be hardcoded")
            results["recommendations"].append("Store API key in environment variables")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_environment_variables(self) -> Dict[str, Any]:
        """
        Check environment variables security
        
        Returns:
            Check results
        """
        results = {
            "name": "Environment Variables",
            "issues": [],
            "recommendations": []
        }
        
        # Check if sensitive variables are set
        required_vars = ["ALPACA_API_KEY", "ALPACA_API_SECRET"]
        missing_vars = [var for var in required_vars if not os.environ.get(var)]
        
        if missing_vars:
            results["issues"].append(f"Missing environment variables: {', '.join(missing_vars)}")
            results["recommendations"].append("Set all required environment variables")
        
        # Check for .env file
        if os.path.exists(".env"):
            # Check .env file permissions
            try:
                import stat
                env_stat = os.stat(".env")
                if env_stat.st_mode & stat.S_IROTH:
                    results["issues"].append(".env file is readable by others")
                    results["recommendations"].append("Restrict .env file permissions")
            except Exception:
                pass
            
            # Check if .env is in .gitignore
            gitignore_exists = os.path.exists(".gitignore")
            if gitignore_exists:
                with open(".gitignore", "r") as f:
                    gitignore_content = f.read()
                    if ".env" not in gitignore_content:
                        results["issues"].append(".env file is not in .gitignore")
                        results["recommendations"].append("Add .env to .gitignore")
            else:
                results["issues"].append("No .gitignore file found")
                results["recommendations"].append("Create .gitignore and add .env to it")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_dependencies(self) -> Dict[str, Any]:
        """
        Check dependencies for vulnerabilities
        
        Returns:
            Check results
        """
        results = {
            "name": "Dependencies",
            "issues": [],
            "recommendations": []
        }
        
        # Check if requirements.txt exists
        if not os.path.exists("requirements.txt"):
            results["issues"].append("No requirements.txt file found")
            results["recommendations"].append("Create requirements.txt with pinned dependencies")
            results["score"] = 5
            return results
        
        # Read requirements.txt
        with open("requirements.txt", "r") as f:
            requirements = f.read().splitlines()
        
        # Check for pinned versions
        unpinned = []
        for req in requirements:
            if req and not req.startswith("#"):
                if "==" not in req and ">=" not in req and "<=" not in req:
                    unpinned.append(req)
        
        if unpinned:
            results["issues"].append(f"Unpinned dependencies: {', '.join(unpinned)}")
            results["recommendations"].append("Pin all dependencies to specific versions")
        
        # Check for known vulnerable packages
        # This is a simplified check - in a real implementation, you would use a vulnerability database
        vulnerable_packages = {
            "requests<2.26.0": "SSRF vulnerability",
            "cryptography<3.3.2": "Security vulnerabilities",
            "pyjwt<2.0.0": "Authentication bypass",
            "urllib3<1.26.5": "SSRF vulnerability"
        }
        
        found_vulnerabilities = []
        for req in requirements:
            if req and not req.startswith("#"):
                for vuln_pkg, vuln_desc in vulnerable_packages.items():
                    pkg_name = vuln_pkg.split("<")[0]
                    if req.startswith(pkg_name):
                        try:
                            pkg_version = req.split("==")[1]
                            vuln_version = vuln_pkg.split("<")[1]
                            if pkg_version < vuln_version:
                                found_vulnerabilities.append(f"{req}: {vuln_desc}")
                        except IndexError:
                            # Can't determine version
                            pass
        
        if found_vulnerabilities:
            results["issues"].append(f"Vulnerable packages: {', '.join(found_vulnerabilities)}")
            results["recommendations"].append("Update vulnerable packages to secure versions")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_ssl_tls(self) -> Dict[str, Any]:
        """
        Check SSL/TLS configuration
        
        Returns:
            Check results
        """
        results = {
            "name": "SSL/TLS Configuration",
            "issues": [],
            "recommendations": []
        }
        
        # Check if HTTPS is enforced
        if not settings.ENFORCE_HTTPS:
            results["issues"].append("HTTPS is not enforced")
            results["recommendations"].append("Enable HTTPS enforcement in settings")
        
        # Check TLS version
        try:
            context = ssl.create_default_context()
            if ssl.PROTOCOL_TLSv1 in context.options:
                results["issues"].append("TLS 1.0 is enabled")
                results["recommendations"].append("Disable TLS 1.0 and use TLS 1.2+ only")
            
            if ssl.PROTOCOL_TLSv1_1 in context.options:
                results["issues"].append("TLS 1.1 is enabled")
                results["recommendations"].append("Disable TLS 1.1 and use TLS 1.2+ only")
        except Exception:
            pass
        
        # Check for secure cipher suites
        try:
            context = ssl.create_default_context()
            ciphers = context.get_ciphers()
            weak_ciphers = [c for c in ciphers if "NULL" in c["name"] or "RC4" in c["name"] or "DES" in c["name"]]
            
            if weak_ciphers:
                results["issues"].append("Weak cipher suites are enabled")
                results["recommendations"].append("Disable weak cipher suites")
        except Exception:
            pass
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_input_validation(self) -> Dict[str, Any]:
        """
        Check input validation
        
        Returns:
            Check results
        """
        results = {
            "name": "Input Validation",
            "issues": [],
            "recommendations": []
        }
        
        # Check if Pydantic models are used for validation
        pydantic_models_found = False
        
        try:
            import importlib
            api_models = importlib.import_module("..api.models", package=__name__)
            
            # Check if Pydantic models exist
            if hasattr(api_models, "OrderRequest") and hasattr(api_models, "SignalRequest"):
                pydantic_models_found = True
        except ImportError:
            pass
        
        if not pydantic_models_found:
            results["issues"].append("Pydantic models for input validation not found")
            results["recommendations"].append("Use Pydantic models for request validation")
        
        # Check for input sanitization
        # This is a simplified check - in a real implementation, you would scan the code
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_authentication(self) -> Dict[str, Any]:
        """
        Check authentication and authorization
        
        Returns:
            Check results
        """
        results = {
            "name": "Authentication and Authorization",
            "issues": [],
            "recommendations": []
        }
        
        # Check if API key authentication is implemented
        api_key_auth_found = False
        
        try:
            import importlib
            api_routes = importlib.import_module("..api.routes", package=__name__)
            
            # Check if API key header is used
            if hasattr(api_routes, "API_KEY_HEADER"):
                api_key_auth_found = True
        except ImportError:
            pass
        
        if not api_key_auth_found:
            results["issues"].append("API key authentication not implemented")
            results["recommendations"].append("Implement API key authentication")
        
        # Check if verify_api_key function exists
        verify_api_key_found = False
        
        try:
            import importlib
            api_routes = importlib.import_module("..api.routes", package=__name__)
            
            # Check if verify_api_key function exists
            if hasattr(api_routes, "verify_api_key"):
                verify_api_key_found = True
        except ImportError:
            pass
        
        if not verify_api_key_found:
            results["issues"].append("API key verification function not found")
            results["recommendations"].append("Implement API key verification")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_rate_limiting(self) -> Dict[str, Any]:
        """
        Check rate limiting
        
        Returns:
            Check results
        """
        results = {
            "name": "Rate Limiting",
            "issues": [],
            "recommendations": []
        }
        
        # Check if rate limiting is implemented
        rate_limiting_found = False
        
        # Check for rate limiting in performance optimizations
        try:
            import importlib
            perf_opt = importlib.import_module("..utils.performance_optimizations", package=__name__)
            
            # Check if check_rate_limit method exists
            if hasattr(perf_opt, "PerformanceOptimizer") and hasattr(perf_opt.PerformanceOptimizer, "check_rate_limit"):
                rate_limiting_found = True
        except ImportError:
            pass
        
        if not rate_limiting_found:
            results["issues"].append("Rate limiting not implemented")
            results["recommendations"].append("Implement rate limiting for API endpoints")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_cors(self) -> Dict[str, Any]:
        """
        Check CORS configuration
        
        Returns:
            Check results
        """
        results = {
            "name": "CORS Configuration",
            "issues": [],
            "recommendations": []
        }
        
        # Check if CORS is configured
        cors_configured = False
        
        try:
            import importlib
            main_module = importlib.import_module("..main", package=__name__)
            
            # Check if CORS middleware is added
            if "CORSMiddleware" in str(main_module):
                cors_configured = True
        except ImportError:
            pass
        
        if not cors_configured:
            results["issues"].append("CORS middleware not configured")
            results["recommendations"].append("Add CORS middleware with appropriate settings")
        
        # Check if CORS allows all origins
        cors_all_origins = False
        
        try:
            import importlib
            main_module = importlib.import_module("..main", package=__name__)
            
            # Check if allow_origins=["*"]
            if '"*"' in str(main_module) or "['*']" in str(main_module) or '["*"]' in str(main_module):
                cors_all_origins = True
        except ImportError:
            pass
        
        if cors_all_origins:
            results["issues"].append("CORS allows all origins")
            results["recommendations"].append("Restrict CORS to specific origins")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def check_logging(self) -> Dict[str, Any]:
        """
        Check logging and monitoring
        
        Returns:
            Check results
        """
        results = {
            "name": "Logging and Monitoring",
            "issues": [],
            "recommendations": []
        }
        
        # Check if logging is configured
        logging_configured = False
        
        try:
            import importlib
            main_module = importlib.import_module("..main", package=__name__)
            
            # Check if logging is configured
            if "logging.basicConfig" in str(main_module):
                logging_configured = True
        except ImportError:
            pass
        
        if not logging_configured:
            results["issues"].append("Logging not configured")
            results["recommendations"].append("Configure logging with appropriate handlers")
        
        # Check if monitoring system is implemented
        monitoring_implemented = False
        
        try:
            import importlib
            monitoring_module = importlib.import_module("..utils.monitoring", package=__name__)
            
            # Check if MonitoringSystem class exists
            if hasattr(monitoring_module, "MonitoringSystem"):
                monitoring_implemented = True
        except ImportError:
            pass
        
        if not monitoring_implemented:
            results["issues"].append("Monitoring system not implemented")
            results["recommendations"].append("Implement a monitoring system")
        
        # Calculate score
        if not results["issues"]:
            results["score"] = 10
        else:
            results["score"] = max(0, 10 - len(results["issues"]) * 2)
        
        return results
    
    def generate_security_report(self) -> str:
        """
        Generate security audit report
        
        Returns:
            Security audit report in markdown format
        """
        if not self.security_checks:
            self.run_security_audit()
        
        report = []
        
        # Add header
        report.append("# Security Audit Report")
        report.append(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**Overall Score:** {self.security_checks['overall_score']}/100")
        report.append(f"**Risk Level:** {self.security_checks['risk_level']}")
        report.append("")
        
        # Add summary
        report.append("## Summary")
        report.append("This report presents the findings of a security audit conducted on the Alpaca Paper Trading Integration.")
        report.append("The audit evaluates various security aspects including API key security, environment variables,")
        report.append("dependencies, SSL/TLS configuration, input validation, authentication, rate limiting, CORS, and logging.")
        report.append("")
        
        # Add findings
        report.append("## Findings")
        
        for check_name, check_result in self.security_checks["checks"].items():
            report.append(f"### {check_result['name']}")
            report.append(f"**Score:** {check_result.get('score', 'N/A')}/10")
            
            if check_result["issues"]:
                report.append("\n**Issues:**")
                for issue in check_result["issues"]:
                    report.append(f"- {issue}")
            else:
                report.append("\n**Issues:** None found")
            
            if check_result["recommendations"]:
                report.append("\n**Recommendations:**")
                for recommendation in check_result["recommendations"]:
                    report.append(f"- {recommendation}")
            
            report.append("")
        
        # Add recommendations
        report.append("## Overall Recommendations")
        
        all_recommendations = []
        for check_result in self.security_checks["checks"].values():
            all_recommendations.extend(check_result["recommendations"])
        
        if all_recommendations:
            for recommendation in all_recommendations:
                report.append(f"- {recommendation}")
        else:
            report.append("No recommendations at this time.")
        
        return "\n".join(report)
    
    def _calculate_entropy(self, string: str) -> float:
        """
        Calculate Shannon entropy of a string
        
        Args:
            string: Input string
            
        Returns:
            Entropy value
        """
        # Count character frequencies
        char_count = {}
        for char in string:
            if char in char_count:
                char_count[char] += 1
            else:
                char_count[char] = 1
        
        # Calculate entropy
        entropy = 0.0
        length = len(string)
        
        for count in char_count.values():
            probability = count / length
            entropy -= probability * (math.log(probability) / math.log(2))
        
        return entropy
    
    def _get_risk_level(self, score: int) -> str:
        """
        Get risk level based on score
        
        Args:
            score: Security score
            
        Returns:
            Risk level
        """
        if score >= 90:
            return "Low Risk"
        elif score >= 70:
            return "Moderate Risk"
        elif score >= 50:
            return "High Risk"
        else:
            return "Critical Risk"
    
    def generate_secure_api_key(self) -> str:
        """
        Generate secure API key
        
        Returns:
            Secure API key
        """
        # Generate 32 bytes of random data
        random_bytes = secrets.token_bytes(32)
        
        # Encode as base64
        api_key = base64.urlsafe_b64encode(random_bytes).decode('utf-8')
        
        return api_key
    
    def hash_password(self, password: str) -> str:
        """
        Hash password securely
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify password against hash
        
        Args:
            plain_password: Plain text password
            hashed_password: Hashed password
            
        Returns:
            True if password matches hash, False otherwise
        """
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """
        Create JWT access token
        
        Args:
            data: Token data
            
        Returns:
            JWT token
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.jwt_expiration)
        to_encode.update({"exp": expire})
        
        return jwt.encode(to_encode, self.jwt_secret, algorithm=self.jwt_algorithm)
    
    def decode_access_token(self, token: str) -> Dict[str, Any]:
        """
        Decode JWT access token
        
        Args:
            token: JWT token
            
        Returns:
            Token data
        """
        return jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])


# Import math module for entropy calculation
import math

# Global security auditor instance
security_auditor = SecurityAuditor()
