import requests

# URL to test
test_url = "https://www.booking.com"

# Read proxies from file
with open("proxies.txt", "r") as f:
    proxy_list = [line.strip() for line in f if line.strip()]

# URL to check
url = "https://www.booking.com"  # Replace with your target URL

print("🔍 Starting proxy checker...")
print(f"🌐 Testing URL: {url}")
print(f"📋 Total proxies to check: {len(proxy_list)}")
print("----------------------------------------")

success_count = 0

# Loop through proxies to check the URL
for i, proxy in enumerate(proxy_list, 1):
    try:
        print(f"🔄 Testing proxy {i}/{len(proxy_list)}: {proxy}", end=" ")
        response = requests.get(url, proxies={"http": proxy, "https": proxy}, timeout=10)
        if response.status_code == 200:
            print("✅ Success!")
            print(f"   🎉 Proxy {proxy} works! Status Code: {response.status_code}")
            success_count += 1
            # Uncomment below if you want to stop after first success
            # break  # Exit loop once a working proxy is found
        else:
            print(f"⚠️  Working but unexpected status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print("❌ Failed")
        print(f"   🔧 Error: {str(e).splitlines()[0]}")  # Show only first line of error


