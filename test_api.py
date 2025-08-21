#!/usr/bin/env python3
"""
Test script for File Parser CRUD API
Run this script to test all API endpoints
"""

import requests
import time
import json
import os

# Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api"

def test_upload_file(file_path):
    """Test file upload"""
    print(f"\n📤 Uploading file: {file_path}")
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return None
    
    with open(file_path, 'rb') as f:
        files = {'original_file': f}
        response = requests.post(f"{API_BASE}/files/", files=files)
    
    if response.status_code == 201:
        data = response.json()
        print(f"✅ File uploaded successfully")
        print(f"   File ID: {data['file_id']}")
        print(f"   Filename: {data['filename']}")
        print(f"   Status: {data['status']}")
        return data['file_id']
    else:
        print(f"❌ Upload failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None

def test_get_progress(file_id):
    """Test progress endpoint"""
    print(f"\n📊 Checking progress for file: {file_id}")
    
    response = requests.get(f"{API_BASE}/files/{file_id}/progress/")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Progress retrieved")
        print(f"   Status: {data['status']}")
        print(f"   Progress: {data['progress']}%")
        return data
    else:
        print(f"❌ Progress check failed: {response.status_code}")
        return None

def test_get_content(file_id):
    """Test content endpoint"""
    print(f"\n📄 Getting content for file: {file_id}")
    
    response = requests.get(f"{API_BASE}/files/{file_id}/content/")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Content retrieved successfully")
        print(f"   Status: {data['status']}")
        if 'parsed_content' in data:
            content = data['parsed_content']
            print(f"   Type: {content.get('type', 'unknown')}")
            if content.get('type') == 'csv':
                print(f"   Headers: {content.get('headers', [])}")
                print(f"   Total rows: {content.get('total_rows', 0)}")
            elif content.get('type') == 'text':
                print(f"   Line count: {content.get('line_count', 0)}")
        return data
    elif response.status_code == 202:
        data = response.json()
        print(f"⏳ File still processing")
        print(f"   Status: {data['status']}")
        print(f"   Progress: {data['progress']}%")
        return None
    else:
        print(f"❌ Content retrieval failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None

def test_list_files():
    """Test list files endpoint"""
    print(f"\n📋 Listing all files")
    
    response = requests.get(f"{API_BASE}/files/")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Files listed successfully")
        print(f"   Total files: {data['total_count']}")
        for file in data['files']:
            print(f"   - {file['filename']} ({file['status']}) - {file['progress']}%")
        return data
    else:
        print(f"❌ List files failed: {response.status_code}")
        return None

def test_delete_file(file_id):
    """Test delete file endpoint"""
    print(f"\n🗑️  Deleting file: {file_id}")
    
    response = requests.delete(f"{API_BASE}/files/{file_id}/")
    
    if response.status_code == 204:
        print(f"✅ File deleted successfully")
        return True
    else:
        print(f"❌ Delete failed: {response.status_code}")
        return False

def wait_for_processing(file_id, max_wait=30):
    """Wait for file processing to complete"""
    print(f"\n⏳ Waiting for file processing to complete...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait:
        progress_data = test_get_progress(file_id)
        if progress_data and progress_data['status'] == 'ready':
            print(f"✅ File processing completed!")
            return True
        elif progress_data and progress_data['status'] == 'failed':
            print(f"❌ File processing failed!")
            return False
        
        time.sleep(2)
    
    print(f"⏰ Timeout waiting for processing")
    return False

def main():
    """Main test function"""
    print("🚀 Starting File Parser API Tests")
    print("=" * 50)
    
    # Test 1: Upload CSV file
    csv_file_id = test_upload_file("sample_data/sample.csv")
    if csv_file_id:
        # Wait for processing
        if wait_for_processing(csv_file_id):
            test_get_content(csv_file_id)
    
    # Test 2: Upload text file
    txt_file_id = test_upload_file("sample_data/sample.txt")
    if txt_file_id:
        # Wait for processing
        if wait_for_processing(txt_file_id):
            test_get_content(txt_file_id)
    
    # Test 3: List all files
    test_list_files()
    
    # Test 4: Delete files
    if csv_file_id:
        test_delete_file(csv_file_id)
    if txt_file_id:
        test_delete_file(txt_file_id)
    
    # Test 5: List files after deletion
    test_list_files()
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")

if __name__ == "__main__":
    main()


