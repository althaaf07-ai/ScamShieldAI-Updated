
import re
import ipaddress
import socket
import os
import json
import base64
import streamlit as st

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from difflib import get_close_matches
from urllib.parse import urlparse, unquote


# ==========================================
# CONFIGURATION
# ==========================================

SUSPICIOUS_KEYWORDS = [
    "verify", "login", "secure", "update",
    "account", "banking", "password",
    "reward", "claim", "urgent"
]

POPULAR_DOMAINS = [
    "google.com",
    "youtube.com",
    "facebook.com",
    "instagram.com",
    "amazon.com",
    "microsoft.com",
    "apple.com",
    "netflix.com",
    "paypal.com",
    "whatsapp.com",
    "linkedin.com",
    "twitter.com",
    "x.com",
    "yahoo.com",
    "gmail.com",
    "github.com"
]

VIRUSTOTAL_API_URL = (
    "https://www.virustotal.com/api/v3/urls/"
)


# ==========================================
# VIRUSTOTAL API KEY CONFIGURATION
# ==========================================

def get_virustotal_api_key():

    try:
        api_key = st.secrets.get(
            "VIRUSTOTAL_API_KEY"
        )
    except Exception:
        api_key = None

    return api_key or os.getenv(
        "VIRUSTOTAL_API_KEY"
    )


# ==========================================
# DOMAIN VERIFICATION
# ==========================================

def check_domain(hostname):

    try:
        socket.getaddrinfo(hostname, None)
        return "Found"

    except socket.gaierror as error:

        if error.errno == socket.EAI_NONAME:
            return "Not Found"

        elif error.errno == socket.EAI_AGAIN:
            return "DNS Temporarily Unavailable"

        return "DNS Check Failed"

    except OSError:
        return "DNS Check Failed"


# ==========================================
# DOMAIN TYPO DETECTION
# ==========================================

def detect_domain_typo(hostname):

    hostname = hostname.lower().strip()

    if hostname.startswith("www."):
        hostname = hostname[4:]

    matches = get_close_matches(
        hostname,
        POPULAR_DOMAINS,
        n=1,
        cutoff=0.75
    )

    if matches and hostname != matches[0]:
        return matches[0]

    return None


# ==========================================
# VIRUSTOTAL URL REPUTATION
# ==========================================

def check_virustotal(url):

    api_key = get_virustotal_api_key()

    result = {
        "enabled": bool(api_key),
        "status": "Not Configured",
        "malicious": 0,
        "suspicious": 0,
        "harmless": 0,
        "undetected": 0,
        "reputation": 0,
        "total_engines": 0,
        "verdict": "Unknown",
        "report_url": None,
        "message": ""
    }

    if not api_key:

        result["message"] = (
            "VirusTotal API key is not configured."
        )

        return result

    try:

        # URL-safe Base64 without padding

        url_id = base64.urlsafe_b64encode(
            url.encode("utf-8")
        ).decode("utf-8").rstrip("=")

        endpoint = VIRUSTOTAL_API_URL + url_id

        request = Request(
            endpoint,
            headers={
                "x-apikey": api_key,
                "Accept": "application/json"
            },
            method="GET"
        )

        with urlopen(request, timeout=15) as response:

            data = json.loads(
                response.read().decode("utf-8")
            )

        attributes = data.get(
            "data", {}
        ).get(
            "attributes", {}
        )

        stats = attributes.get(
            "last_analysis_stats", {}
        )

        malicious = int(stats.get("malicious", 0))
        suspicious = int(stats.get("suspicious", 0))
        harmless = int(stats.get("harmless", 0))
        undetected = int(stats.get("undetected", 0))

        total = (
            malicious
            + suspicious
            + harmless
            + undetected
        )

        reputation = attributes.get(
            "reputation", 0
        )

        if malicious > 0:
            verdict = "MALICIOUS"

        elif suspicious > 0:
            verdict = "SUSPICIOUS"

        elif total > 0:
            verdict = "NO DETECTIONS"

        else:
            verdict = "UNKNOWN"

        result.update({

            "status": "Report Found",

            "malicious": malicious,

            "suspicious": suspicious,

            "harmless": harmless,

            "undetected": undetected,

            "reputation": reputation,

            "total_engines": total,

            "verdict": verdict,

            "report_url": (
                "https://www.virustotal.com/gui/url/"
                + url_id
            ),

            "message": (
                "Existing VirusTotal report retrieved."
            )

        })

        return result

    except HTTPError as error:

        if error.code == 404:

            result["status"] = "No Existing Report"

            result["message"] = (
                "No existing VirusTotal report was found."
            )

        elif error.code == 401:

            result["status"] = "Authentication Failed"

            result["message"] = (
                "VirusTotal API key is invalid."
            )

        elif error.code == 429:

            result["status"] = "Rate Limit Reached"

            result["message"] = (
                "VirusTotal request limit reached. Try later."
            )

        else:

            result["status"] = "API Error"

            result["message"] = (
                f"VirusTotal returned HTTP {error.code}."
            )

        return result

    except (URLError, TimeoutError):

        result["status"] = "Connection Failed"

        result["message"] = (
            "Unable to connect to VirusTotal."
        )

        return result

    except (ValueError, KeyError, TypeError):

        result["status"] = "Invalid API Response"

        result["message"] = (
            "Unable to process VirusTotal response."
        )

        return result

    except Exception:

        result["status"] = "API Error"

        result["message"] = (
            "VirusTotal reputation lookup failed."
        )

        return result


