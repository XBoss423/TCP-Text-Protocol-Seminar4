import socket

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

def receive_full_message(sock):
    try:
        data = sock.recv(BUFFER_SIZE)
        if not data: return None

        string_data = data.decode('utf-8').strip()
        first_space = string_data.find(' ')

        if first_space == -1: return string_data

        message_length = int(string_data[:first_space])
        full_data = string_data[first_space + 1:]
        
        while len(full_data) < message_length:
            data = sock.recv(BUFFER_SIZE)
            if not data: break
            full_data += data.decode('utf-8')

        return full_data
    except Exception as e:
        return f"Error receiving: {e}"

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.connect((HOST, PORT))
            print("Conectat la server. Comenzi: ADD, GET, REMOVE, LIST, COUNT, CLEAR, UPDATE, POP, QUIT.")

            while True:
                command = input('client> ').strip()
                if not command: continue
                
                s.sendall(command.encode('utf-8'))
                
                if command.upper() == 'QUIT': # 
                    print("Se închide aplicația...")
                    break

                response = receive_full_message(s)
                print(f"Server response: {response}")

        except ConnectionRefusedError:
            print("Eroare: Serverul nu este pornit!")

if __name__ == "__main__":
    main()
