
import re
import ipaddress

from urllib.parse import urlparse, unquote


SUSPICIOUS_KEYWORDS = [
    "verify",
    "login",
    "secure",
    "update",
    "account",
    "banking",
    "password",
    "reward",
    "claim",
    "urgent"
]


def analyze_url(url):

    url = url.strip()

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "https://" + url

    result = {
        "url": url,
        "score": 0,
        "flags": [],
        "valid": False
    }

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname

        if not hostname:
            result["flags"].append("Invalid hostname")
            return result

        hostname = hostname.lower()

        if parsed.scheme not in ("http", "https"):
            result["flags"].append("Unsupported URL scheme")
            return result

        result["valid"] = True

        # Check URL length
        if len(url) > 100:
            result["score"] += 10
            result["flags"].append("Unusually long URL")

        # Check IP address
        try:
            ipaddress.ip_address(hostname)

            result["score"] += 30
            result["flags"].append(
                "URL uses an IP address instead of a domain"
            )

        except ValueError:
            pass

        # Check HTTP
        if parsed.scheme == "http":
            result["score"] += 10
            result["flags"].append(
                "Connection does not use HTTPS"
            )

        # Check suspicious symbols
        if "@" in parsed.netloc:
            result["score"] += 25
            result["flags"].append(
                "URL contains an @ symbol"
            )

        # Check punycode
        if "xn--" in hostname:
            result["score"] += 20
            result["flags"].append(
                "Domain contains punycode"
            )

        # Check subdomains
        if len(hostname.split(".")) > 4:
            result["score"] += 15
            result["flags"].append(
                "Unusually many domain components"
            )

        # Check suspicious keywords
        decoded_url = unquote(url).lower()

        found_keywords = [
            word for word in SUSPICIOUS_KEYWORDS
            if word in decoded_url
        ]

        if found_keywords:
            result["score"] += min(
                len(found_keywords) * 5, 20
            )

            result["flags"].append(
                "Suspicious keywords: "
                + ", ".join(found_keywords)
            )

        result["score"] = min(result["score"], 100)

        return result

    except Exception:
        result["flags"].append(
            "Unable to analyse this URL"
        )
        return result
