#!/usr/bin/env python3
"""
Phase-3 Enhancement Endpoints Test Suite for Celesta Glow CRM
Tests finance proofs, planned payments, budgets, product image uploads, and attendance unlocks
"""

import requests
import json
import sys
import io
from datetime import datetime, timedelta

# Base URL from frontend/.env
BASE_URL = "https://payroll-portal-48.preview.emergentagent.com/api"

# Test credentials
ADMIN_EMAIL = "admin@celestaglow.com"
ADMIN_PASSWORD = "admin123"
FINANCE_EMAIL = "finance@celestaglow.com"
FINANCE_PASSWORD = "fin123"
TELECALLER_EMAIL = "telecaller1@celestaglow.com"
TELECALLER_PASSWORD = "tc123"
HR_EMAIL = "hrmanager@celestaglow.com"
HR_PASSWORD = "hr123"

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

# Global storage for test data
test_data = {
    "proof_id": None,
    "planned_payment_id": None,
    "budget_id": None,
}

def log_test(test_num, description):
    print(f"\n{BLUE}{'='*80}{RESET}")
    print(f"{BLUE}Test {test_num}: {description}{RESET}")
    print(f"{BLUE}{'='*80}{RESET}")

def log_success(message):
    print(f"{GREEN}✓ {message}{RESET}")

def log_error(message):
    print(f"{RED}✗ {message}{RESET}")

def log_info(message):
    print(f"{YELLOW}ℹ {message}{RESET}")

