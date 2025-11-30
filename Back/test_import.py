import sys
print(sys.path)
try:
    import corsheaders
    print("Successfully imported corsheaders")
    print(corsheaders.__file__)
except ImportError as e:
    print(f"Failed to import: {e}")
