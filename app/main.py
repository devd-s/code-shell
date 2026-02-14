import socket  # noqa: F401
import threading
import sys
import os
import gzip

# GET /user-agent HTTP/1.1\r\n
# Host: localhost:4221\r\n
# User-Agent: curl/7.64.1\r\n
# Accept: */*\r\n
# \r\n

def parse_method(request: str) -> tuple[str,str]:
    """Get Method"""
    lines = request.split("\r\n", 1)
    required_parts = lines[0].split()
    if len(required_parts) < 2:
        return ("","")
    return (required_parts[0], required_parts[1])

def get_header_length(request: str) -> int:
    """Get header length"""
    header_len = get_header(request, "Content-Length")
    return header_len if header_len.isdigit() else 0

def get_body(raw: bytes) -> tuple[str, bytes]:
    """Get body of HTTP Request"""
    separator = b"\r\n\r\n"
    if separator not in raw:
        return ("", b"")
    head,body = raw.split(separator,1)
    return (head.decode("utf-8", errors="replace"), body)

def get_args() -> str | None:
    """Get comamnd Line argument"""
    if "--directory" in sys.argv:
        get_ind = sys.argv.index("--directory")
        if get_ind + 1 < len(sys.argv):
            return sys.argv[get_ind+1]
    return None


def handle_client(connection: socket.socket, files_directory: str | None):
    """handle multiple connections of client"""
    
    while True:
        raw = connection.recv(4096)
        if not raw:
            break
        if connection:
            headers,body = get_body(raw)
            method, path = parse_method(headers)
            #path = parse(path)

            len_content = int(get_header(headers, "Content-Length") or 0)
            while len(body) < len_content:
                more = connection.recv(4096)
                if not more:
                    break
                body += more

            connection_close = get_header(headers,"Connection").lower() == "close"

            close_hdr = "Connection: close \r\n" if connection_close else ""

            if path == "/":
                connection.sendall(bytes(f"HTTP/1.1 200 OK\r\n{close_hdr}\r\n", "utf-8"))
                #return
            elif path.startswith("/echo/"):
                encoding_fetch= get_header(headers, "Accept-Encoding").lower()
                #body_content = path[6:].encode("utf-8")
                extra = ""
                if encoding_fetch and "gzip" in encoding_fetch:
                    extra = "Content-Encoding: gzip\r\n"
                if "gzip" in extra:
                    body_compressed =gzip.compress(path[6:].encode("utf-8"))
                    connection.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n{extra}Content-Length: {len(body_compressed)}\r\n\r\n", "utf-8"))
                    connection.sendall(body_compressed)
                else:
                    connection.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n{extra}Content-Length: {len(path[6:])}\r\n\r\n{path[6:]}", "utf-8"))
                #return
            elif path.startswith("/user-agent"):
                header = get_header(headers,"User-Agent")
                connection.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(header)}\r\n\r\n{header}", "utf-8"))
                #return
            elif method == "GET" and path.startswith("/files/"):
                if not files_directory:
                    connection.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))
                    #return
                filename=path[len("/files/"):]
                basename= os.path.basename(filename)
                full_path=os.path.join(files_directory,basename) # To get complete path
                try:
                    with open(full_path, "rb") as f:
                        contents =f.read()
                        connection.sendall(bytes(f"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {len(contents)}\r\n\r\n", "utf-8") + contents)
                except FileNotFoundError:
                    connection.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))
                #return
            elif method == "POST" and path.startswith("/files/"):
                if not files_directory:
                    connection.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))
                    #return
                filename=path[len("/files/"):]
                basename= os.path.basename(filename)
                full_path=os.path.join(files_directory,basename) # To get complete path
                try:
                    with open(full_path, "wb") as f:
                        f.write(body[:len_content])
                        connection.sendall(bytes(f"HTTP/1.1 201 Created\r\n\r\n", "utf-8"))
                except FileNotFoundError:
                    connection.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))
                except OSError:
                    connection.sendall(b"HTTP/1.1 500 Internal Server Error\r\n\r\n")
                #return
            else:
                connection.sendall(bytes("HTTP/1.1 404 Not Found\r\n\r\n", "utf-8"))

            if connection_close:
                connection.close()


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
    files_directory = get_args()
    if files_directory is not None:
        files_directory = os.path.abspath(files_directory)
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    while True:
        sock,adr = server_socket.accept() # wait for client
        th = threading.Thread(target=handle_client, args=(sock,files_directory), daemon=True)
        th.start()
    #    print (f"Received connection from {adr}")
    #    sock.send(bytes("HTTP/1.1 200 OK\r\n\r\n", "utf-8"))

if __name__ == "__main__":
    main()
