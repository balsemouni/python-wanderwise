import requests
from bs4 import BeautifulSoup

# Fetch the proxy list
response = requests.get('https://free-proxy-list.net/')
soup = BeautifulSoup(response.text, 'html.parser')

# Extract IP:Port for elite HTTPS proxies
proxies = []
for row in soup.select('table tbody tr'):
    cols = row.find_all('td')
    if len(cols) >= 8:  # Ensure it's a valid proxy row
        ip = cols[0].text
        port = cols[1].text
        anonymity = cols[4].text
        https = cols[6].text
        
        if anonymity == 'elite proxy' and https == 'yes':
            proxies.append(f"{ip}:{port}")

# Save to proxies.txt (one per line)
with open('proxies.txt', 'w') as f:
    f.write('\n'.join(proxies))

print(f"✅ Saved {len(proxies)} elite proxies to proxies.txt")