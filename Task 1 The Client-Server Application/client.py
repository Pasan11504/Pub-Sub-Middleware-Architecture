import socket
import sys
import threading

class BasicClient:
    def __init__(self, server_ip, server_port):
        self.server_ip = server_ip
        self.server_port = server_port
        self.client_socket = None
        self.connected = False
        
    def connect(self):
        """Connect to the server"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.server_ip, self.server_port))
            self.connected = True
            
            print(f"Connected to server at {self.server_ip}:{self.server_port}")
            print("Start typing messages (type 'terminate' to exit)")
            
            # Start a thread to listen for messages (for future tasks)
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            self.send_messages()
            
        except Exception as e:
            print(f"Failed to connect to server: {e}")
        finally:
            self.disconnect()
            
    def send_messages(self):
        """Send messages to server"""
        try:
            while self.connected:
                message = input()
                
                if message.lower() == 'terminate':
                    self.client_socket.send(message.encode('utf-8'))
                    break
                    
                self.client_socket.send(message.encode('utf-8'))
                
        except Exception as e:
            if self.connected:  # Only print error if we were connected
                print(f"Error sending message: {e}")
                
    def receive_messages(self):
        """Receive messages from server (placeholder for Task 2)"""
        try:
            while self.connected:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message:
                    break
                
        except:
            pass  # Expected when connection closes
            
    def disconnect(self):
        """Disconnect from server"""
        self.connected = False
        if self.client_socket:
            self.client_socket.close()
        print("Disconnected from server")

def main():
    if len(sys.argv) != 3:
        print("Usage: python client.py <SERVER_IP> <SERVER_PORT>")
        sys.exit(1)
        
    try:
        server_ip = sys.argv[1]
        server_port = int(sys.argv[2])
        
        client = BasicClient(server_ip, server_port)
        client.connect()
        
    except ValueError:
        print("Error: PORT must be a number")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()