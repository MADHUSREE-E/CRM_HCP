#!/usr/bin/env python
"""
Test script to verify HCP fuzzy matching logic.
Tests various name formats to ensure correct doctor resolution.
"""

import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(__file__))

from app.db.database import SessionLocal
from app.models.models import HCP

def test_matching():
    db = SessionLocal()

    # Import the improved find_hcp_by_name function
    from app.agents.langgraph_agent import find_hcp_by_name

    # Fetch all HCPs to show what we're working with
    hcps = db.query(HCP).all()
    print("=" * 70)
    print("SEEDED HCPs IN DATABASE:")
    print("=" * 70)
    for h in hcps:
        print(f"  ID {h.id}: {h.name:30} | {h.specialty}")
    print()

    # Test cases: (input_name, expected_hcp_name)
    test_cases = [
        ("Dr. Priya Sharma", "Dr. Priya Sharma"),
        ("Priya Sharma", "Dr. Priya Sharma"),
        ("Sharma", "Dr. Priya Sharma"),  # Last name only
        ("Priya", "Dr. Priya Sharma"),

        ("Dr. Rajesh Patel", "Dr. Rajesh Patel"),
        ("Rajesh Patel", "Dr. Rajesh Patel"),
        ("Patel", "Dr. Rajesh Patel"),  # Last name only
        ("Rajesh", "Dr. Rajesh Patel"),

        ("Dr. Arjun Singh", "Dr. Arjun Singh"),
        ("Arjun Singh", "Dr. Arjun Singh"),
        ("Singh", "Dr. Arjun Singh"),
        ("Arjun", "Dr. Arjun Singh"),

        ("Dr. Meera Gupta", "Dr. Meera Gupta"),
        ("Gupta", "Dr. Meera Gupta"),

        ("Dr. Vikram Desai", "Dr. Vikram Desai"),
        ("Desai", "Dr. Vikram Desai"),

        ("Dr. Neha Iyer", "Dr. Neha Iyer"),
        ("Iyer", "Dr. Neha Iyer"),

        ("Dr. Sanjay Bhat", "Dr. Sanjay Bhat"),
        ("Bhat", "Dr. Sanjay Bhat"),

        ("Dr. Pooja Nair", "Dr. Pooja Nair"),
        ("Nair", "Dr. Pooja Nair"),

        ("Dr. Rohit Kapoor", "Dr. Rohit Kapoor"),
        ("Kapoor", "Dr. Rohit Kapoor"),

        ("Dr. Anjali Rao", "Dr. Anjali Rao"),
        ("Rao", "Dr. Anjali Rao"),

        # Edge cases
        ("PRIYA SHARMA", "Dr. Priya Sharma"),  # Uppercase
        ("patel", "Dr. Rajesh Patel"),  # Lowercase
        ("rajesh", "Dr. Rajesh Patel"),
        ("singh", "Dr. Arjun Singh"),
        ("meera", "Dr. Meera Gupta"),

        # Should not match (too short or non-existent)
        ("Dr", None),
        ("Su", None),  # Too short for substring match
        ("Dr. Random Person", None),  # Non-existent
    ]

    print("=" * 70)
    print("FUZZY MATCH TEST RESULTS:")
    print("=" * 70)

    passed = 0
    failed = 0

    for input_name, expected_name in test_cases:
        matched_hcp = find_hcp_by_name(db, input_name)
        matched_name = matched_hcp.name if matched_hcp else None

        status = "✓ PASS" if matched_name == expected_name else "✗ FAIL"
        if matched_name == expected_name:
            passed += 1
        else:
            failed += 1

        print(f"{status} | Input: '{input_name:25}' | "
              f"Expected: '{expected_name}' | Got: '{matched_name}'")

    print()
    print("=" * 70)
    print(f"Results: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("=" * 70)

    db.close()

if __name__ == "__main__":
    test_matching()
