"""
Test API endpoints
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def test_root():
    """Test root endpoint"""
    print("Testing root endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_health():
    """Test health check"""
    print("\nTesting health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_personalities():
    """Test personalities endpoint"""
    print("\nTesting personalities endpoint...")
    response = requests.get(f"{BASE_URL}/api/v1/personalities")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        personalities = response.json()
        print(f"Found {len(personalities)} personalities:")
        for p in personalities:
            print(f"  - {p['name']}: {', '.join(p['traits'])}")
    
    return response.status_code == 200


def main():
    """Run all API tests"""
    print("=" * 60)
    print("🧪 Testing Echo Chamber API")
    print("=" * 60)
    print("\n⚠️  Make sure the API is running!")
    print("   Run: uvicorn app.main:app --reload")
    print()
    
    input("Press Enter to start tests...")
    
    tests = [
        ("Root Endpoint", test_root),
        ("Health Check", test_health),
        ("Personalities List", test_personalities),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection error - is the API running?")
            results.append((name, False))
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All API tests passed!")
    else:
        print("\n⚠️  Some tests failed")


if __name__ == "__main__":
    main()
