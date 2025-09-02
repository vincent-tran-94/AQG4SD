import requests
import time

def test_server(url):
    response = requests.get(url)
    data = response.json()
    print(f"📦 Réponse: {data}")

if __name__ == "__main__":
    # Test du serveur synchrone
    test_server("http://127.0.0.1:8000/test")

    # Test du serveur asynchrone
    test_server("http://127.0.0.1:8001/test")
