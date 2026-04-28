from typing import Optional, Union

def parse_age(value: Union[str, int]) -> Optional[int]:
    try:
        age = int(value)
        return age if 0 <= age <= 150 else None
    except (ValueError, TypeError):
        return None

test_cases = ["25", "200", "abc", 30, -1, None]
for tc in test_cases:
    print(f"parse_age({tc!r}) = {parse_age(tc)}")
