import sys, os

def main():
    arguments = sys.argv[1:]
    utiliser_debug = False
    utiliser_log = False
    log_file = None
    
    if len(arguments) < 2:
        print(f"Usage : python3 {sys.argv[0]} taille_memoire port [--debug] [--periodic_log file]",file=sys.stderr)
        sys.exit(1)

    taille_mem = arguments[0]
    port = arguments[1]
    
    for i in range(len(arguments)):
        if arguments[i] == "--periodic_log":
            utiliser_log = True
            log_file = arguments[i+1]
        if arguments[i] == "--debug":
            utiliser_debug = True

    fd_r, fd_w = os.pipe()

    pid_backend = os.fork()
    if pid_backend ==0:
        #fils fait le backend
        os.close(fd_w)
        os.dup2(fd_r, 0)
        if utiliser_log:
            fd_log = os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND)
            os.dup2(fd_log, 2)
            os.close(fd_log)
            os.execvp(sys.executable, [sys.executable, "server_mem_backend.py", taille_mem, "--periodic_log"])
        
        os.execvp(sys.executable, [sys.executable, "server_mem_backend.py", taille_mem])

    pid_frontend = os.fork()
    if pid_frontend ==0:
        #fils du frontend
        os.close(fd_r)
        os.dup2(fd_w, 1)
        if utiliser_debug:
            os.execvp(sys.executable, [sys.executable ,"server_mem_frontend.py", taille_mem, "--debug"])
        else:
            os.execvp(sys.executable, [sys.executable, "server_mem_frontend.py", taille_mem])
    #pere
    os.close(fd_r)
    os.close(fd_w)

    try:
        os.waitpid(pid_frontend, 0)
        os.waitpid(pid_backend, 0)
    except Exception as e:
        print(f"ERREUR : on narrive pas à attendre les fils\n {e}", file=sys.stderr)


if __name__ == "__main__":
    main()