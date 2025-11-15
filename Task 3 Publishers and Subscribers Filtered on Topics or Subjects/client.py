import socket
import sys
import threading

class PubSubClient:
    def __init__(self, server_ip, server_port, role, topic):
        self.server_ip = server_ip
        self.server_port = server_port
        self.role = role.upper()
        self.topic = topic
        self.client_socket = None
        self.connected = False
        
    def connect(self):
        """Connect to the server and register role & topic"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.server_ip, self.server_port))
            self.connected = True
            
            # sending  role and topic to the server
            registration_data = f"{self.role}|{self.topic}"
            self.client_socket.send(registration_data.encode('utf-8'))
            
            # Wait for registration acknowledgment
            ack = self.client_socket.recv(1024).decode('utf-8')
            
            if ack.startswith("ACK"):
                print(f" Connected as {self.role} to {self.server_ip}:{self.server_port}")
                print(f" You are a {self.role} on topic '{self.topic}'")
                
                if self.role == "PUBLISHER":
                    print(" Type messages to broadcast to subscribers of your topic")
                else:
                    print(" Listening for messages from publishers on your topic...")
                    
                print(" Type 'terminate' to exit")
                
                # Start thread to receive messages
                receive_thread = threading.Thread(target=self.receive_messages)
                receive_thread.daemon = True
                receive_thread.start()
                
                self.send_messages()
            else:
                print(f" Registration failed: {ack}")
                self.disconnect()
            
        except Exception as e:
            print(f" Failed to connect to server: {e}")
        finally:
            self.disconnect()
            
    def send_messages(self):
        """Send messages to server (mainly for publishers)"""
        try:
            while self.connected:
                message = input()
                
                if message.lower() == 'terminate':
                    self.client_socket.send(message.encode('utf-8'))
                    break
                    
                self.client_socket.send(message.encode('utf-8'))
                
        except Exception as e:
            if self.connected:
                print(f" Error sending message: {e}")
                
    def receive_messages(self):
        """Receive messages from server (mainly for subscribers)"""
        try:
            while self.connected:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message:
                    break
                if self.role == "SUBSCRIBER":
                    print(f" Received: {message}")
        except:
            pass  
            
    def disconnect(self):
        """Disconnect from server"""
        self.connected = False
        if self.client_socket:
            self.client_socket.close()
        print(" Disconnected from server")

def main():
    if len(sys.argv) != 5:
        print("Usage: python client.py <SERVER_IP> <SERVER_PORT> <ROLE> <TOPIC>")
        print("ROLE: PUBLISHER or SUBSCRIBER")
        print("TOPIC: Any topic name (e.g., SPORTS, NEWS, TECH)")
        sys.exit(1)
        
    try:
        server_ip = sys.argv[1]
        server_port = int(sys.argv[2])
        role = sys.argv[3]
        topic = sys.argv[4]
        
        if role.upper() not in ["PUBLISHER", "SUBSCRIBER"]:
            print(" Error: ROLE must be PUBLISHER or SUBSCRIBER")
            sys.exit(1)
            
        client = PubSubClient(server_ip, server_port, role, topic)
        client.connect()
        
    except ValueError:
        print(" Error: PORT must be a number")
    except Exception as e:
        print(f" Unexpected error: {e}")

if __name__ == "__main__":
    main()