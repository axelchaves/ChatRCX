import socket
import threading
import secrets
import os
import time

RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"

def broadcast(msg, connections, origin):
    for c in list(connections):
        if c != origin:
            try:
                c.sendall(msg)
            except:
                connections.remove(c)

def handle_client(conn, addr, room_hash, rooms, names):
    print(f"{CYAN}[+] Client {addr} connected to room {room_hash}{RESET}")
    try:
        data = conn.recv(1024).decode('utf-8').strip()
        if not data.startswith("NOMBRE "):
            raise ValueError("Did not send a valid name.")
        name = data.split(maxsplit=1)[1]
        names[conn] = name
        print(f"{CYAN}[i] User registered as {name} from {addr}{RESET}")
    except Exception as e:
        print(f"{RED}[!] Error receiving name from {addr}: {e}{RESET}")
        try:
            conn.sendall(b"[Server] Error receiving name.\n")
        except:
            pass
        conn.close()
        if conn in rooms.get(room_hash, []):
            rooms[room_hash].remove(conn)
        return

    while True:
        try:
            data = conn.recv(4096)
            if not data:
                break
            broadcast(data, rooms[room_hash], conn)
        except:
            break

    print(f"{RED}[-] Client {addr} disconnected from room {room_hash}{RESET}")
    if conn in rooms.get(room_hash, []):
        rooms[room_hash].remove(conn)
    names.pop(conn, None)
    conn.close()

def launch_server(HOST, PORT):
    rooms = {}
    names = {}

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, PORT))
        server.listen()
        print(f"{GREEN}[✓] Server active on {HOST}:{PORT}{RESET}")
    except Exception as e:
        print(f"{RED}[!] Could not start server on {PORT}: {e}{RESET}")
        return

    while True:
        try:
            conn, addr = server.accept()
            # ❌ WE DO NOT USE TIMEOUT
            option = conn.recv(1024).decode('utf-8').strip()

            if option == "CREAR":
                room_hash = secrets.token_hex(4)
                if room_hash not in rooms:
                    rooms[room_hash] = []
                rooms[room_hash].append(conn)
                conn.sendall((room_hash + "\n").encode('utf-8'))
                threading.Thread(
                    target=handle_client,
                    args=(conn, addr, room_hash, rooms, names),
                    daemon=True
                ).start()
                print(f"{MAGENTA}[+] Room {room_hash} created by {addr} on port {PORT}{RESET}")

            elif option.startswith("UNIR"):
                parts = option.split()
                if len(parts) == 2:
                    room_hash = parts[1].strip()
                    if room_hash not in rooms:
                        conn.sendall(b"NO\n")
                        conn.close()
                        continue
                    rooms[room_hash].append(conn)
                    conn.sendall(b"OK\n")
                    threading.Thread(
                        target=handle_client,
                        args=(conn, addr, room_hash, rooms, names),
                        daemon=True
                    ).start()
                    print(f"{GREEN}[+] Client {addr} joined room {room_hash} on port {PORT}{RESET}")
                else:
                    conn.sendall(b"NO\n")
                    conn.close()
            else:
                conn.sendall(b"NO\n")
                conn.close()

        except Exception as e:
            print(f"{RED}[Server error {PORT}]: {e}{RESET}")
            continue

alias_map = {
    "node-chat-rcxsv1": "167.86.71.174", #host1
    "node-chat-rcxsv2": "167.86.71.174", #host2
    "node-chat-rcxsv3": "167.86.71.174", #host3
    "node-chat-rcxsv4": "167.86.71.174", #host4
    "node-chat-rcxsv5": "167.86.71.174", #host5
}

def read_config():
    servers = []
    if os.path.exists("config.ini"):
        with open("config.ini", "r") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if ":" in line:
                    host, port = line.split(":")
                    host = host.strip()
                    port = int(port.strip())
                    # Si host es un alias, lo reemplazamos
                    real_host = alias_map.get(host, host)
                    servers.append((real_host, port))
    return servers

def main():
    print(f"{YELLOW}[*] Reading servers from config.ini...{RESET}")
    server_list = read_config()
    if not server_list:
        print(f"{RED}[!] No valid servers found in config.ini{RESET}")
        return

    for host, port in server_list:
        thread = threading.Thread(target=launch_server, args=(host, port), daemon=True)
        thread.start()

    print(f"{CYAN}[*] All servers have been launched. Waiting for connections...{RESET}")
    while True:
        time.sleep(1)

if __name__ == "__main__":
    main()
