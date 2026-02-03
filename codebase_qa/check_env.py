#!/usr/bin/env python3
"""Check .env file configuration."""
import os
from pathlib import Path

print("=" * 60)
print("Environment Configuration Check")
print("=" * 60)

# Check .env file location
env_path = Path(__file__).parent / '.env'
print(f"\n1. .env file location: {env_path}")
print(f"   Exists: {env_path.exists()}")
print(f"   Readable: {os.access(env_path, os.R_OK) if env_path.exists() else 'N/A'}")

if env_path.exists():
    try:
        with open(env_path, 'r') as f:
            content = f.read()
            print(f"   File size: {len(content)} bytes")
            print(f"   Number of lines: {len(content.splitlines())}")
            
            # Check for OPENAI_API_KEY
            lines = content.splitlines()
            api_key_line = None
            for i, line in enumerate(lines, 1):
                if 'OPENAI_API_KEY' in line:
                    api_key_line = (i, line)
                    break
            
            if api_key_line:
                line_num, line_content = api_key_line
                print(f"\n2. Found OPENAI_API_KEY at line {line_num}:")
                # Show first 30 chars and last 10 chars (hide middle)
                if len(line_content) > 40:
                    preview = line_content[:30] + "..." + line_content[-10:]
                else:
                    preview = line_content[:30] + "..."
                print(f"   {preview}")
                
                # Check format
                if '=' in line_content:
                    parts = line_content.split('=', 1)
                    if len(parts) == 2:
                        key_part = parts[0].strip()
                        value_part = parts[1].strip()
                        print(f"   Key name: '{key_part}'")
                        print(f"   Value length: {len(value_part)} characters")
                        print(f"   Value starts with 'sk-': {value_part.startswith('sk-')}")
                        if value_part.startswith('"') or value_part.startswith("'"):
                            print(f"   ⚠️  WARNING: Value has quotes - remove them!")
                        if ' ' in key_part or ' ' in value_part:
                            print(f"   ⚠️  WARNING: Spaces detected around = sign")
                    else:
                        print(f"   ⚠️  ERROR: Invalid format (should be KEY=VALUE)")
                else:
                    print(f"   ⚠️  ERROR: No '=' sign found")
            else:
                print(f"\n2. OPENAI_API_KEY not found in .env file")
    except Exception as e:
        print(f"   Error reading file: {e}")

# Check environment variable
print(f"\n3. System environment variable:")
env_key = os.getenv("OPENAI_API_KEY")
if env_key:
    print(f"   OPENAI_API_KEY is set (length: {len(env_key)})")
else:
    print(f"   OPENAI_API_KEY is not set in environment")

# Check config loading
print(f"\n4. Config module loading:")
try:
    from config import Config
    if Config.OPENAI_API_KEY:
        key_len = len(Config.OPENAI_API_KEY)
        print(f"   ✓ Config.OPENAI_API_KEY loaded (length: {key_len})")
        print(f"   Starts with 'sk-': {Config.OPENAI_API_KEY.startswith('sk-')}")
    else:
        print(f"   ✗ Config.OPENAI_API_KEY is None or empty")
except Exception as e:
    print(f"   ✗ Error loading config: {e}")

print("\n" + "=" * 60)
print("Recommendations:")
print("=" * 60)
print("1. Ensure .env file is in the codebase_qa directory")
print("2. Format: OPENAI_API_KEY=sk-your-key-here (no quotes, no spaces)")
print("3. The key should start with 'sk-'")
print("4. Save the file after editing")
print("=" * 60)
