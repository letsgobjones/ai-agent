from functions.get_file_content import get_file_content


def test():
    # 1. The Lorem Ipsum Test (Truncation Check)
    print("--- Case 1: lorem.txt (Truncation) ---")
    result_lorem = get_file_content("calculator", "lorem.txt")
    print(f"Length: {len(result_lorem)}")
    print(f"Tail: {result_lorem[-100:]}\n")

    # 2. Valid File in Root
    print("--- Case 2: main.py ---")
    print(get_file_content("calculator", "main.py"))
    print("\n")

    # 3. Valid File in Subdirectory
    print("--- Case 3: pkg/calculator.py ---")
    print(get_file_content("calculator", "pkg/calculator.py"))
    print("\n")

    # 4. Security Check (Absolute Path / Outside Dir)
    print("--- Case 4: /bin/cat (Security Error expected) ---")
    print(get_file_content("calculator", "/bin/cat"))
    print("\n")

    # 5. Existence Check (Missing File)
    print("--- Case 5: pkg/does_not_exist.py (Not Found Error expected) ---")
    print(get_file_content("calculator", "pkg/does_not_exist.py"))
    print("\n")


if __name__ == "__main__":
    test()
