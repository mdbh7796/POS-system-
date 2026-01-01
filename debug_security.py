from security import SecurityManager
import logging

# Setup basic logging to see any internal errors if they existed
logging.basicConfig(level=logging.INFO)

def test_security():
    sec = SecurityManager()
    password = "admin123"
    
    print(f"Testing password: {password}")
    
    # 1. Test Hash Generation
    hashed = sec.hash_password(password)
    print(f"Generated Hash (len={len(hashed)}): {hashed}")
    
    # 2. Test Verification
    is_valid = sec.verify_password(hashed, password)
    print(f"Verification result (Should be True): {is_valid}")
    
    # 3. Test Wrong Password
    is_invalid = sec.verify_password(hashed, "wrongpass")
    print(f"Wrong password result (Should be False): {is_invalid}")

    if is_valid and not is_invalid:
        print("SUCCESS: Security logic works.")
    else:
        print("FAILURE: Security logic is broken.")

if __name__ == "__main__":
    test_security()
