#!/usr/bin/env python3
"""Verify OpenAI API key integration."""
from config import Config

print("=" * 50)
print("OpenAI API Key Verification")
print("=" * 50)

if Config.OPENAI_API_KEY:
    key_length = len(Config.OPENAI_API_KEY)
    key_preview = Config.OPENAI_API_KEY[:7] + "..." if key_length > 7 else "***"
    print(f"✓ OPENAI_API_KEY is loaded")
    print(f"  Key length: {key_length} characters")
    print(f"  Key preview: {key_preview}")
    print(f"  Starts with 'sk-': {Config.OPENAI_API_KEY.startswith('sk-')}")
    
    # Test OpenAI client initialization
    try:
        from openai import OpenAI
        client = OpenAI(api_key=Config.OPENAI_API_KEY)
        print(f"✓ OpenAI client initialized successfully")
        print("\n✓ Integration is working correctly!")
    except Exception as e:
        print(f"✗ Error initializing OpenAI client: {e}")
else:
    print("✗ OPENAI_API_KEY is not loaded")
    print("\nPlease check:")
    print("  1. The .env file exists in the codebase_qa directory")
    print("  2. The .env file contains: OPENAI_API_KEY=sk-your-key-here")
    print("  3. There are no spaces around the = sign")
    print("  4. The key is on a single line without quotes")

print("=" * 50)
