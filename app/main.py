import sys
import os

def search_exe_files(command):
    path=os.environ["PATH"]
    dirs=path.split(os.pathsep)
    for dir in dirs:
        filepath=os.path.join(dir,command)
        if os.path.exists(filepath) and os.access(filepath, os.X_OK):
            sys.stdout.write(f"{command} is {filepath}\n")
            return True
    return False
        
def type(command):
    builtins= ["echo","exit","type"]
    if command in builtins:
        sys.stdout.write(f"{command} is a shell builtin\n")
    else:
        file_search_res=search_exe_files(command)
        if file_search_res==False:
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
            if len(tokens)!=2:
                sys.stdout.write("number of args not matched\n")
            else:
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
