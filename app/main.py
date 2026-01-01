import sys


def main():
    # TODO: Uncomment the code below to pass the first stage
    sys.stdout.write("$ ")
    sys.stdout.flush()
    input=sys.stdin.readline().strip()
    sys.stdout.write(f"{input}: command not found")
    pass


if __name__ == "__main__":
    main()
