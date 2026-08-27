import requests

response = requests.get("https://api.github.com/zen")
print("Status code:", response.status_code)

if response.status_code == 200:
    print("Body:", response.json())
else:
    print("Not OK. Raw text:", response.text[:300])
