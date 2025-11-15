import socket
import threading
import sys
import select

class PubSubServer:
    def __init__(self, port):
        self.port = port
        self.server_socket = None
        self.running = True  
        self.topics = {}
        self.clients_info = {}
        
    def start(self):
        """Start the server and listen for connections"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('0.0.0.0', self.port))
            self.server_socket.listen(5)
            self.server_socket.settimeout(1.0)  
            
            print(f" Topic-Based PubSub Server started on port {self.port}")
            print(" Waiting for connections...")
            print(" Format: PUBLISHER/SUBSCRIBER TOPIC_NAME")
            print(" Press Ctrl+C to stop the server")
            
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    print(f" New connection from {client_address}")
                    
                    client_thread = threading.Thread(
                        target=self.handle_client, 
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.timeout:
                    continue
                except OSError as e:
                    if self.running:
                        print(f" Socket error: {e}")
                    break
                    
        except KeyboardInterrupt:
            print("\n  Ctrl+C detected! Starting shutdown...")
        except Exception as e:
            print(f" Server error: {e}")
        finally:
            self.stop()
            
    def handle_client(self, client_socket, client_address):
        """Handle communication with a single client"""
        client_id = f"{client_address[0]}:{client_address[1]}"
        
        try:
            # First message from client should be their role and topic
            registration_data = client_socket.recv(1024).decode('utf-8').strip()
            parts = registration_data.split('|')
            
            if len(parts) != 2:
                client_socket.send("ERROR:Invalid registration format".encode('utf-8'))
                client_socket.close()
                return
                
            role, topic = parts
            
            if role.upper() not in ["PUBLISHER", "SUBSCRIBER"]:
                client_socket.send("ERROR:Invalid role. Use PUBLISHER or SUBSCRIBER".encode('utf-8'))
                client_socket.close()
                return
                
            role = role.upper()
            
            # Register client based on role
            if role == "PUBLISHER":
                self.clients_info[client_socket] = (role, topic, client_id)
                print(f" Publisher registered: {client_id} -> Topic: '{topic}'")
                client_socket.send(f"ACK:REGISTERED_PUBLISHER|{topic}".encode('utf-8'))
                
            elif role == "SUBSCRIBER":
                # Add to topics dictionary
                if topic not in self.topics:
                    self.topics[topic] = []
                self.topics[topic].append(client_socket)
                self.clients_info[client_socket] = (role, topic, client_id)
                
                print(f" Subscriber registered: {client_id} -> Topic: '{topic}'")
                client_socket.send(f"ACK:REGISTERED_SUBSCRIBER|{topic}".encode('utf-8'))
                
            # Handle ongoing communication
            while self.running:  
                try:
                    client_socket.settimeout(1.0)  
                    message = client_socket.recv(1024).decode('utf-8')
                    
                    if not message:
                        print(f"🔌 {role} {client_id} disconnected")
                        break
                        
                    if message.lower() == 'terminate':
                        print(f"  {role} {client_id} requested termination")
                        break
                        
                    # If client is a publisher, broadcast to subscribers of that topic
                    if role == "PUBLISHER":
                        print(f" Publisher {client_id} on '{topic}': {message}")
                        self.broadcast_to_topic_subscribers(topic, f"[{topic}] {message}", client_socket)
                    else:
                        # Subscribers shouldn't be sending messages 
                        print(f" Subscriber {client_id} sent: {message} (ignored)")
                        
                except socket.timeout:
                    continue  # Continue checking if server is running
                except Exception as e:
                    if self.running:  
                        print(f" Error with client {client_id}: {e}")
                    break
                    
        except Exception as e:
            print(f" Error with client {client_id}: {e}")
        finally:
            # Clean up
            self.unregister_client(client_socket, client_id)
            client_socket.close()
            
    def broadcast_to_topic_subscribers(self, topic, message, publisher_socket):
        """Broadcast message to all subscribers of a specific topic"""
        if topic not in self.topics:
            print(f" No subscribers for topic '{topic}'")
            return
            
        disconnected_subscribers = []
        
        for subscriber in self.topics[topic]:
            try:
                subscriber.send(message.encode('utf-8'))
            except:

                disconnected_subscribers.append(subscriber)
                
        # Remove disconnected subscribers
        for subscriber in disconnected_subscribers:
            self.topics[topic].remove(subscriber)
            if subscriber in self.clients_info:
                del self.clients_info[subscriber]
                
        print(f" Sent to {len(self.topics[topic])} subscribers on topic '{topic}'")
            
    def unregister_client(self, client_socket, client_id):
        """Remove client from all registrations"""
        if client_socket in self.clients_info:
            role, topic, _ = self.clients_info[client_socket]
            
            if role == "SUBSCRIBER" and topic in self.topics:
                if client_socket in self.topics[topic]:
                    self.topics[topic].remove(client_socket)
                    print(f"  Removed subscriber {client_id} from topic '{topic}'")
                
                # Remove topic if no subscribers left
                if len(self.topics[topic]) == 0:
                    del self.topics[topic]
                    print(f" Topic '{topic}' removed (no subscribers)")
            
            del self.clients_info[client_socket]
            
        print(f" Current topics: {list(self.topics.keys())}")
        total_subscribers = sum(len(subs) for subs in self.topics.values())
        print(f" Total subscribers: {total_subscribers}")
            
    def stop(self):
        """Stop the server"""
        print("\n Shutting down server...")
        self.running = False  # Signal all threads to stop
        
        # Close all client connections
        client_count = len(self.clients_info)
        for client_socket in list(self.clients_info.keys()):
            try:
                client_socket.close()
            except:
                pass
                
        # Close server socket
        if self.server_socket:
            self.server_socket.close()
            
        print(f" {client_count} client connections closed")
        print(" Server stopped completely")

def main():
    if len(sys.argv) != 2:
        print("Usage: python server.py <PORT>")
        sys.exit(1)
        
    try:
        port = int(sys.argv[1])
        server = PubSubServer(port)
        
        server.start()
            
    except ValueError:
        print(" Error: PORT must be a number")
    except Exception as e:
        print(f" Unexpected error: {e}")

if __name__ == "__main__":
    main()