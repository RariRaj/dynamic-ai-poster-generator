from config import OUTPUT_DIR

from services.output_manager import (
    sanitize_filename,
    create_output_path,
)

# Test 1: Filename sanitization

assert sanitize_filename("International Yoga Day") == "international_yoga_day"

print("TEST 1 PASSED: Filename sanitization")


# Test 2: Special characters

assert sanitize_filename("Alex & Family!") == "alex_family"

print("TEST 2 PASSED: Special characters removed")


# Test 3: Valid output path

path = create_output_path(
    event_name="Birthday",
    name="Alex",
)

assert path.parent == OUTPUT_DIR
assert path.suffix == ".png"
assert path.name.startswith("birthday_alex_")

print("Generated path:", path)

print("TEST 3 PASSED: Valid output path")


# Test 4: Unique filenames

path1 = create_output_path(
    "Birthday",
    "Alex",
)

path2 = create_output_path(
    "Birthday",
    "Alex",
)

assert path1 != path2

print("TEST 4 PASSED: Unique filenames")


# Test 5: Optional person name

path = create_output_path(
    event_name="Christmas",
)

assert path.name.startswith("christmas_")
assert "__" not in path.name

print("TEST 5 PASSED: Optional person name")


# Test 6: Path traversal characters

path = create_output_path(
    event_name="../../Birthday",
    name="../Alex",
)

assert path.parent == OUTPUT_DIR
assert path.name.startswith("birthday_alex_")

print("TEST 6 PASSED: Unsafe path characters removed")


# Test 7: Empty sanitized name

path = create_output_path(
    event_name="!!!",
)

assert path.name.startswith("poster_")

print("TEST 7 PASSED: Fallback filename")


print("\n" + "=" * 60)
print("ALL 7 OUTPUT MANAGER TESTS PASSED")
print("=" * 60)
