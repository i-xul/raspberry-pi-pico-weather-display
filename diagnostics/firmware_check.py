"""Check the MicroPython firmware and required runtime modules."""

import sys
import os
import gc

REQUIRED_MODULES = (
    "bluetooth",
    "picographics",
    "dht",
    "machine",
    "gc",
    "time",
)

print("=== FIRMWARE AND ENVIRONMENT CHECK ===")

print("Firmware:", sys.version)
print("Platform:", sys.platform)
print("System:", os.uname())

print("\n=== REQUIRED MODULES ===")

successful = 0
failed = 0

for module_name in REQUIRED_MODULES:
    try:
        __import__(module_name)
        successful += 1
        print("[OK]", module_name)
    except ImportError as error:
        failed += 1
        print("[ERROR]", module_name, error)

gc.collect()

print("\n=== MEMORY ===")
print("Free heap:", gc.mem_free(), "bytes")
print("Allocated heap:", gc.mem_alloc(), "bytes")

print("\n=== FILESYSTEM ===")
print(os.listdir("/"))

print("\n=== FINAL RESULTS ===")
print("Successful imports:", successful)
print("Failed imports:", failed)
print("Result:", "PASS" if failed == 0 else "FAIL")

print("=== TEST COMPLETE ===")
