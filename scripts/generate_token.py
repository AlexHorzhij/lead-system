import sys
import os

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.common.auth import create_access_token

def generate(affiliate_id: str):
    token = create_access_token({"id": affiliate_id})
    print(f"Token for affiliate {affiliate_id}:")
    print(f"Bearer {token}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/generate_token.py <affiliate_id>")
        sys.exit(1)
    
    generate(sys.argv[1])
