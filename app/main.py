import sys

def type(command):
    builtins= ["echo","exit","type"]
    if command in builtins:
        sys.stdout.write(f"{command} is a shell builtin\n")
    else:
        sys.stdout.write(f"{command}: not found\n")


def match_cmd(line):
    tokens=line.split(" ")
    cmd=tokens[0]
    match cmd:
        case "exit":
            return False
        case "echo":
            echo_out=line[5:]
            sys.stdout.write(f"{echo_out}\n")
            return True
        case "type":
            type(tokens[1])
            return True
                
    return None

            
def main():
    running=True
    while running==True :
        sys.stdout.write("$ ")
        sys.stdout.flush()
        line=sys.stdin.readline().strip()
        cmd_bool=match_cmd(line)
        if cmd_bool==None:
            sys.stdout.write(f"{line}: command not found\n")
        elif cmd_bool==False:
            running=False
    pass


if __name__ == "__main__":
    main()
