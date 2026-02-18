import sys
import os
import subprocess
import shlex
from pathlib import Path
import readline


BUILTINS={"echo","type","exit","pwd","cd"}
SPECIAL={'>','1>','>>','2>',"1>>","2>>","|"}
TAB_COUNT = 0
LAST_TEXT = ""


def build_path_cache():
    executables =set()
    path=os.environ["PATH"]
    dirs=path.split(os.pathsep)
    for dir in dirs:
        if os.path.exists(dir):
            dirpath=Path(dir)
            for file in dirpath.iterdir():
                if file.is_file():
                    executables.add(file.name)
    return executables
EXES=build_path_cache()


def longest_common_prefix(matches):
    if not matches:
        return ""
    prefix=matches[0]
    for m in matches[1:]:
        while not m.startswith(prefix):
            prefix=prefix[:-1]
            if not prefix:
                return ""
    return prefix


def completer(text,state):
    global TAB_COUNT, LAST_TEXT
    if(state!=0):
        return None
    TAB_COUNT += 1
    LAST_TEXT = text
    matches = sorted({
        cmd for cmd in BUILTINS if cmd.startswith(text)
    }.union({
        cmd for cmd in EXES if cmd.startswith(text)
    }))
    if len(matches)==0:
        return None
    if len(matches)==1:
        return matches[0]+" "
    lcp=longest_common_prefix(matches)
    if len(lcp)>len(LAST_TEXT):
        TAB_COUNT=0
        return lcp
    if TAB_COUNT == 1:
        sys.stdout.write("\x07")
        sys.stdout.flush()
        return None
    if TAB_COUNT == 2:
        sys.stdout.write("\n")
        sys.stdout.write("  ".join(matches))
        sys.stdout.write(f"\n$ {text}")
        sys.stdout.flush()
        TAB_COUNT = 0
        return None
    return None

#change just to run

def echo(tokens):
    if len(tokens) == 1:
        return None, "arg underflow\n" ,False
    return " ".join(tokens[1:]),None,True

def curdir(tokens):
    if(len(tokens)<2):
        return None,"invalid path\n",False
    elif(len(tokens)>2):
        return None,"arguments overflow\n",False
    path=tokens[1]
    if(tokens[1]=="~"):
        path=os.path.expanduser("~")
    try:
        os.chdir(path)
        return None,None,True
    except FileNotFoundError:
        return None,f"cd: {path}: No such file or directory\n",False
    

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
    if command_type==False:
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
            stdout,stderr,success=echo(tokens)
        case "type":
            if len(tokens)!=2:
                stdout=None
                stderr="number of args not matched\n"
                success=False
            else:
                stdout=type(tokens[1])
                success=True
                stderr=""

        case "pwd": 
            stdout=os.getcwd()
            success=True
            stderr=""
        case "cd":
            stdout,stderr,success=curdir(tokens)
 
    return stdout,stderr,success



def run_exec(tokens):
    try:
        result = subprocess.run(
            tokens,
            capture_output=True,
            text=True,
            check=True
        )

        return result.stdout,result.stderr,True
    except subprocess.CalledProcessError as exe:
        return exe.stdout,exe.stderr,False

 
# def run_cmd_pipe(cmd1_tokens,cmd2_tokens):
#     r,w=os.pipe()
#     pid1=os.fork()
#     if(pid1==0):
#         os.dup2(w,1)
#         os.close(r)
#         os.close(w)
#         path = search_exe_files(cmd1_tokens[0])
#         os.execv(os.path.join(path, cmd1_tokens[0]), cmd1_tokens)
#     pid2=os.fork()
#     if(pid2==0):
#         os.dup2(r,0)
#         os.close(w)
#         os.close(r)
#         path = search_exe_files(cmd2_tokens[0])
#         os.execv(os.path.join(path, cmd2_tokens[0]), cmd2_tokens)
#     os.close(r)
#     os.close(w)
#     os.waitpid(pid1,0)
#     os.waitpid(pid2,0)
    
