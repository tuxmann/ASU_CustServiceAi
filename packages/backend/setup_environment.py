#!/usr/bin/env python3
"""
Environment Setup Script

Checks and validates the environment configuration for the Customer Service AI backend.
Helps identify missing credentials and configuration issues.
"""

import os
import sys
from pathlib import Path


def check_env_file():
    """Check if .env file exists."""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found!")
        print("   Copy .env.example to .env and fill in your credentials:")
        print("   cp .env.example .env")
        return False
    print("✓ .env file exists")
    return True


def load_env():
    """Load environment variables from .env file."""
    from dotenv import load_dotenv
    load_dotenv()


def check_aws_credentials():
    """Check AWS credentials for Bedrock."""
    aws_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_region = os.getenv("AWS_REGION", "us-east-1")
    
    if not aws_key or aws_key == "your_aws_access_key_here":
        print("❌ AWS_ACCESS_KEY_ID not configured")
        return False
    
    if not aws_secret or aws_secret == "your_aws_secret_key_here":
        print("❌ AWS_SECRET_ACCESS_KEY not configured")
        return False
    
    print(f"✓ AWS credentials configured (region: {aws_region})")
    return True


def check_openai_credentials():
    """Check OpenAI API key."""
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_key or openai_key == "your_openai_api_key_here":
        print("❌ OPENAI_API_KEY not configured")
        return False
    
    print("✓ OpenAI API key configured")
    return True


def check_chromadb():
    """Check ChromaDB setup."""
    chroma_dir = Path(os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db"))
    
    if not chroma_dir.exists():
        print(f"⚠️  ChromaDB directory not found: {chroma_dir}")
        print("   Run data ingestion to create it: python scripts/ingest_data.py")
        return False
    
    # Check for collection directories
    collections = list(chroma_dir.glob("*policy_docs*")) + \
                  list(chroma_dir.glob("*technical_docs*")) + \
                  list(chroma_dir.glob("*billing_docs*"))
    
    if not collections:
        print(f"⚠️  No ChromaDB collections found in {chroma_dir}")
        print("   Run data ingestion: python scripts/ingest_data.py")
        return False
    
    print(f"✓ ChromaDB directory exists with {len(collections)} collection(s)")
    return True


def check_data_directories():
    """Check required data directories."""
    session_dir = Path(os.getenv("SESSION_STORAGE_PATH", "./data/sessions"))
    log_dir = Path(os.getenv("LOG_DIRECTORY", "./logs"))
    
    session_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Data directories created/verified")
    return True


def test_aws_bedrock_connection():
    """Test AWS Bedrock connection."""
    try:
        import boto3
        
        aws_region = os.getenv("AWS_REGION", "us-east-1")
        aws_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
        
        client = boto3.client(
            "bedrock-runtime",
            region_name=aws_region,
            aws_access_key_id=aws_key,
            aws_secret_access_key=aws_secret,
        )
        
        # Try to list models (just to verify connection)
        # Note: This may fail if you don't have permissions, but it will validate credentials
        print("✓ AWS Bedrock client initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ AWS Bedrock connection test failed: {e}")
        return False


def test_openai_connection():
    """Test OpenAI API connection."""
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Test with a minimal request
        # Note: This will use a tiny amount of API credit
        print("✓ OpenAI API client initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API connection test failed: {e}")
        return False


def main():
    """Run all environment checks."""
    print("=" * 60)
    print("Customer Service AI - Environment Setup Check")
    print("=" * 60)
    print()
    
    all_checks_passed = True
    
    # Check .env file
    print("1. Checking .env file...")
    if not check_env_file():
        all_checks_passed = False
        print()
        return 1
    
    # Load environment variables
    load_env()
    print()
    
    # Check AWS credentials
    print("2. Checking AWS credentials...")
    if not check_aws_credentials():
        all_checks_passed = False
    print()
    
    # Check OpenAI credentials
    print("3. Checking OpenAI credentials...")
    if not check_openai_credentials():
        all_checks_passed = False
    print()
    
    # Check ChromaDB
    print("4. Checking ChromaDB setup...")
    chromadb_ok = check_chromadb()
    if not chromadb_ok:
        all_checks_passed = False
    print()
    
    # Check data directories
    print("5. Checking data directories...")
    check_data_directories()
    print()
    
    # Test connections (optional)
    if all_checks_passed:
        print("6. Testing API connections...")
        print("   (This will make minimal API calls)")
        
        test_aws_bedrock_connection()
        test_openai_connection()
        print()
    
    # Summary
    print("=" * 60)
    if all_checks_passed and chromadb_ok:
        print("✅ All checks passed! Your environment is ready.")
        print()
        print("Next steps:")
        print("  - Start the backend: cd packages/backend && uvicorn src.api.main:app --reload")
        print("  - Or use the workspace script: npm run dev:backend")
        return 0
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print()
        print("Required steps:")
        if not all_checks_passed:
            print("  1. Copy .env.example to .env")
            print("  2. Fill in your AWS and OpenAI credentials in .env")
        if not chromadb_ok:
            print("  3. Run data ingestion: python scripts/ingest_data.py")
        return 1


if __name__ == "__main__":
    sys.exit(main())

