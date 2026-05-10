import sys, os, socket, time

def main():
    arguments = sys.argv[1:]
    utiliser_debug = False
    utiliser_log = False
    log_file = None
    
    if len(arguments) < 2:
        print(f"Usage : python3 {sys.argv[0]} taille_memoire port [--debug] [--periodic_log file]",file=sys.stderr)
        sys.exit(1)

    taille_mem = arguments[0]
    port = int(arguments[1])
    
    for i in range(len(arguments)):
        if arguments[i] == "--periodic_log":
            utiliser_log = True
            log_file = arguments[i+1]
        if arguments[i] == "--debug":
            utiliser_debug = True

    # Pipes Backend
    p_to_back_r, p_to_back_w = os.pipe()
    p_from_back_r, p_from_back_w = os.pipe()

    pid_backend = os.fork()
    if pid_backend == 0:
        os.dup2(p_to_back_r, 0)
        os.dup2(p_from_back_w, 1)
        os.close(p_to_back_w)
        os.close(p_from_back_r)
        if utiliser_log:
            fd_log = os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND)
            os.dup2(fd_log, 2)
            os.close(fd_log)
            os.execvp(sys.executable, [sys.executable, "server_mem_backend.py", taille_mem, "--periodic_log"])
        os.execvp(sys.executable, [sys.executable, "server_mem_backend.py", taille_mem])

    # Pipes Frontend
    p_to_front_r, p_to_front_w = os.pipe()
    p_from_front_err_r, p_from_front_err_w = os.pipe()

    pid_frontend = os.fork()
    if pid_frontend == 0:
        os.dup2(p_to_front_r, 0)
        os.dup2(p_to_back_w, 1)
        os.dup2(p_from_front_err_w, 2)
        os.close(p_to_front_w)
        os.close(p_from_front_err_r)
        if utiliser_debug:
            os.execvp(sys.executable, [sys.executable, "server_mem_frontend.py", taille_mem, "--debug"])
        os.execvp(sys.executable, [sys.executable, "server_mem_frontend.py", taille_mem])

    #On debloque le pere
    os.set_blocking(p_from_front_err_r, False)
    os.set_blocking(p_from_back_r, False)

    #On cree le serv socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', port))
    server_socket.listen()
    print("Le serveur est prêt \nUtilisez telnet")

    try:
        while True:
            conn, addr = server_socket.accept()
            instruction = conn.recv(1024)
            if not instruction:
                conn.close()
                continue

            #On ecrit au frontend
            os.write(p_to_front_w, instruction)
            if not instruction.endswith(b'\n'):
                os.write(p_to_front_w, b'\n')

            #temps de pause pour pas avoir resultat dans la commande suivante
            time.sleep(0.1)
            reponse = b""
            
            #on rempli la rep
            try:
                while True:
                    bloc = os.read(p_from_front_err_r, 4096)
                    if not bloc: break
                    reponse += bloc
            except (BlockingIOError, OSError):
                pass

            try:
                while True:
                    bloc = os.read(p_from_back_r, 4096)
                    if not bloc: break
                    reponse += bloc
            except (BlockingIOError, OSError):
                pass
                
            #On envoie le msg
            if reponse:
                conn.sendall(reponse)
                
            conn.close()
    except KeyboardInterrupt:
        # On ferme et attend pour fermer
        os.close(p_to_front_w)
        time.sleep(0.2)
        try:
            bye = os.read(p_from_back_r, 1024)
            if bye:
                print(bye.decode().strip())
        except:
            pass

if __name__ == "__main__":
    main()