def run_cmd_pipe(cmd1_tokens, cmd2_tokens):
    p1 = subprocess.Popen(
        cmd1_tokens,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    p2 = subprocess.Popen(
        cmd2_tokens,
        stdin=p1.stdout,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Important: allow p1 to receive SIGPIPE if p2 exits
    p1.stdout.close()

    stdout, stderr = p2.communicate()
    p1.wait()

    return stdout,stderr


def handle_special_line(tokens):
    for i,ele in enumerate(tokens):
        if ele in SPECIAL:
            SpChar=ele
            pos=i
    match SpChar:
        case ">"|"1>":
            if(len(tokens)<pos+1 or len(tokens)>pos+2):
                            return "filename invalid"
            stdout,stderr,success=run_cmd(tokens[:pos])
            path=Path(tokens[pos+1])
            if not path.is_file():
                path.touch()
            if(stdout):
                path.write_text(stdout)
            return stderr
        case "2>":
            if(len(tokens)<pos+1 or len(tokens)>pos+2):
                return "filename invalid"
            stdout,stderr,success=run_cmd(tokens[:pos])
            path=Path(tokens[pos+1])
            if not path.is_file():
                path.touch()
            if(stderr):
                path.write_text(stderr)

            return stdout
        case ">>"|"1>>":
            if(len(tokens)<pos+1 or len(tokens)>pos+2):
                return "filename invalid"
            stdout,stderr,success=run_cmd(tokens[:pos])
            path=Path(tokens[pos+1])
            if not path.is_file():
                path.touch()
            if(stdout and stdout!=""):
                if(not stdout.endswith("\n")):
                    stdout+="\n"
                with path.open('a+') as f:
                    f.seek(0)
                    content=f.read()
                    if(not content.endswith("\n") and content!=""):
                        stdout="\n"+stdout
                    f.write(stdout)
            return stderr
        case "2>>":
            if(len(tokens)<pos+1 or len(tokens)>pos+2):
                return "filename invalid"
            stdout,stderr,success=run_cmd(tokens[:pos])
            path=Path(tokens[pos+1])
            if not path.is_file():
                path.touch()
            if(stderr and stderr!=""):
                if not stderr.endswith('\n') :
                    stderr+='\n'
                with path.open('a+') as f:
                    f.seek(0)
                    content=f.read()
                    if(content!="" and not content.endswith('\n')):
                        stderr='\n'+stderr
                    f.write(stderr)

            return stdout
        case "|":
            index=tokens.index("|")
            stdout,stderr=run_cmd_pipe(tokens[:index],tokens[index+1:])
            if stdout:
                return stdout
            if stderr:
                return stderr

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
    if command_type==False:
        return None,None,None
    elif command_type == "builtin":
        stdout,stderr,success=exec_bulitin(tokens)
    else:
        stdout,stderr,success=run_exec(tokens)
    return stdout,stderr,success



            
def main():
    running=True
    readline.set_completer(completer)
    readline.set_completer_delims("")
    readline.parse_and_bind("tab: complete") 

    while running==True :
        sys.stdout.write("$ ")
        sys.stdout.flush()

        line = input()
        global TAB_COUNT 
        TAB_COUNT= 0
        line=line.strip()

        
        tokens=shlex.split(line)
        if(len(tokens)==0):
            continue
        if(tokens[0]=="exit"):
            running=False
            continue
        elif(scan_special_symbols(tokens)):
            stdout=handle_special_line(tokens)
            if(stdout):
                if(not stdout.endswith('\n') and stdout != ""):
                    stdout+='\n'
                sys.stdout.write(stdout)
            continue
        else:
            stdout,stderr,success=run_cmd(tokens)
        if success==None:
            sys.stdout.write(f"{line}: command not found\n")
        elif success==True:
            if(stdout):
                if(not stdout.endswith('\n') and stdout != ""):
                    stdout+='\n'
                sys.stdout.write(stdout)
        else:
            if stdout:
                sys.stdout.write(stdout)
            if stderr:
                sys.stdout.write(stderr)
        sys.stdout.flush()



if __name__ == "__main__":
    main()
