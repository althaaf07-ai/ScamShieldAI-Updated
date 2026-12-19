
from src.url_analyzer import analyze_url

# Three sample URLs for testing
test_urls = [
    "https://www.google.com",
    "http://192.0.2.10/login",
    "http://example.com/verify-account-urgent",
]

# Test each URL
for url in test_urls:

    result = analyze_url(url)

    print("\nURL:", result["url"])
    print("Valid:", result["valid"])
    print("Risk Score:", result["score"])

    print("Reasons:")

    for flag in result["flags"]:
        print("-", flag)
