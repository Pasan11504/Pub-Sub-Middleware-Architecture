import socket
import threading
import sys
import time

class PubSubServer:
    def __init__(self, port):
        self.host = '0.0.0.0'
        self.port = port
        self.server_socket = None
        self.publishers = []  # List of publisher sockets
        self.subscribers = []  # List of subscriber sockets
        self.running = False
        
    def start(self):
        """Start the server and listen for connections"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.server_socket.settimeout(1.0)  # Set timeout to make accept() non-blocking
            self.running = True
            
            print(f" PubSub Server started on port {self.port}")
            print(" Waiting for connections...")
            print(" Roles: PUBLISHER or SUBSCRIBER")
            print(" Press Ctrl+C to stop the server")
            
            while self.running:
                try:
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
                    # Timeout occurred, continue loop to check self.running
                    continue
                except Exception as e:
                    if self.running:
                        print(f" Error accepting connection: {e}")
                    
        except Exception as e:
            print(f" Server error: {e}")
        finally:
            self.stop()
            
    def handle_client(self, client_socket, client_address):
        """Handle communication with a single client"""
        client_id = f"{client_address[0]}:{client_address[1]}"
        client_role = None
        
        try:
            # First message from client should be their role
            role_message = client_socket.recv(1024).decode('utf-8').strip()
            
            if role_message.upper() == "PUBLISHER":
                client_role = "PUBLISHER"
                self.publishers.append(client_socket)
                print(f" Publisher registered: {client_id}")
                client_socket.send("ACK:REGISTERED_PUBLISHER".encode('utf-8'))
                
            elif role_message.upper() == "SUBSCRIBER":
                client_role = "SUBSCRIBER"
                self.subscribers.append(client_socket)
                print(f" Subscriber registered: {client_id}")
                client_socket.send("ACK:REGISTERED_SUBSCRIBER".encode('utf-8'))
                
            else:
                client_socket.send("ERROR:Invalid role. Use PUBLISHER or SUBSCRIBER".encode('utf-8'))
                client_socket.close()
                return
                
            # Handle ongoing communication based on role
            while self.running:
                try:
                    client_socket.settimeout(1.0)  # Make recv() non-blocking
                    message = client_socket.recv(1024).decode('utf-8')
                    
                    if not message:
                        print(f"🔌 {client_role} {client_id} disconnected")
                        break
                        
                    if message.lower() == 'terminate':
                        print(f"  {client_role} {client_id} requested termination")
                        break
                        
                    # If client is a publisher, broadcast to all subscribers
                    if client_role == "PUBLISHER":
                        print(f" Publisher {client_id}: {message}")
                        self.broadcast_to_subscribers(f"Publisher: {message}", client_socket)
                    else:
                        # Subscribers shouldn't be sending messages (in basic implementation)
                        print(f" Subscriber {client_id} sent: {message} (ignored)")
                        
                except socket.timeout:
                    continue  # Continue checking if server is running
                except Exception as e:
                    if self.running:  # Only log errors if server is meant to be running
                        print(f" Error with {client_role} {client_id}: {e}")
                    break
                    
        except Exception as e:
            print(f" Error with {client_role} {client_id}: {e}")
        finally:
            # Clean up
            if client_role == "PUBLISHER" and client_socket in self.publishers:
                self.publishers.remove(client_socket)
            elif client_role == "SUBSCRIBER" and client_socket in self.subscribers:
                self.subscribers.remove(client_socket)
                
            client_socket.close()
            print(f"🔌 {client_role} {client_id} connection closed")
            print(f" Current: {len(self.publishers)} publishers, {len(self.subscribers)} subscribers")
            
    def broadcast_to_subscribers(self, message, publisher_socket):
        """Broadcast message to all subscribers"""
        disconnected_subscribers = []
        
        for subscriber in self.subscribers:
            try:
                subscriber.send(message.encode('utf-8'))
            except:
                # Subscriber disconnected
                disconnected_subscribers.append(subscriber)
                
        # Remove disconnected subscribers
        for subscriber in disconnected_subscribers:
            self.subscribers.remove(subscriber)
            
    def stop(self):
        """Stop the server"""
        print("\n Shutting down server...")
        self.running = False
        
        # Close all client connections
        for publisher in self.publishers:
            try:
                publisher.close()
            except:
                pass
                
        for subscriber in self.subscribers:
            try:
                subscriber.close()
            except:
                pass
                
        # Close server socket
        if self.server_socket:
            self.server_socket.close()
            
        print(" All connections closed")
        print(" Server stopped completely")

def main():
    if len(sys.argv) != 2:
        print("Usage: python server.py <PORT>")
        sys.exit(1)
        
    try:
        port = int(sys.argv[1])
        server = PubSubServer(port)
        
        try:
            server.start()
        except KeyboardInterrupt:
            print("\n  Ctrl+C detected! Shutting down server...")
            server.stop()
            
    except ValueError:
        print(" Error: PORT must be a number")
    except Exception as e:
        print(f" Unexpected error: {e}")

if __name__ == "__main__":
    main()