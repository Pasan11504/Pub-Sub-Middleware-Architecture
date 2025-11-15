import socket
import threading
import sys
import time

class BasicServer:
    def __init__(self, port):
        self.host = '0.0.0.0'
        self.port = port
        self.server_socket = None
        self.running = False
        
    def start(self):
        """Start the server and listen for connections"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.server_socket.settimeout(1.0)  # Add timeout to make server responsive to Ctrl+C
            self.running = True
            
            print(f" Server started on port {self.port}")
            print(" Waiting for connections...")
            print(" Type 'terminate' on client to stop connection")
            print(" Press Ctrl+C to stop the server")
            
            while self.running:
                try:
                    # Accept with timeout to make Ctrl+C responsive
                    client_socket, client_address = self.server_socket.accept()
                    print(f" New connection from {client_address}")
                    
                    # Handle client in a separate thread
                    client_thread = threading.Thread(
                        target=self.handle_client, 
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.timeout:
                    # Timeout occurred, just continue the loop to check self.running
                    continue
                except Exception as e:
                    if self.running:
                        print(f" Error accepting connection: {e}")
                    break
                    
        except Exception as e:
            print(f" Server error: {e}")
        finally:
            self.stop()
            
    def handle_client(self, client_socket, client_address):
        """Handle communication with a single client"""
        client_id = f"{client_address[0]}:{client_address[1]}"
        
        try:
            while self.running:  # Check if server is still running
                try:
                    client_socket.settimeout(1.0)  # Make recv responsive to shutdown
                    message = client_socket.recv(1024).decode('utf-8')
                    
                    if not message:
                        print(f"🔌 Client {client_id} disconnected")
                        break
                        
                    if message.lower() == 'terminate':
                        print(f"  Client {client_id} requested termination")
                        break
                        
                    print(f" From {client_id}: {message}")
                    
                except socket.timeout:
                    continue  # Continue checking if server is running
                except Exception as e:
                    if self.running:  # Only log errors if server is meant to be running
                        print(f" Error with client {client_id}: {e}")
                    break
                    
        except Exception as e:
            print(f" Error in client handler {client_id}: {e}")
        finally:
            client_socket.close()
            print(f" Connection with {client_id} closed")
            
    def stop(self):
        """Stop the server"""
        print("\n Shutting down server...")
        self.running = False
        
        # Close server socket
        if self.server_socket:
            self.server_socket.close()
            print(" Server socket closed")
        
        print(" Server stopped completely")

def main():
    if len(sys.argv) != 2:
        print("Usage: python server.py <PORT>")
        sys.exit(1)
        
    try:
        port = int(sys.argv[1])
        server = BasicServer(port)
        
        # Handle graceful shutdown with Ctrl+C
        try:
            server.start()
        except KeyboardInterrupt:
            print("\n  Ctrl+C detected!")
            server.stop()
            
    except ValueError:
        print(" Error: PORT must be a number")
        sys.exit(1)
    except Exception as e:
        print(f" Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()