import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {} # Dicționarul menținut în memorie 
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK - record add" # Răspuns obligatoriu 

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}" # Răspuns obligatoriu 
            return "ERROR invalid key" # Gestionare eroare 

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return "OK value deleted" # Răspuns obligatoriu 
            return "ERROR invalid key"

    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA|"
            # Format: DATA|key=value,key2=value2 
            items = [f"{k}={v}" for k, v in self.data.items()]
            return f"DATA|{','.join(items)}"

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}" # Returnează numărul de elemente 

    def clear(self):
        with self.lock:
            self.data.clear()
            return "all data deleted" # Șterge tot 

    def update(self, key, new_value):
        with self.lock:
            if key in self.data:
                self.data[key] = new_value
                return "Data updated" # Actualizează valoarea 
            return "ERROR invalid key"

    def pop(self, key):
        with self.lock:
            if key in self.data:
                val = self.data.pop(key)
                return f"DATA {val}" # Returnează valoarea și apoi șterge 
            return "ERROR invalid key"

state = State()

def process_command(command):
    parts = command.split()
    if not parts:
        return "ERROR unknown command"

    cmd = parts[0].upper() 
    
    try:
        if cmd == "ADD" and len(parts) >= 3:
            return state.add(parts[1], ' '.join(parts[2:]))
        elif cmd == "GET" and len(parts) == 2:
            return state.get(parts[1])
        elif cmd == "REMOVE" and len(parts) == 2:
            return state.remove(parts[1])
        elif cmd == "UPDATE" and len(parts) >= 3:
            return state.update(parts[1], ' '.join(parts[2:]))
        elif cmd == "POP" and len(parts) == 2:
            return state.pop(parts[1])
        elif cmd == "LIST":
            return state.list_all()
        elif cmd == "COUNT":
            return state.count()
        elif cmd == "CLEAR":
            return state.clear()
        elif cmd == "QUIT":
            return "QUIT_SIGNAL" # Semnal pentru închiderea conexiunii 
    except Exception:
        return "ERROR processing command"
    
    return "ERROR unknown command"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                if not command: continue

                response = process_command(command)
                
                if response == "QUIT_SIGNAL":
                    break

                # Protocolul text: <lungime> <mesaj>
                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

            except Exception:
                break

def start_server():
    # Creare socket TCP
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Pornit pe {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            threading.Thread(target=handle_client, args=(client_socket,)).start()

if __name__ == "__main__":
    start_server()

