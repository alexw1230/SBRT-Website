import socket

HOST, PORT = "127.0.0.1", 5001
state = [0] * 15

with socket.create_connection((HOST, PORT)) as sock:
    while True:
        i = int(input("Light to toggle (0 = lab, 1-14 = grid): "))
        state[i] ^= 1
        sock.sendall((",".join(map(str, state)) + "\n").encode())
        print(state)
