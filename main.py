import socket
import threading
import time

# --- Configuration ---
SERVER_HOST = '127.0.0.1' # Localhost
SERVER_PORT = 65432       # Arbitrary non-privileged port

# Event to signal that the server is ready to accept connections
server_ready_event = threading.Event()

def server_program():
    """Simulates a server establishing a TCP connection."""
    server_socket = None
    conn = None
    try:
        # 1. Create a TCP/IP socket
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # Allow reuse of address

        # 2. Bind the socket to the address and port
        server_socket.bind((SERVER_HOST, SERVER_PORT))

        # 3. Listen for incoming connections
        server_socket.listen(1) # Allow up to 1 pending connection
        print(f"Server: Starting up and listening on {SERVER_HOST}:{SERVER_PORT}...")
        server_ready_event.set() # Signal that the server is ready

        print("Server: Waiting for client connection (simulating SYN_RECV state)...")
        # 4. Accept a connection
        # This blocks until a client connects. From the application's perspective,
        # a successful accept() means the TCP 3-way handshake is complete.
        conn, addr = server_socket.accept()
        # The server has received the client's SYN and sent its SYN-ACK.
        # The client has responded with ACK, completing the handshake.
        print(f"Server: Client connected from {addr}! (Simulating SYN-ACK sent in response to SYN)")

        # 5. Send some data to the client
        message = "Hello from server! Connection established."
        conn.sendall(message.encode('utf-8'))
        print(f"Server: Sent data: '{message}'")

    except Exception as e:
        print(f"Server error: {e}")
    finally:
        if conn:
            conn.close()
            print("Server: Client connection closed.")
        if server_socket:
            server_socket.close()
            print("Server: Listener socket closed.")

def client_program():
    """Simulates a client establishing a TCP connection."""
    client_socket = None
    try:
        # Wait until the server is ready
        server_ready_event.wait(timeout=5) # Wait up to 5 seconds
        if not server_ready_event.is_set():
            print("Client: Server did not become ready in time. Exiting.")
            return

        # 1. Create a TCP/IP socket
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        print(f"Client: Attempting to connect to {SERVER_HOST}:{SERVER_PORT}... (Simulating SYN packet sent)")
        # 2. Connect to the server
        # This initiates the TCP 3-way handshake (SYN -> SYN-ACK -> ACK).
        # A successful connect() means the handshake is complete.
        client_socket.connect((SERVER_HOST, SERVER_PORT))
        # Client has sent SYN, received SYN-ACK, and sent ACK.
        print("Client: Connection established! (Simulating ACK packet sent in response to SYN-ACK)")

        # 3. Receive data from the server
        data = client_socket.recv(1024).decode('utf-8') # Buffer size is 1024 bytes
        print(f"Client: Received: '{data}'")

    except ConnectionRefusedError:
        print("Client: Connection refused. Is the server running?")
    except Exception as e:
        print(f"Client error: {e}")
    finally:
        if client_socket:
            client_socket.close()
            print("Client: Connection closed.")

if __name__ == "__main__":
    print("--- TCP Handshake Simulation ---")

    # Start the server in a separate thread
    server_thread = threading.Thread(target=server_program)
    server_thread.start()

    # Give the server a moment to start up and bind
    # The client will wait for server_ready_event, but a small sleep here
    # can help ensure the thread scheduler gives server_program a chance to run.
    time.sleep(0.1)

    # Start the client
    client_program()

    # Wait for the server thread to complete
    server_thread.join()

    print("--- Simulation Finished ---")
