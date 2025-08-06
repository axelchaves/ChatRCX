import socket
import threading
import random
import os
import time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
NEON_GREEN = "\033[92m"
MAGENTA = "\033[95m"

HOST_ALIAS = {
    "node-chat-rcxsv1": "167.86.71.174",
    "node-chat-rcxsv2": "167.86.71.174",
    "node-chat-rcxsv3": "167.86.71.174",
    "node-chat-rcxsv4": "167.86.71.174",
    "node-chat-rcxsv5": "167.86.71.174"
}

def banner():
    print(f"""{MAGENTA}
╔═══════════════════════════════╗
║       🛡️  Welcome to           ║
║        █▀▀█ █░█ █▀▀█ █▀▀█     ║
║        █▄▄█ █░█ █▄▄▀ █░░█     ║
║        ▀░░▀ ░▀░ ▀░▀▀ ▀▀▀▀     ║
║       ULTRA SECURE CHAT      ║
║          — ChatRCX —         ║
╚═══════════════════════════════╝
{RESET}""")

def generate_name():
    prefixes = [
    "shadow", "ghost", "nexus", "krov", "cyber", "blade", "matrix", "phantom", "woznka", "zero",
    "echo", "drift", "quantum", "nova", "delta", "omega", "zeta", "neon", "glitch", "silicon",
    "byte", "dark", "rogue", "cipher", "specter", "drone", "reboot", "vortex", "proto", "hex",
    "void", "virus", "core", "storm", "alpha", "gamma", "flux", "bot", "neural", "techno",
    "ion", "fusion", "circuit", "pixel", "crash", "daemon", "stealth", "synth", "chrome",
    "meta", "net", "warp", "root", "pulse", "datastream", "kernel", "fract", "loop", "trace"]

    suffixes = [
    "@grid", "@server", "@node", "@cypher", "@unit", "@core",
    "@sys", "@main", "@net", "@gate", "@hub", "@cloud", "@vault", "@exe", "@mod",
    "@root", "@ops", "@shell", "@protocol", "@stream", "@process", "@host", "@cmd",
    "@run", "@kernel", "@env", "@io", "@log", "@chip", "@c0nnect", "@matrix", "@404",
    "@ai", "@nlp", "@gpu", "@byte", "@ctrl", "@zone", "@void", "@bin", "@key", "@8080"
]
    return random.choice(prefixes) + random.choice(suffixes) + str(random.randint(1000, 9999))

def load_servers():
    servers = []
    with open("config.ini", "r") as f:
        for line in f:
            line = line.strip()
            if ":" in line and not line.startswith("#"):
                servers.append(line)
    return servers

def connect(servers):
    for srv in servers:
        try:
            print(f"{CYAN}[+] Trying to connect to {srv}...{RESET}")
            host, port = srv.split(":")
            real_host = HOST_ALIAS.get(host, host)
            sock = socket.socket()
            sock.settimeout(10)
            sock.connect((real_host, int(port)))
            print(f"{GREEN}[+] Connected to {srv}{RESET}")
            return sock
        except Exception as e:
            print(f"{RED}[!] Error connecting to {srv}: {e}{RESET}")
    return None

def start_chat(sock, aesgcm, name):
    def recv_messages():
        while True:
            try:
                data = sock.recv(4096)
                if not data:
                    print(f"\n{RED}[!] Connection closed. Attempting reconnection...{RESET}")
                    break
                nonce = data[:12]
                ciphertext = data[12:]
                if len(ciphertext) < 16:
                    continue
                plaintext = aesgcm.decrypt(nonce, ciphertext, None).decode()
                if "|" in plaintext:
                    sender, msg = plaintext.split("|", 1)
                    print(f"\n{NEON_GREEN}[{sender}]{RESET}: {msg}\n{CYAN}> {RESET}", end="")
                else:
                    print(f"\n{NEON_GREEN}{plaintext}{RESET}\n{CYAN}> {RESET}", end="")
            except Exception as e:
                print(f"\n{RED}[!] Error receiving: {e}{RESET}")
                break

    threading.Thread(target=recv_messages, daemon=True).start()

    while True:
        try:
            msg = input(f"{CYAN}> {RESET}")
            if msg.lower() == "/exit":
                break
            nonce = os.urandom(12)
            encrypted_msg = aesgcm.encrypt(nonce, f"{name}|{msg}".encode(), None)
            sock.sendall(nonce + encrypted_msg)
        except Exception as e:
            print(f"{RED}[!] Error sending: {e}{RESET}")
            break

    sock.close()

# ----------- START ----------
banner()

servers = load_servers()
if not servers:
    print(f"{RED}[!] No valid servers found in config.ini{RESET}")
    exit(1)

sock = connect(servers)
if not sock:
    print(f"{RED}[!] All connection attempts failed. Exiting.{RESET}")
    exit(1)

name = input("👤 Name (leave empty to auto-generate): ").strip()
if not name:
    name = generate_name()
    print(f"[*] Using name: {YELLOW}{name}{RESET}")

password = input("🔐 Secret key (16 characters): ")
if len(password) != 16:
    print(f"{RED}[!] Key must be exactly 16 bytes{RESET}")
    exit(1)
key = password.encode()
aesgcm = AESGCM(key)

print("1️⃣  Join a chat")
print("2️⃣  Create a new chat")
option = input("> ").strip()

try:
    if option == "2":
        sock.sendall(b"CREAR\n")
        chat_hash = sock.recv(1024).decode().strip()
        print(f"{YELLOW}✅ Chat created. Share this HASH: {chat_hash}{RESET}")
    elif option == "1":
        chat_hash = input("📎 Chat HASH: ").strip()
        sock.sendall(f"UNIR {chat_hash}\n".encode())
        response = sock.recv(1024).decode().strip()
        if response != "OK":
            print(f"{RED}[!] Could not join the room{RESET}")
            sock.close()
            exit(1)
    else:
        print(f"{RED}[!] Invalid option{RESET}")
        sock.close()
        exit(1)
except Exception as e:
    print(f"{RED}[!] Startup error: {e}{RESET}")
    sock.close()
    exit(1)

sock.settimeout(None)
sock.sendall(f"NOMBRE {name}\n".encode())
start_chat(sock, aesgcm, name)
