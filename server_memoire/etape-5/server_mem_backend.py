import sys, signal, time

mem = bytearray()

def handler(signum, frame):
    sys.stderr.write(f"LOG : {mem}\n")
    signal.alarm(1)


def main():
    global mem

    arguments = sys.argv[1:]
    utiliser_log = False

    for arg in arguments:
        if arg == "--periodic_log":
            utiliser_log = True

    if len(sys.argv) < 2:
        print(f"Usage : python3 {sys.argv[0]} taille [--periodic_log] ", file=sys.stderr)
        sys.exit(1)

    try :
        taille = int(sys.argv[1])
        mem = bytearray([32] * taille)
    except ValueError:
        print("On a besoin d'un entier positif pour la taille de la mémoire")
        sys.exit(1)

    if utiliser_log :
        signal.signal(signal.SIGALRM, handler)
        signal.alarm(1)

    for lignes in sys.stdin:
        res = lignes.split()
        if not res:
            continue
        
        try :
            cmd = res[0].upper()
            if cmd == "POST":
                try:
                    clef = int(res[1])
                    val = int(res[2])
                    if ( val < 0 or val > 255 ):
                        print("La seconde valeure doit etre entre 0 et 255")
                    mem[clef] = val
                    print("ok", flush=True)
                except Exception as e:
                    print(f"erreur : {e} \nPour utiliser \"POST\": POST clef(entier entre 0 et {taille-1}) valeur(entier entre 0 et 255)" )
        
            elif cmd == "GET":
                try:
                    clef = int(res[1])
                    print(mem[clef], flush=True)
                except Exception as e:
                    print(f"erreur : {e} \nPour utiliser \"GET\" il faut avoir : GET clef(entier entre 0 et {taille-1})" )
            else:
                print("ERREUR: commande inconnue etes vous sur de l'avoir bien orthographiée", flush=True)

        except IndexError:
            clef = int(res[1])
            print(f"l'entier {clef} est trop grand (le max est {taille-1})")
        except ValueError:
            print("On doit avoir uniquement des entiers")

    print("bye")
if __name__ == "__main__":
    main()
