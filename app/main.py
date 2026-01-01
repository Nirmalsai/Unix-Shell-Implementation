import sys


def main():
    # TODO: Uncomment the code below to pass the first stage
    exit = True
    while exit==True :
        sys.stdout.write("$ ")
        sys.stdout.flush()
        input=sys.stdin.readline().strip()
        if input=="exit" : 
            break
        sys.stdout.write(f"{input}: command not found\n")
    pass


if __name__ == "__main__":
    main()
