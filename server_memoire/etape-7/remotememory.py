import socket

MAXBYTES = 1024

class RemoteMemory:
    def __init__(self, host, port, segname, size, pagesize, cachesize, debug=False, alloc=True):
        self.host = host
        self.port = port
        self.segname = segname
        self.size = size
        self.pagesize = pagesize
        self.max_pages = cachesize // pagesize
        self.with_debug = debug
        self.alloc = alloc
        #Question7
        self.cache = {}
        self.dirty_bits ={}
        self.fifo_queue = []
        if alloc:
            self.request(f"PUT {self.segname} {self.size} {self.pagesize}")

    def __enter__(self):
        return self

    def request(self, request):
        self.debug(f"Creating socket")
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.debug(f"Connecting to remote memory at {self.host}:{self.port}")
        self.socket.connect((self.host, self.port))
        self.debug(f"Connected")
        self.debug(f"Sending request: '{request}'")
        self.socket.sendall((request + "\n").encode())
        data = self.socket.recv(MAXBYTES).decode().strip()
        self.socket.close()

        if not data:
            self.debug("No response received from server")
            data = ""
        responses = data.splitlines()
        final_response = None

        for response in responses:
            response = response.strip()
            if response.startswith("[debug]"):
                if self.with_debug:
                    self.debug(f"[from server] {response[8:]}")
                else:
                    continue
            else:
                if not final_response:
                    final_response = response
                self.debug(f"Received response: '{response}'")
                self.socket.close()
        if final_response and "erreur" in final_response.lower():
             pass
        return final_response if final_response else ""

    def debug(self, message):
        if self.with_debug:
            print(f"[debug] {message}")

    def __getitem__(self, index):
        page_num = index // self.pagesize
        offset = index % self.pagesize
        
        page = self._get_page(page_num)
        return page[offset]
    
    def __setitem__(self, index, value):
        page_num = index // self.pagesize
        offset = index % self.pagesize
        
        page = self._get_page(page_num)
        page[offset] = value
        #la page devient sale
        self.dirty_bits[page_num] = True

    def __exit__(self, exc_type, exc_value, traceback):
        if self.alloc:
            self.flush()
            self.request(f"DELETE {self.segname}")

    def __len__(self):
        return self.size
    
    def free(self):
        if self.alloc:
            self.request(f"DELETE {self.segname}")
    
    #question 7
    def flush(self):
        #On ecrit toutes les pages sales dasn le serv
        for page_num, is_dirty in self.dirty_bits.items():
            if is_dirty:
                self.request(f"POST {self.segname} {page_num} {self.cache[page_num].hex()}")

    def _get_page(self, page_num):
        #si page dekà presnete on renvoie le res
        if page_num in self.cache:
            return self.cache[page_num]

        #pb de place, on evince la page
        if len(self.cache) >= self.max_pages:
            self._evict_page()

        #on charge la page depuis le serv
        res_hex = self.request(f"GET {self.segname} {page_num}").strip()
        # On ne garde que les caractères hexadécimaux pour éviter des erreurs
        clean_hex = "".join(c for c in res_hex if c in "0123456789abcdefABCDEF")
        try :
            page_data = bytearray.fromhex(clean_hex)
        except ValueError:
            # ICI : On affiche ce que le serveur a VRAIMENT envoyé
            print(f"DEBUG: res_hex brut = '{res_hex}'")
            print(f"DEBUG: clean_hex = '{clean_hex}'")
            raise ValueError(f"Invalid hex data received for page {page_num}")

        self.cache[page_num] = page_data
        #page propre quand elle arrive
        self.dirty_bits[page_num] = False
        self.fifo_queue.append(page_num)
        return page_data

    def _evict_page(self):
        #On evince la + vieille page
        oldest_page = self.fifo_queue.pop(0)
        if self.dirty_bits[oldest_page]:
            data_hex = self.cache[oldest_page].hex()
            self.request(f"POST {self.segname} {oldest_page} {data_hex}")
        
        del self.cache[oldest_page]
        del self.dirty_bits[oldest_page]