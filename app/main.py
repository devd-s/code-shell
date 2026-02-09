import socket  # noqa: F401

def parse(request: str) -> str:
    """Parse HTTP request"""

    lines = request.split("\r\n")
    if not lines:
        return ""
    
    parts= lines[0].split()

    print (parts[1],"adjgdajhgjahdbjk")

    return parts[1]

# def echo_parser(request: str) -> str:
#     """Echo Parser"""
#     lines = request.split("\r\n")
#     if not lines:
#         return ""
#     parts= lines[0].split("/")

#     return parts[2]


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    sock,adr = server_socket.accept() # wait for client
#    print (f"Received connection from {adr}")
#    sock.send(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))
    with sock:
        request = sock.recv(4096).decode("utf-8")
        path = parse(request)
        if path == "/":
            sock.sendall(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))
        elif path.startswith("/echo/"):
            #return f"HTTP/1.1 200 OK\r\n\Content-Type: text/plain\r\nContent-Length: {len([path[6:]])}\r\n\r\n{path[6:]}"
            sock.sendall(bytes(f"HTTP/1.1 200 OK\r\n\Content-Type: text/plain\r\nContent-Length: {len([path[6:]])}\r\n\r\n{path[6:]}", "utf-8"))
        else:
            sock.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))



if __name__ == "__main__":
    main()
