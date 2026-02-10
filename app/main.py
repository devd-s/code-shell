import socket  # noqa: F401
import threading


# GET /user-agent HTTP/1.1\r\n
# Host: localhost:4221\r\n
# User-Agent: curl/7.64.1\r\n
# Accept: */*\r\n
# \r\n


def handle_client(connection: socket.socket):
    """handle multiple connections of client"""
    with connection:
        # _ = connection.recv(4096)
        # connection.sendall(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))
        request = connection.recv(4096).decode("utf-8")
        path = parse(request)
        if path == "/":
            connection.sendall(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))
        elif path.startswith("/echo/"):
            connection.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(path[6:])}\r\n\r\n{path[6:]}", "utf-8"))
        elif path.startswith("/user-agent"):
            header = get_header(request,"User-Agent")
            connection.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(header)}\r\n\r\n{header}", "utf-8"))
        else:
            connection.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))

def get_header(request: str, header_name: str) -> str:
    """Get header value from HTTP Request"""

    prefix = header_name.lower() + ":"
    for line in request.split("\r\n"):
        if not line: 
            break
        if line.lower().startswith(prefix):
            return line.split(":", 1)[1].strip()
    return ""

def parse(request: str) -> str:
    """Parse HTTP request"""

    lines = request.split("\r\n")
    if not lines:
        return ""
    
    parts= lines[0].split()

    return parts[1]

def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    while True:
        sock,adr = server_socket.accept() # wait for client
        th = threading.Thread(target=handle_client, args=(sock,), daemon=True)
        th.start()
    #    print (f"Received connection from {adr}")
    #    sock.send(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))
        # with sock:
        #     request = sock.recv(4096).decode("utf-8")
        #     path = parse(request)
        #     if path == "/":
        #         sock.sendall(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))
        #     elif path.startswith("/echo/"):
        #         sock.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(path[6:])}\r\n\r\n{path[6:]}", "utf-8"))
        #     elif path.startswith("/user-agent"):
        #         header = get_header(request,"User-Agent")
        #         sock.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(header)}\r\n\r\n{header}", "utf-8"))
        #     else:
        #         sock.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))


if __name__ == "__main__":
    main()
