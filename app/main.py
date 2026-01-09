import sys
import os
import subprocess
import shlex
from pathlib import Path

"""todo later
    * add feature to let split func split anything inside " " as one token
    * 

"""
BUILTINS={"echo","type","exit","pwd","cd"}
SPECIAL={'>','1>','>>'}
def echo(tokens):
    if len(tokens) == 1:
        return "arg underflow"
    return " ".join(tokens[1:])

def curdir(tokens):
    if(len(tokens)<2):
        return "enter valid path"
    elif(len(tokens)>2):
        return "arguments overflow"
    path=tokens[1]
    if(tokens[1]=="~"):
        path=os.path.expanduser("~")
    try:
        os.chdir(path)
    except FileNotFoundError:
        return f"cd: {path}: No such file or directory"
    

#1a
def search_exe_files(command):
    path=os.environ["PATH"]
    dirs=path.split(os.pathsep)
    for dir in dirs:
        filepath=os.path.join(dir,command)
        if os.path.exists(filepath) and os.access(filepath, os.X_OK):
            return dir
    return False
#2a     
def type(command):
    command_type=cmd_type(command)
    if command_type==None:
            return f"{command}: not found\n"
    elif command_type == "builtin":
        return f"{command} is a shell builtin\n"
    else:
        #filepath = command_type
        return f"{command} is {command_type+os.path.sep+command}\n"
#1
def cmd_type(command):
    if command in BUILTINS:
        return "builtin"
    else:
        res=search_exe_files(command)
        return res



    

#2
"""
>input tokens
>output a variable called output (and a bool to let know if execution was successful)

"""
def exec_bulitin(tokens):
    cmd=tokens[0]
    match cmd:
        case "echo":
            stdout=echo(tokens)
            success=True
        case "type":
            if len(tokens)!=2:
                stdout="number of args not matched\n"
                success=False
            else:
                stdout=type(tokens[1])
                success=True
        case "pwd": 
            stdout=os.getcwd()
            success=True
        case "cd":
            stdout=curdir(tokens)
            success=True    
    return stdout+"\n",success



def run_exec(tokens):
    try:
        result = subprocess.run(
            tokens,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout,True
    except subprocess.CalledProcessError as exe:
        return exe.stderr,False

 
def handle_special_line(tokens):
    for i,ele in enumerate(tokens):
        if ele in SPECIAL:
            SpChar=ele
            pos=i
    match SpChar:
        case ">"|"1>":

            output,success=run_cmd(tokens[:pos])
            if(success==False):
                return output
            if(len(tokens)<pos+1 or len(tokens)>pos+2):
                return "filename invalid"
            path=Path(tokens[pos+1])

            if not path.is_file():
                path.touch()

            path.write_text(output)
    return None


def scan_special_symbols(tokens):
    #should scan for special symbols and return True if present else False
    for ele in SPECIAL:
        if ele in tokens:
            return True
    return False

def run_cmd(tokens):
    #identify the type of cmd and run the cmd if found or else return None
    command_type=cmd_type(tokens[0])
    if command_type==None:
        return None,False
    elif command_type == "builtin":
        stdout,success=exec_bulitin(tokens)
    else:
        stdout,success=run_exec(tokens)
    return stdout,success


            
def main():
    running=True
    while running==True :
        sys.stdout.write("$ ")
        sys.stdout.flush()
        line=sys.stdin.readline().strip()
        tokens=shlex.split(line)
        if(len(tokens)==0):
            continue
        if(tokens[0]==exit):
            running=False
            break
        elif(scan_special_symbols(tokens)):
            stdout=handle_special_line(tokens)
            if(stdout!=None):
                sys.stdout.write(stdout)
            continue
        else:
            stdout,success=run_cmd(tokens)
            if(stdout!="" and not stdout.endswith('\n')):
                stdout+="\n"
        if stdout==False:
            sys.stdout.write(f"{line}: command not found\n")
        elif stdout==None:
            continue
        else:
            sys.stdout.write(stdout)
            
    pass


if __name__ == "__main__":
    main()
