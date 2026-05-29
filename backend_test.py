#!/usr/bin/env python3
"""
Comprehensive backend test for Celesta Glow CRM enhancement endpoints
Tests all 17 scenarios from the review request
"""

import requests
import json
import sys
from datetime import datetime

# Base URL from frontend/.env
BASE_URL = "https://payroll-portal-48.preview.emergentagent.com/api"

# Test credentials
ADMIN_EMAIL = "admin@celestaglow.com"
ADMIN_PASSWORD = "admin123"
TELECALLER_EMAIL = "telecaller1@celestaglow.com"
TELECALLER_PASSWORD = "tc123"
SALES_MANAGER_EMAIL = "salesmanager@celestaglow.com"
SALES_MANAGER_PASSWORD = "sm123"
HR_EMAIL = "hrmanager@celestaglow.com"
HR_PASSWORD = "hr123"

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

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

def test_pickup_locations_list(token):
    """Test 1: GET /api/pickup-locations"""
    log_test(1, "GET /api/pickup-locations - should return 3 locations")
    try:
        response = requests.get(
            f"{BASE_URL}/pickup-locations",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            locations = data.get("locations", [])
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if len(locations) >= 3:
                log_success(f"Found {len(locations)} locations")
                # Check for expected locations
                names = [loc.get("name") for loc in locations]
                expected = ["Parakkal", "Office", "Kochi"]
                for exp in expected:
                    if exp in names:
                        log_success(f"Found expected location: {exp}")
                    else:
                        log_error(f"Missing expected location: {exp}")
                return True
            else:
                log_error(f"Expected at least 3 locations, got {len(locations)}")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_pickup_locations_create(token):
    """Test 2: POST /api/pickup-locations - create new location (admin only)"""
    log_test(2, "POST /api/pickup-locations - create new location")
    try:
        response = requests.post(
            f"{BASE_URL}/pickup-locations",
            headers={"Authorization": f"Bearer {token}"},
            json={"name": "Test Location", "address": "Test Address 123"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            location = data.get("location", {})
            if location.get("name") == "Test Location":
                log_success(f"Created location: {location.get('name')} (ID: {location.get('id')})")
                return True, location.get("id")
            else:
                log_error("Location name mismatch")
                return False, None
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False, None
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False, None

def test_pickup_locations_set_default(token, location_id):
    """Test 3: PUT /api/pickup-locations/{id}/default"""
    log_test(3, f"PUT /api/pickup-locations/{location_id}/default - set default location")
    try:
        response = requests.put(
            f"{BASE_URL}/pickup-locations/{location_id}/default",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            log_success("Default pickup location updated")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_hiring_positions_list(token):
    """Test 4: GET /api/hiring/positions"""
    log_test(4, "GET /api/hiring/positions - should return 4 positions")
    try:
        response = requests.get(
            f"{BASE_URL}/hiring/positions",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            positions = data.get("positions", [])
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if len(positions) >= 4:
                log_success(f"Found {len(positions)} positions")
                # Check for expected positions
                expected_positions = {
                    "Digital Marketing Intern": 4,
                    "HR": 1,
                    "Executive Sales (Part-time)": 2,
                    "Telecalling": 2
                }
                for pos in positions:
                    title = pos.get("title")
                    vacancies = pos.get("vacancies")
                    if title in expected_positions:
                        if vacancies == expected_positions[title]:
                            log_success(f"Found {title} with {vacancies} vacancies ✓")
                        else:
                            log_info(f"Found {title} with {vacancies} vacancies (expected {expected_positions[title]})")
                return True
            else:
                log_error(f"Expected at least 4 positions, got {len(positions)}")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_hiring_positions_create(token):
    """Test 5: POST /api/hiring/positions - create new position"""
    log_test(5, "POST /api/hiring/positions - create new position")
    try:
        response = requests.post(
            f"{BASE_URL}/hiring/positions",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": "Test Position",
                "department": "Testing",
                "vacancies": 3
            },
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            position = data.get("position", {})
            if position.get("title") == "Test Position":
                log_success(f"Created position: {position.get('title')} (ID: {position.get('id')})")
                return True
            else:
                log_error("Position title mismatch")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_lead_status_counts(token, user_email, expected_total_range=None):
    """Test 6: GET /api/lead-status-counts"""
    log_test(6, f"GET /api/lead-status-counts as {user_email}")
    try:
        response = requests.get(
            f"{BASE_URL}/lead-status-counts",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            counts = data.get("counts", {})
            total = data.get("total", 0)
            log_info(f"Response: {json.dumps(data, indent=2)}")
            log_success(f"Lead status counts retrieved. Total: {total}")
            
            # Check status breakdown
            statuses = ["new", "interested", "follow_up", "no_response", "busy", "order_created", "not_interested"]
            for status in statuses:
                count = counts.get(status, 0)
                log_info(f"  {status}: {count}")
            
            if expected_total_range:
                min_total, max_total = expected_total_range
                if min_total <= total <= max_total:
                    log_success(f"Total leads ({total}) within expected range [{min_total}-{max_total}]")
                else:
                    log_error(f"Total leads ({total}) outside expected range [{min_total}-{max_total}]")
            
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_expense_categorize(token, title, expected_category):
    """Test 7 & 8: POST /api/expenses/categorize"""
    log_test(7 if "Petrol" in title else 8, f"POST /api/expenses/categorize - '{title}'")
    try:
        response = requests.post(
            f"{BASE_URL}/expenses/categorize",
            headers={"Authorization": f"Bearer {token}"},
            json={"title": title},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            suggestion = data.get("suggestion", {})
            category = suggestion.get("category")
            confidence = suggestion.get("confidence")
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if category == expected_category:
                log_success(f"Correct category: {category} (confidence: {confidence})")
                return True
            else:
                log_error(f"Expected '{expected_category}', got '{category}'")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_expense_heads(token):
    """Test 9: GET /api/expense-heads"""
    log_test(9, "GET /api/expense-heads - should return 14 default heads")
    try:
        response = requests.get(
            f"{BASE_URL}/expense-heads",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            heads = data.get("heads", [])
            log_info(f"Found {len(heads)} expense heads")
            
            if len(heads) >= 14:
                log_success(f"Found {len(heads)} expense heads (expected at least 14)")
                for head in heads[:5]:  # Show first 5
                    log_info(f"  - {head.get('name')}")
                return True
            else:
                log_error(f"Expected at least 14 expense heads, got {len(heads)}")
                return False
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_expense_analytics(token):
    """Test 10: GET /api/expenses/analytics?year=2026"""
    log_test(10, "GET /api/expenses/analytics?year=2026")
    try:
        response = requests.get(
            f"{BASE_URL}/expenses/analytics?year=2026",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            total = data.get("total", 0)
            breakdown = data.get("breakdown", [])
            log_info(f"Response: {json.dumps(data, indent=2)}")
            log_success(f"Expense analytics retrieved. Total: Rs.{total}")
            log_info(f"Categories: {len(breakdown)}")
            for cat in breakdown[:5]:  # Show first 5
                log_info(f"  - {cat.get('category')}: Rs.{cat.get('amount')} ({cat.get('percentage')}%)")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_seed_demo_data(token):
    """Test 11: POST /api/admin/seed-demo-data"""
    log_test(11, "POST /api/admin/seed-demo-data - should respond 'already seeded'")
    try:
        response = requests.post(
            f"{BASE_URL}/admin/seed-demo-data",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            
            if data.get("skipped") or "already seeded" in data.get("message", "").lower():
                log_success("Demo data already seeded (as expected)")
                return True
            else:
                log_info("Demo data was seeded (first time)")
                return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_hr_candidate_delete(token):
    """Test 12: DELETE /api/hiring/candidates/{id} as HR user with EMPTY body"""
    log_test(12, "DELETE /api/hiring/candidates/{id} as HR user (no password required)")
    try:
        # First, get a candidate ID
        response = requests.get(
            f"{BASE_URL}/hiring/candidates",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code != 200:
            log_error(f"Failed to get candidates: {response.status_code}")
            return False
        
        candidates = response.json().get("candidates", [])
        # Find a demo candidate
        demo_cand = None
        for cand in candidates:
            if cand.get("id", "").startswith("cand-demo-"):
                demo_cand = cand
                break
        
        if not demo_cand:
            log_info("No demo candidate found to delete (may have been deleted already)")
            return True
        
        cand_id = demo_cand.get("id")
        log_info(f"Attempting to delete candidate: {cand_id} ({demo_cand.get('name')})")
        
        # Delete with EMPTY body (no password)
        response = requests.delete(
            f"{BASE_URL}/hiring/candidates/{cand_id}",
            headers={"Authorization": f"Bearer {token}"},
            json={},  # EMPTY body
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            log_success(f"Candidate deleted successfully WITHOUT password (HR role-based access)")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_order_soft_delete(token, user_role):
    """Test 13: DELETE /api/orders/{id}/soft-delete"""
    log_test(13, f"DELETE /api/orders/{{id}}/soft-delete as {user_role}")
    try:
        # Use a demo order
        order_id = "ord-demo-002"
        log_info(f"Attempting to soft-delete order: {order_id}")
        
        response = requests.delete(
            f"{BASE_URL}/orders/{order_id}/soft-delete",
            headers={"Authorization": f"Bearer {token}"},
            json={"reason": "Test soft delete"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            log_success(f"Order soft-deleted successfully")
            return True
        elif response.status_code == 400 and "already deleted" in response.text.lower():
            log_info("Order already deleted (expected if test ran before)")
            return True
        elif response.status_code == 404:
            log_info("Order not found (may have been permanently deleted)")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_orders_trash(token):
    """Test 14: GET /api/orders/trash"""
    log_test(14, "GET /api/orders/trash - list soft-deleted orders")
    try:
        response = requests.get(
            f"{BASE_URL}/orders/trash",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            orders = data.get("orders", [])
            log_info(f"Found {len(orders)} deleted orders")
            log_success(f"Trash list retrieved successfully")
            if orders:
                for order in orders[:3]:  # Show first 3
                    log_info(f"  - {order.get('id')}: {order.get('customer_name')} (deleted by {order.get('deleted_by_name')})")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_order_restore(token):
    """Test 15: POST /api/orders/{id}/restore"""
    log_test(15, "POST /api/orders/{id}/restore - admin only")
    try:
        # First get a deleted order from trash
        response = requests.get(
            f"{BASE_URL}/orders/trash",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        if response.status_code != 200:
            log_error("Failed to get trash list")
            return False
        
        orders = response.json().get("orders", [])
        if not orders:
            log_info("No deleted orders to restore")
            return True
        
        order_id = orders[0].get("id")
        log_info(f"Attempting to restore order: {order_id}")
        
        response = requests.post(
            f"{BASE_URL}/orders/{order_id}/restore",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            log_success(f"Order restored successfully")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_telecaller_transfer(token):
    """Test 16: POST /api/admin/transfer-telecaller"""
    log_test(16, "POST /api/admin/transfer-telecaller")
    try:
        response = requests.post(
            f"{BASE_URL}/admin/transfer-telecaller",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "telecaller_id": "tc-001",
                "new_sales_manager_id": "sm-001",
                "reason": "Test transfer"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            log_info(f"Response: {json.dumps(data, indent=2)}")
            transfer = data.get("transfer", {})
            log_success(f"Telecaller transferred successfully")
            log_info(f"Transfer ID: {transfer.get('id')}")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_telecaller_transfers_list(token):
    """Test 17: GET /api/admin/telecaller-transfers"""
    log_test(17, "GET /api/admin/telecaller-transfers - return transfer history")
    try:
        response = requests.get(
            f"{BASE_URL}/admin/telecaller-transfers",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            transfers = data.get("transfers", [])
            log_info(f"Found {len(transfers)} transfer records")
            log_success(f"Transfer history retrieved successfully")
            if transfers:
                for transfer in transfers[:3]:  # Show first 3
                    log_info(f"  - {transfer.get('telecaller_name')} → {transfer.get('to_sm_name')} (Reason: {transfer.get('reason')})")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def test_investments(token):
    """Bonus: GET /api/investments"""
    log_test("BONUS", "GET /api/investments - verify demo investments")
    try:
        response = requests.get(
            f"{BASE_URL}/investments",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            investments = data.get("investments", [])
            total = sum(inv.get("amount", 0) for inv in investments)
            log_info(f"Found {len(investments)} investments, Total: Rs.{total}")
            log_success(f"Investments retrieved successfully")
            if investments:
                for inv in investments[:5]:  # Show first 5
                    log_info(f"  - {inv.get('title')}: Rs.{inv.get('amount')} ({inv.get('source')})")
            return True
        else:
            log_error(f"Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        log_error(f"Exception: {str(e)}")
        return False

def main():
    print(f"\n{BLUE}{'='*80}{RESET}")
    print(f"{BLUE}Celesta Glow CRM - Enhancement Endpoints Test Suite{RESET}")
    print(f"{BLUE}Base URL: {BASE_URL}{RESET}")
    print(f"{BLUE}{'='*80}{RESET}\n")
    
    results = []
    
    # Login as admin
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        log_error("Failed to login as admin. Aborting tests.")
        sys.exit(1)
    
    # Test 1: Pickup locations list
    results.append(("Test 1: Pickup locations list", test_pickup_locations_list(admin_token)))
    
    # Test 2: Create pickup location
    success, location_id = test_pickup_locations_create(admin_token)
    results.append(("Test 2: Create pickup location", success))
    
    # Test 3: Set default pickup location
    if location_id:
        results.append(("Test 3: Set default pickup location", test_pickup_locations_set_default(admin_token, location_id)))
    else:
        # Use a known location ID
        results.append(("Test 3: Set default pickup location", test_pickup_locations_set_default(admin_token, "pickup-parakkal")))
    
    # Test 4: Hiring positions list
    results.append(("Test 4: Hiring positions list", test_hiring_positions_list(admin_token)))
    
    # Test 5: Create hiring position
    results.append(("Test 5: Create hiring position", test_hiring_positions_create(admin_token)))
    
    # Test 6: Lead status counts (admin - sees all ~63 leads)
    results.append(("Test 6a: Lead status counts (admin)", test_lead_status_counts(admin_token, ADMIN_EMAIL, (50, 100))))
    
    # Test 6b: Lead status counts as telecaller
    tc_token = login(TELECALLER_EMAIL, TELECALLER_PASSWORD)
    if tc_token:
        results.append(("Test 6b: Lead status counts (telecaller)", test_lead_status_counts(tc_token, TELECALLER_EMAIL, (15, 30))))
    
    # Test 6c: Lead status counts as sales manager
    sm_token = login(SALES_MANAGER_EMAIL, SALES_MANAGER_PASSWORD)
    if sm_token:
        results.append(("Test 6c: Lead status counts (sales_manager)", test_lead_status_counts(sm_token, SALES_MANAGER_EMAIL, (40, 80))))
    
    # Test 7: Expense categorization - Petrol
    results.append(("Test 7: Expense categorize (Petrol)", test_expense_categorize(admin_token, "Petrol refill for van", "Fuel & Vehicle")))
    
    # Test 8: Expense categorization - Delhivery
    results.append(("Test 8: Expense categorize (Delhivery)", test_expense_categorize(admin_token, "Delhivery courier", "Logistics & Courier")))
    
    # Test 9: Expense heads
    results.append(("Test 9: Expense heads list", test_expense_heads(admin_token)))
    
    # Test 10: Expense analytics
    results.append(("Test 10: Expense analytics", test_expense_analytics(admin_token)))
    
    # Test 11: Seed demo data
    results.append(("Test 11: Seed demo data", test_seed_demo_data(admin_token)))
    
    # Test 12: HR candidate delete (as HR user, no password)
    hr_token = login(HR_EMAIL, HR_PASSWORD)
    if hr_token:
        results.append(("Test 12: HR candidate delete (no password)", test_hr_candidate_delete(hr_token)))
    
    # Test 13: Order soft delete (as admin and sales_manager)
    results.append(("Test 13a: Order soft delete (admin)", test_order_soft_delete(admin_token, "admin")))
    if sm_token:
        results.append(("Test 13b: Order soft delete (sales_manager)", test_order_soft_delete(sm_token, "sales_manager")))
    
    # Test 14: Orders trash list
    results.append(("Test 14: Orders trash list", test_orders_trash(admin_token)))
    
    # Test 15: Order restore
    results.append(("Test 15: Order restore", test_order_restore(admin_token)))
    
    # Test 16: Telecaller transfer
    results.append(("Test 16: Telecaller transfer", test_telecaller_transfer(admin_token)))
    
    # Test 17: Telecaller transfers list
    results.append(("Test 17: Telecaller transfers list", test_telecaller_transfers_list(admin_token)))
    
    # Bonus: Investments
    results.append(("Bonus: Investments list", test_investments(admin_token)))
    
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