def login(email, password):
    """Login and return JWT token"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            token = data.get("token")
            log_success(f"Logged in as {email}")
            return token
        else:
            log_error(f"Login failed for {email}: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        log_error(f"Login exception for {email}: {str(e)}")
        return None

def test_finance_proof_upload_admin(token):
    """Test 1: POST /api/finance/proofs/upload as admin"""
    log_test(1, "POST /api/finance/proofs/upload - Upload payment proof as admin")
    try:
        # Create a fake JPG file
        fake_jpg = io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00' + b'\x00' * 100)
        files = {'file': ('invoice_march_2026.jpg', fake_jpg, 'image/jpeg')}
        
        response = requests.post(
            f"{BASE_URL}/finance/proofs/upload",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if data.get("file_id") and data.get("url") and data.get("filename"):
                log_success(f"File uploaded successfully: {data.get('filename')}")
                log_success(f"File ID: {data.get('file_id')}, URL: {data.get('url')}")
                test_data["uploaded_file_url"] = data.get("url")
                test_data["uploaded_filename"] = data.get("filename")
                return True
            else:
                log_error("Missing required fields in response")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_finance_proof_upload_finance_manager(token):
    """Test 2: POST /api/finance/proofs/upload as finance_manager"""
    log_test(2, "POST /api/finance/proofs/upload - Upload as finance_manager")
    try:
        fake_jpg = io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00' + b'\x00' * 100)
        files = {'file': ('receipt_april_2026.jpg', fake_jpg, 'image/jpeg')}
        
        response = requests.post(
            f"{BASE_URL}/finance/proofs/upload",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_success(f"Finance manager can upload proofs: {data.get('filename')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_finance_proof_upload_telecaller_403(token):
    """Test 3: POST /api/finance/proofs/upload as telecaller - should get 403"""
    log_test(3, "POST /api/finance/proofs/upload - Telecaller should get 403")
    try:
        fake_jpg = io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00' + b'\x00' * 100)
        files = {'file': ('test.jpg', fake_jpg, 'image/jpeg')}
        
        response = requests.post(
            f"{BASE_URL}/finance/proofs/upload",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            timeout=10
        )
        
        if response.status_code == 403:
            log_success("Telecaller correctly rejected with 403")
            return True
        else:
            log_error(f"Expected 403, got {response.status_code}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_create_finance_proof(token):
    """Test 4: POST /api/finance/proofs - Create proof record"""
    log_test(4, "POST /api/finance/proofs - Create proof metadata")
    try:
        proof_data = {
            "title": "Office Rent Payment - March 2026",
            "amount": 25000,
            "payment_date": "2026-03-15",
            "payment_type": "expense",
            "category": "Rent & Property",
            "vendor": "Landlord - Parakkal Office",
            "file_url": test_data.get("uploaded_file_url", "/api/uploads/finance_proofs/test.jpg"),
            "filename": test_data.get("uploaded_filename", "invoice_march_2026.jpg"),
            "notes": "Monthly office rent payment"
        }
        
        response = requests.post(
            f"{BASE_URL}/finance/proofs",
            headers={"Authorization": f"Bearer {token}"},
            json=proof_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            proof = data.get("proof", {})
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if proof.get("id") and proof.get("title") == proof_data["title"]:
                log_success(f"Proof created: {proof.get('id')} - {proof.get('title')}")
                test_data["proof_id"] = proof.get("id")
                return True
            else:
                log_error("Proof creation failed or data mismatch")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_list_finance_proofs(token):
    """Test 5: GET /api/finance/proofs - List all proofs"""
    log_test(5, "GET /api/finance/proofs - List all proofs")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/proofs",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            proofs = data.get("proofs", [])
            total = data.get("total", 0)
            count = data.get("count", 0)
            
            log_success(f"Retrieved {count} proofs, Total amount: Rs.{total}")
            if proofs:
                log_info(f"Sample proof: {proofs[0].get('title')} - Rs.{proofs[0].get('amount')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_list_proofs_grouped_by_month(token):
    """Test 6: GET /api/finance/proofs?group_by=month"""
    log_test(6, "GET /api/finance/proofs?group_by=month - Group by month")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/proofs?group_by=month",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            groups = data.get("groups", [])
            total = data.get("total", 0)
            
            log_success(f"Retrieved {len(groups)} month groups, Total: Rs.{total}")
            for group in groups[:3]:
                log_info(f"  {group.get('key')}: {group.get('count')} items, Rs.{group.get('total')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_list_proofs_grouped_by_vendor(token):
    """Test 7: GET /api/finance/proofs?group_by=vendor"""
    log_test(7, "GET /api/finance/proofs?group_by=vendor - Group by vendor")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/proofs?group_by=vendor",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            groups = data.get("groups", [])
            
            log_success(f"Retrieved {len(groups)} vendor groups")
            for group in groups[:3]:
                log_info(f"  {group.get('key')}: {group.get('count')} items, Rs.{group.get('total')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_list_proofs_grouped_by_category_filtered(token):
    """Test 8: GET /api/finance/proofs?group_by=category&year=2026"""
    log_test(8, "GET /api/finance/proofs?group_by=category&year=2026 - Filtered + grouped")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/proofs?group_by=category&year=2026",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            groups = data.get("groups", [])
            
            log_success(f"Retrieved {len(groups)} category groups for 2026")
            for group in groups[:3]:
                log_info(f"  {group.get('key')}: {group.get('count')} items, Rs.{group.get('total')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_create_planned_payment(token):
    """Test 9: POST /api/finance/planned-payments"""
    log_test(9, "POST /api/finance/planned-payments - Create scheduled payment")
    try:
        payment_data = {
            "title": "Electricity Bill - June 2026",
            "due_date": "2026-06-05",
            "amount": 8500,
            "vendor": "Kerala State Electricity Board",
            "category": "Utilities",
            "recurring": "monthly",
            "notes": "Monthly electricity bill"
        }
        
        response = requests.post(
            f"{BASE_URL}/finance/planned-payments",
            headers={"Authorization": f"Bearer {token}"},
            json=payment_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            item = data.get("item", {})
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if item.get("id") and item.get("title") == payment_data["title"]:
                log_success(f"Planned payment created: {item.get('id')} - {item.get('title')}")
                test_data["planned_payment_id"] = item.get("id")
                return True
            else:
                log_error("Planned payment creation failed")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_list_planned_payments(token):
    """Test 10: GET /api/finance/planned-payments?from_date=2026-01-01&to_date=2026-12-31"""
    log_test(10, "GET /api/finance/planned-payments - List planned payments")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/planned-payments?from_date=2026-01-01&to_date=2026-12-31",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            total = data.get("total", 0)
            
            log_success(f"Retrieved {len(items)} planned payments, Total unpaid: Rs.{total}")
            if items:
                log_info(f"Sample: {items[0].get('title')} - Rs.{items[0].get('amount')} (Due: {items[0].get('due_date')})")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_mark_planned_payment_paid(token):
    """Test 11: PUT /api/finance/planned-payments/{id}/mark-paid"""
    log_test(11, "PUT /api/finance/planned-payments/{id}/mark-paid - Mark as paid")
    
    if not test_data.get("planned_payment_id"):
        log_error("No planned payment ID available")
        return False
    
    try:
        response = requests.put(
            f"{BASE_URL}/finance/planned-payments/{test_data['planned_payment_id']}/mark-paid",
            headers={"Authorization": f"Bearer {token}"},
            json={"proof_url": "/api/uploads/finance_proofs/test.jpg"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_success(f"Planned payment marked as paid: {data.get('message')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_create_budget(token):
    """Test 12: POST /api/finance/budgets - Create budget with upsert"""
    log_test(12, "POST /api/finance/budgets - Create budget (upsert behavior)")
    try:
        budget_data = {
            "category": "Marketing & Advertising",
            "budget_amount": 20000,
            "year": "2026",
            "month": "5"
        }
        
        response = requests.post(
            f"{BASE_URL}/finance/budgets",
            headers={"Authorization": f"Bearer {token}"},
            json=budget_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            budget = data.get("budget", {})
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if budget.get("id") and budget.get("category") == budget_data["category"]:
                log_success(f"Budget created: {budget.get('category')} - Rs.{budget.get('budget_amount')} (May 2026)")
                test_data["budget_id"] = budget.get("id")
                return True
            else:
                log_error("Budget creation failed")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_list_budgets_with_computed_spent(token):
    """Test 13: GET /api/finance/budgets?year=2026&month=5 - Auto-computed spent"""
    log_test(13, "GET /api/finance/budgets?year=2026&month=5 - With auto-computed spent")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/budgets?year=2026&month=5",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            budgets = data.get("budgets", [])
            
            log_success(f"Retrieved {len(budgets)} budgets for May 2026")
            for budget in budgets:
                log_info(f"  {budget.get('category')}: Budget Rs.{budget.get('budget_amount')}, "
                        f"Spent Rs.{budget.get('spent')}, Remaining Rs.{budget.get('remaining')}, "
                        f"Usage {budget.get('usage_pct')}%, Over-budget: {budget.get('over_budget')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_product_images_upload_admin(token):
    """Test 14: POST /api/products/upload-images - Multiple images as admin"""
    log_test(14, "POST /api/products/upload-images - Upload multiple images")
    try:
        # Create 3 fake image files
        files = []
        for i in range(3):
            fake_jpg = io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00' + b'\x00' * 100)
            files.append(('files', (f'product_image_{i+1}.jpg', fake_jpg, 'image/jpeg')))
        
        response = requests.post(
            f"{BASE_URL}/products/upload-images",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            uploaded = data.get("uploaded", [])
            count = data.get("count", 0)
            
            log_success(f"Uploaded {count} images successfully")
            for img in uploaded:
                log_info(f"  {img.get('filename')}: {img.get('url')} ({img.get('size')} bytes)")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_product_images_upload_bad_files(token):
    """Test 15: POST /api/products/upload-images - Reject bad file types silently"""
    log_test(15, "POST /api/products/upload-images - Bad file types rejected silently")
    try:
        # Mix of good and bad files
        files = [
            ('files', ('good_image.jpg', io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00' + b'\x00' * 100), 'image/jpeg')),
            ('files', ('bad_file.txt', io.BytesIO(b'This is a text file'), 'text/plain')),
            ('files', ('another_good.png', io.BytesIO(b'\x89PNG\r\n\x1a\n' + b'\x00' * 100), 'image/png')),
        ]
        
        response = requests.post(
            f"{BASE_URL}/products/upload-images",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            count = data.get("count", 0)
            
            if count == 2:  # Only 2 good files should be uploaded
                log_success(f"Bad file types correctly rejected silently. Uploaded {count}/3 files")
                return True
            else:
                log_error(f"Expected 2 uploads, got {count}")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_product_images_upload_telecaller_403(token):
    """Test 16: POST /api/products/upload-images - Telecaller should get 403"""
    log_test(16, "POST /api/products/upload-images - Telecaller gets 403")
    try:
        fake_jpg = io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00' + b'\x00' * 100)
        files = [('files', ('test.jpg', fake_jpg, 'image/jpeg'))]
        
        response = requests.post(
            f"{BASE_URL}/products/upload-images",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            timeout=10
        )
        
        if response.status_code == 403:
            log_success("Telecaller correctly rejected with 403")
            return True
        else:
            log_error(f"Expected 403, got {response.status_code}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_attendance_unlock_admin(token):
    """Test 17: POST /api/attendance/unlock - Admin unlocks attendance"""
    log_test(17, "POST /api/attendance/unlock - Admin unlocks late check-out")
    try:
        unlock_data = {
            "user_id": "tc-001",
            "reason": "Late field visit to client location"
        }
        
        response = requests.post(
            f"{BASE_URL}/attendance/unlock",
            headers={"Authorization": f"Bearer {token}"},
            json=unlock_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            unlock = data.get("unlock", {})
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if unlock.get("id") and unlock.get("user_id") == "tc-001":
                log_success(f"Attendance unlocked: {unlock.get('id')} for {unlock.get('user_id')}")
                return True
            else:
                log_error("Unlock failed or data mismatch")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_attendance_unlock_hr(token):
    """Test 18: POST /api/attendance/unlock - HR Manager can unlock"""
    log_test(18, "POST /api/attendance/unlock - HR Manager can unlock")
    try:
        unlock_data = {
            "user_id": "tc-002",
            "reason": "Emergency family situation"
        }
        
        response = requests.post(
            f"{BASE_URL}/attendance/unlock",
            headers={"Authorization": f"Bearer {token}"},
            json=unlock_data,
            timeout=10
        )
        
        if response.status_code == 200:
            log_success("HR Manager can unlock attendance")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_attendance_unlock_telecaller_403(token):
    """Test 19: POST /api/attendance/unlock - Telecaller should get 403"""
    log_test(19, "POST /api/attendance/unlock - Telecaller gets 403")
    try:
        unlock_data = {
            "user_id": "tc-001",
            "reason": "Test"
        }
        
        response = requests.post(
            f"{BASE_URL}/attendance/unlock",
            headers={"Authorization": f"Bearer {token}"},
            json=unlock_data,
            timeout=10
        )
        
        if response.status_code == 403:
            log_success("Telecaller correctly rejected with 403")
            return True
        else:
            log_error(f"Expected 403, got {response.status_code}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_attendance_unlocks_today(token):
    """Test 20: GET /api/attendance/unlocks/today"""
    log_test(20, "GET /api/attendance/unlocks/today - List today's unlocks")
    try:
        response = requests.get(
            f"{BASE_URL}/attendance/unlocks/today",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            unlocks = data.get("unlocks", [])
            
            log_success(f"Retrieved {len(unlocks)} unlocks for today")
            for unlock in unlocks[:3]:
                log_info(f"  {unlock.get('user_id')}: {unlock.get('reason')} (by {unlock.get('unlocked_by_name')})")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_hr_finance_403(token):
    """Test 21: HR Manager gets 403 on finance endpoints"""
    log_test(21, "HR Manager gets 403 on /api/finance/proofs")
    try:
        response = requests.get(
            f"{BASE_URL}/finance/proofs",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 403:
            log_success("HR Manager correctly rejected from finance endpoints with 403")
            return True
        else:
            log_error(f"Expected 403, got {response.status_code}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_delete_planned_payment(token):
    """Test 22: DELETE /api/finance/planned-payments/{id}"""
    log_test(22, "DELETE /api/finance/planned-payments/{id}")
    
    if not test_data.get("planned_payment_id"):
        log_info("No planned payment ID to delete (may have been deleted)")
        return True
    
    try:
        response = requests.delete(
            f"{BASE_URL}/finance/planned-payments/{test_data['planned_payment_id']}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            log_success("Planned payment deleted successfully")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_delete_budget(token):
    """Test 23: DELETE /api/finance/budgets/{id}"""
    log_test(23, "DELETE /api/finance/budgets/{id}")
    
    if not test_data.get("budget_id"):
        log_info("No budget ID to delete")
        return True
    
    try:
        response = requests.delete(
            f"{BASE_URL}/finance/budgets/{test_data['budget_id']}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            log_success("Budget deleted successfully")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_delete_finance_proof(token):
    """Test 24: DELETE /api/finance/proofs/{id}"""
    log_test(24, "DELETE /api/finance/proofs/{id}")
    
    if not test_data.get("proof_id"):
        log_info("No proof ID to delete")
        return True
    
    try:
        response = requests.delete(
            f"{BASE_URL}/finance/proofs/{test_data['proof_id']}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            log_success("Finance proof deleted successfully")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def main():
    print(f"\n{BLUE}{'='*80}{RESET}")
    print(f"{BLUE}Celesta Glow CRM - Phase-3 Enhancement Test Suite{RESET}")
    print(f"{BLUE}Base URL: {BASE_URL}{RESET}")
    print(f"{BLUE}{'='*80}{RESET}\n")
    
    results = []
    
    # Login as different users
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        log_error("Failed to login as admin. Aborting tests.")
        sys.exit(1)
    
    finance_token = login(FINANCE_EMAIL, FINANCE_PASSWORD)
    telecaller_token = login(TELECALLER_EMAIL, TELECALLER_PASSWORD)
    hr_token = login(HR_EMAIL, HR_PASSWORD)
    
    # Finance Proofs Tests
    results.append(("Test 1: Upload proof (admin)", test_finance_proof_upload_admin(admin_token)))
    
    if finance_token:
        results.append(("Test 2: Upload proof (finance_manager)", test_finance_proof_upload_finance_manager(finance_token)))
    
    if telecaller_token:
        results.append(("Test 3: Upload proof (telecaller 403)", test_finance_proof_upload_telecaller_403(telecaller_token)))
    
    results.append(("Test 4: Create proof record", test_create_finance_proof(admin_token)))
    results.append(("Test 5: List all proofs", test_list_finance_proofs(admin_token)))
    results.append(("Test 6: List proofs grouped by month", test_list_proofs_grouped_by_month(admin_token)))
    results.append(("Test 7: List proofs grouped by vendor", test_list_proofs_grouped_by_vendor(admin_token)))
    results.append(("Test 8: List proofs grouped by category (filtered)", test_list_proofs_grouped_by_category_filtered(admin_token)))
    
    # Planned Payments Tests
    results.append(("Test 9: Create planned payment", test_create_planned_payment(admin_token)))
    results.append(("Test 10: List planned payments", test_list_planned_payments(admin_token)))
    results.append(("Test 11: Mark planned payment as paid", test_mark_planned_payment_paid(admin_token)))
    
    # Budgets Tests
    results.append(("Test 12: Create budget", test_create_budget(admin_token)))
    results.append(("Test 13: List budgets with computed spent", test_list_budgets_with_computed_spent(admin_token)))
    
    # Product Images Tests
    results.append(("Test 14: Upload product images (admin)", test_product_images_upload_admin(admin_token)))
    results.append(("Test 15: Upload product images (bad files)", test_product_images_upload_bad_files(admin_token)))
    
    if telecaller_token:
        results.append(("Test 16: Upload product images (telecaller 403)", test_product_images_upload_telecaller_403(telecaller_token)))
    
    # Attendance Unlock Tests
    results.append(("Test 17: Attendance unlock (admin)", test_attendance_unlock_admin(admin_token)))
    
    if hr_token:
        results.append(("Test 18: Attendance unlock (HR)", test_attendance_unlock_hr(hr_token)))
    
    if telecaller_token:
        results.append(("Test 19: Attendance unlock (telecaller 403)", test_attendance_unlock_telecaller_403(telecaller_token)))
    
    results.append(("Test 20: List today's unlocks", test_attendance_unlocks_today(admin_token)))
    
    # Role-based access tests
    if hr_token:
        results.append(("Test 21: HR gets 403 on finance", test_hr_finance_403(hr_token)))
    
    # Cleanup tests
    results.append(("Test 22: Delete planned payment", test_delete_planned_payment(admin_token)))
    results.append(("Test 23: Delete budget", test_delete_budget(admin_token)))
    results.append(("Test 24: Delete finance proof", test_delete_finance_proof(admin_token)))
    
    # Summary
    print(f"\n{BLUE}{'='*80}{RESET}")
    print(f"{BLUE}TEST SUMMARY{RESET}")
    print(f"{BLUE}{'='*80}{RESET}\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{GREEN}PASS{RESET}" if result else f"{RED}FAIL{RESET}"
        print(f"{status} - {test_name}")
    
    print(f"\n{BLUE}{'='*80}{RESET}")
    print(f"{BLUE}Total: {passed}/{total} tests passed{RESET}")
    print(f"{BLUE}{'='*80}{RESET}\n")
    
    if passed == total:
        print(f"{GREEN}✓ All tests passed!{RESET}\n")
        sys.exit(0)
    else:
        print(f"{RED}✗ Some tests failed. Please review the output above.{RESET}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