# ==========================================
# MAIN URL ANALYZER
# ==========================================

def analyze_url(url):

    url = url.strip()

    result = {
        "url": url,
        "score": 0,
        "flags": [],
        "valid": False,
        "domain_status": "Not Checked",
        "typo_suggestion": None,
        "virustotal": {
            "enabled": False,
            "status": "Not Checked",
            "malicious": 0,
            "suspicious": 0,
            "harmless": 0,
            "undetected": 0,
            "reputation": 0,
            "total_engines": 0,
            "verdict": "Unknown",
            "report_url": None,
            "message": "Not checked."
        }
    }

    if not url:

        result["flags"].append(
            "Please enter a URL"
        )

        return result

    if not re.match(
        r"^[a-zA-Z][a-zA-Z0-9+.-]*://",
        url
    ):

        url = "https://" + url

        result["url"] = url

    try:

        parsed = urlparse(url)

        hostname = parsed.hostname

        if not hostname:

            result["flags"].append(
                "Invalid hostname"
            )

            return result

        hostname = hostname.lower()

        if parsed.scheme not in ("http", "https"):

            result["flags"].append(
                "Unsupported URL scheme"
            )

            return result

        try:
            parsed.port

        except ValueError:

            result["flags"].append(
                "Invalid port number"
            )

            return result

        if any(
            char.isspace() for char in hostname
        ):

            result["flags"].append(
                "Invalid hostname format"
            )

            return result

        result["valid"] = True

        # ----------------------------------
        # URL LENGTH
        # ----------------------------------

        if len(url) > 100:

            result["score"] += 10

            result["flags"].append(
                "Unusually long URL"
            )

        # ----------------------------------
        # IP ADDRESS DETECTION
        # ----------------------------------

        try:

            ipaddress.ip_address(hostname)

            is_ip = True

        except ValueError:

            is_ip = False

        if is_ip:

            result["score"] += 30

            result["flags"].append(
                "URL uses an IP address instead of a domain"
            )

            result["domain_status"] = (
                "IP Address - DNS Not Applicable"
            )

        else:

            # ------------------------------
            # DNS VERIFICATION
            # ------------------------------

            domain_status = check_domain(hostname)

            result["domain_status"] = domain_status

            if domain_status == "Not Found":

                result["score"] += 20

                result["flags"].append(
                    "Domain could not be found through DNS"
                )

            elif domain_status == "DNS Temporarily Unavailable":

                result["flags"].append(
                    "DNS temporarily unavailable"
                )

            elif domain_status == "DNS Check Failed":

                result["flags"].append(
                    "Unable to complete DNS verification"
                )

            # ------------------------------
            # TYPO DETECTION
            # ------------------------------

            suggestion = detect_domain_typo(hostname)

            if suggestion:

                result["score"] += 25

                result["typo_suggestion"] = suggestion

                result["flags"].append(
                    f"Possible domain typo. "
                    f"Did you mean {suggestion}?"
                )

        # ----------------------------------
        # HTTP CHECK
        # ----------------------------------

        if parsed.scheme == "http":

            result["score"] += 10

            result["flags"].append(
                "Connection does not use HTTPS"
            )

        # ----------------------------------
        # @ SYMBOL CHECK
        # ----------------------------------

        if "@" in parsed.netloc:

            result["score"] += 25

            result["flags"].append(
                "URL contains an @ symbol"
            )

        # ----------------------------------
        # PUNYCODE CHECK
        # ----------------------------------

        if "xn--" in hostname:

            result["score"] += 20

            result["flags"].append(
                "Domain contains punycode"
            )

        # ----------------------------------
        # SUBDOMAIN CHECK
        # ----------------------------------

        if len(hostname.split(".")) > 4:

            result["score"] += 15

            result["flags"].append(
                "Unusually many domain components"
            )

        # ----------------------------------
        # SUSPICIOUS KEYWORD CHECK
        # ----------------------------------

        decoded_url = unquote(url).lower()

        found_keywords = [
            word for word in SUSPICIOUS_KEYWORDS
            if word in decoded_url
        ]

        if found_keywords:

            result["score"] += min(
                len(found_keywords) * 5,
                20
            )

            result["flags"].append(
                "Suspicious keywords: "
                + ", ".join(found_keywords)
            )

        # ----------------------------------
        # VIRUSTOTAL REPUTATION CHECK
        # ----------------------------------

        result["virustotal"] = check_virustotal(
            result["url"]
        )

        # Keep local heuristic score separate
        # from VirusTotal external verdict.

        result["score"] = min(
            result["score"],
            100
        )

        return result

    except Exception:

        result["flags"].append(
            "Unable to analyse this URL"
        )

        return result
