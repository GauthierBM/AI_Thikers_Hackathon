#!/usr/bin/env python3
"""
Non-interactive model download script for Docker builds
Automatically downloads the flux-dev model for Open-Genmoji
Supports build-time authentication with Hugging Face token
"""

import subprocess
import sys
import os
from huggingface_hub import login

def main():
    print("🔧 Starting automated model download for Docker build...")
    
    try:
        # Change to the open-genmoji directory
        os.chdir('/app/open-genmoji')
        
        # Check for Hugging Face token (build-time or runtime)
        hf_token = os.environ.get('HF_TOKEN') or os.environ.get('BUILD_HF_TOKEN')
        if hf_token:
            print("🔐 Authenticating with Hugging Face during build...")
            login(token=hf_token)
            print("✅ Authentication successful!")
        else:
            print("⚠️  No HF_TOKEN found. Downloading without authentication (may fail for gated models)")
        
        # Run the original download.py with automatic input
        print("📦 Downloading flux-dev model (option 0)...")
        
        # Use subprocess to run download.py with "0" as input
        process = subprocess.run(
            ['python', 'download.py'],
            input='0\n',  # Automatically select option 0 (flux-dev)
            text=True,
            capture_output=True,
            check=True
        )
        
        print("✅ Model download completed successfully!")
        print("📋 Download output:")
        print(process.stdout)
        
        # Verify the model was downloaded
        model_files = [
            './lora/flux-dev.safetensors',
            './lora/flux-dev_fp16.safetensors'
        ]
        
        for model_file in model_files:
            if os.path.exists(model_file):
                size_mb = os.path.getsize(model_file) / (1024 * 1024)
                print(f"✅ Found {model_file} ({size_mb:.1f} MB)")
            else:
                print(f"⚠️  Warning: {model_file} not found")
        
        print("🎉 Model download and verification complete!")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during model download: {e}")
        print(f"Error output: {e.stderr}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
