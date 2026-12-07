from services.prompt_builder import build_prompt

# Test 1: Event poster with complete details

prompt = build_prompt(
    event_name="International Yoga Day",
    name="Trainer: Alex",
    date="21 June 2027",
    time="7:00 AM to 8:30 AM",
    venue="Green Wellness Studio, Gurgaon",
    contact="9876543210",
    message="Breathe, Stretch and Balance",
    theme="Natural green and beige",
    style="Elegant",
    additional_instructions=(
        "Include yoga poses, green leaves " "and a peaceful natural background."
    ),
)

print("=" * 60)
print("TEST 1: EVENT POSTER")
print("=" * 60)

print(prompt)

assert "International Yoga Day" in prompt
assert "Trainer: Alex" in prompt
assert "21 June 2027" in prompt
assert "7:00 AM to 8:30 AM" in prompt
assert "Green Wellness Studio" in prompt
assert "9876543210" in prompt

print("\nTEST 1 PASSED")


# Test 2: Greeting poster with optional fields omitted

prompt = build_prompt(
    event_name="Happy New Year 2027",
    name="Warm Wishes from Alex and Family",
    message="Wishing you happiness and success.",
    theme="Midnight blue and gold",
    style="Luxury",
)

print("\n" + "=" * 60)
print("TEST 2: GREETING POSTER")
print("=" * 60)

print(prompt)

assert "Happy New Year 2027" in prompt
assert "Warm Wishes from Alex and Family" in prompt

assert "- Date:" not in prompt
assert "- Time:" not in prompt
assert "- Venue:" not in prompt
assert "- Contact:" not in prompt

print("\nTEST 2 PASSED")


# Test 3: Missing mandatory event name

try:

    build_prompt(event_name=" ")

except ValueError as error:

    print("\nTEST 3 PASSED")
    print("Expected error:", error)

else:

    raise AssertionError("Empty event name should be rejected.")


# Test 4: Poster without reference image

prompt = build_prompt(
    event_name="Happy Birthday",
    has_reference_image=False,
)

assert "without" in prompt
assert "Use the supplied reference photograph." not in prompt

print("\nTEST 4 PASSED")


# Final result

print("\n" + "=" * 60)
print("ALL 4 PROMPT BUILDER TESTS PASSED")
print("=" * 60)
