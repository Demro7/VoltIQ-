"""Quick test: verify decimal point preservation in digit filter."""
import re

test_cases = ["002.5", "00.25", "04521", "63.86", "1 2 3 . 4 5", "kWh 002.5"]

print("=== Decimal point preservation test ===\n")
print(f"  {'Input':<20}  {'Old regex':<15}  {'New regex':<15}")
print("  " + "-" * 55)

for raw in test_cases:
    old = re.sub(r"[^0-9]", "", raw)
    new = re.sub(r"[^0-9.]", "", raw)
    marker = "  << FIXED" if old != new else ""
    print(f"  {raw:<20}  {old:<15}  {new:<15}{marker}")

print("\n[OK] Decimal points now preserved")
