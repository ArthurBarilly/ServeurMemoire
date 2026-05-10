import sys

if len(sys.argv) != 2:
    print(f"Usage : python3 {sys.argv[0]} taille", file=sys.stderr)
    sys.exit(1)

try :
    taille = int(sys.argv[1])
    mem = bytearray([32] * taille)
except ValueError:
    print("On a besoin d'un entier positif pour la taille de la mémoire")
    sys.exit(1)

for lignes in sys.stdin:
    res = lignes.split()
    if not res:
        continue
    
    try :
        cmd = res[0].upper()
        if cmd == "POST":
            try:
                val1 = int(res[1])
                val2 = int(res[2])
                if ( val2 < 0 or val2 > 255 ):
                    print("La seconde valeure doit etre entre 0 et 255")
                    #print(f"Attention il faut utiliser une valeure pour val2 entre 0 et 255\nUsage : POST entier1(entre 0 et {taille}) entier2(entre 0 et 255)")
                mem[val1] = val2
                print("ok")
            except Exception as e:
                print(f"erreur : {e} \nPour utiliser \"POST\": POST entier1(entre 0 et {taille}) entier2(entre 0 et 255)" )
    
        elif cmd == "GET":
            try:
                val1 = int(res[1])
                print(mem[val1])
            except Exception as e:
                print(f"erreur : {e} \nPour utiliser \"GET\" il faut avoir : GET entier1 (entier 1 clef de la valeur recherchée déjà rentrée avec POST)" )
        else:
            print("bye")
            sys.exit(0)
    except IndexError:
        val1 = int(res[1])
        print(f"l'entier {val1} est trop grand ")
    except ValueError:
        print("On doit avoir uniquement des entiers")

        


