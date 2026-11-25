# FEATURE:HEL-023
# ACCEPTANCE-1
# ACCEPTANCE-2


def slugify(text: str) -> str:
    """Convert text into a simple, URL-friendly lowercase slug."""
    words = text.strip().lower().split()
    return "-".join("".join(char for char in word if char.isalnum()) for word in words if word)
