import sys

def main():
    arguments = sys.argv[1:]
    utiliser_debug = False
    taille_totale = None

    for arg in arguments:
        if arg == "--debug":
            utiliser_debug = True
        else:
            try:
                taille_totale = int(arg)
            except ValueError:
                continue
    
    if len(sys.argv) < 2:
        print(f"Usage : python3 {sys.argv[0]} taille [--debug]", file=sys.stderr)
        sys.exit(1)

    segments_table = {}

    for lignes in sys.stdin:
        res = lignes.split()
        if not res:
            continue
        
        cmd = res[0].upper()

        try:
            if cmd == "PUT":
                nom_seg = res[1]
                taille_seg = int(res[2])
                taille_page = int(res[3])

                if nom_seg in segments_table:
                    print(f"Erreur: le segment {nom_seg} est déjà présent", file=sys.stderr)
                    continue

                #On liste tous les endroits pour commencer trié du plus bas au plus haut
                adresses_possibles = [0]
                for s in segments_table.values():
                    fin_du_segment = s["base"] + s["taille"]
                    adresses_possibles.append(fin_du_segment)
                adresses_possibles.sort()

                base_trouvee = None
                for adresse_test in adresses_possibles:
                    if adresse_test + taille_seg > taille_totale:
                        continue

                    collision = False
                    for s in segments_table.values():
                        debut_existant = s["base"]
                        fin_existant = s["base"] + s["taille"]
                            
                        #Cas de la collision
                        if adresse_test < fin_existant and debut_existant < (adresse_test + taille_seg):
                            collision = True
                            break
                        
                    if not collision:
                        base_trouvee = adresse_test
                        break

                if base_trouvee is not None:
                    segments_table[nom_seg] = {"base": base_trouvee, "taille": taille_seg, "taille_page": taille_page}
                    if utiliser_debug: 
                        print(f"[DEBUG] Ajout de {nom_seg} à l'adresse {base_trouvee} et de taille {taille_seg}", file=sys.stderr)
                    print("ok", file=sys.stderr, flush=True)
                else:
                    print(f"Erreur: pas assez de place en mémoire pour le segment {nom_seg}", file=sys.stderr)


            elif cmd == "DELETE":
                nom_seg = res[1]
                if nom_seg in segments_table:
                    del segments_table[nom_seg]
                    if utiliser_debug: 
                        print(f"[DEBUG] Suppression de {segments_table}", file=sys.stderr)
                    print("ok", file=sys.stderr, flush=True)
                else:
                    print(f"Erreur: le segment {nom_seg} n'existe pas", file=sys.stderr)

            elif cmd == "GET":
                nom_seg = res[1]
                index_virtuel = int(res[2])
                
                if nom_seg in segments_table:
                    s = segments_table[nom_seg]
                    if index_virtuel >=0 and index_virtuel < s["taille"]:
                        adresse_physique = s["base"] + (index_virtuel*s["taille_page"])
                        print(f"GET {adresse_physique} {s['taille_page']}", flush=True)#On rend interactif
                    else:
                        print(f"Erreur: l'index virtuel {index_virtuel} doit etre entre 0 et {s["taille"]-1}", file=sys.stderr)
                else:
                    print(f"Erreur: le segment {nom_seg} n'existe pas", file=sys.stderr)

            elif cmd == "POST":
                nom_seg = res[1]
                index_virtuel = int(res[2])
                #On garde valeur en haxa
                valeur = res[3]
                
                if nom_seg in segments_table:
                    s = segments_table[nom_seg]
                    if  index_virtuel >=0 and index_virtuel < s["taille"]:
                        adresse_physique = s["base"] + (index_virtuel*s["taille_page"])
                        print(f"POST {adresse_physique} {valeur}", flush=True)#On rend interactif
                    else:
                        print(f"Erreur: l'index virtuel {index_virtuel} doit etre entre 0 et {s["taille"]-1}", file=sys.stderr)
                else:
                    print(f"Erreur: le segment {nom_seg} n'existe pas", file=sys.stderr)

        except Exception as e:
            print(f"Erreur: mauvaises utilisations de la commande ({e})")
            print("Usage : PUT nom_segment taille(entier)\n       GET nom_segment index_virtuel(entier)\n         POST nom_segment index_virtuel(entier) valeur(entier)", file=sys.stderr)

if __name__ == "__main__":
    main()