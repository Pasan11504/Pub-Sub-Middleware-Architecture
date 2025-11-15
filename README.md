
## **Simple Pub/Sub** 

This repository contains a simple Publish/Subscribe middleware implementation in Python which was done as an assignment for the subject of Service Oriented Computing (CSC 4222).  It demonstrates Tasks 1-3:
 basic client-server messaging (Task 1), publisher/subscriber roles (Task 2), and topic-based filtering (Task 3).



**Quick Links**

- **Task 1:** [Task1 — The Client-Server Application](Task1%20The%20Client-Server%20Application/)
- **Task 2:** [Task2 — Publishers and Subscribers](Task2%20Publishers%20and%20Subscribers/)
- **Task 3:** [Task3 — Topic-Based Filtering](Task3%20Topic-Based%20Filtering/)
- **Demos:** [`demos`](demos/) — recorded screencasts 



## **Task 1 — The Client-Server Application**

- **Goal:** Implement a basic client-server socket application where the server listens on a port and the client connects and sends text. Text typed on the client should appear on the server console. The client runs until the user types the `terminate` keyword.
- **How to run (example):**

	- Start the server on port `5000`:

		```powershell
		python server.py 5000
		```

		The server will print a short startup message and begin listening for clients.

	- Start a client that connects to the server (replace `127.0.0.1` with the server IP if running remotely):

		```powershell
		python client.py 127.0.0.1 5000
		```

	- Send a message from the client by typing on the client CLI, for example:

		`hello from client`

		That message should appear on the server console as standard output.

	- To terminate the client, type the exact keyword:

		`terminate`

		After typing `terminate` the client disconnects and exits; the server remains running and can accept new clients.

**Notes on Task 1 implementation**
- `server.py` accepts TCP connections and spawns a handler for each client. The handler reads messages and prints them to the server console.
- `client.py` connects to the server and reads user input from stdin. It sends typed lines to the server until `terminate` is entered.
- These programs use Python's `socket` and `threading` modules and are CLI-only as required.

## **Task 2 — Publishers and Subscribers**

- **Goal:** extend the client to specify role (`PUBLISHER` or `SUBSCRIBER`) so the server can route messages from publishers to subscribers.
- **How to run (example):**

    1.Start server:

    ```powershell
	python server.py 5000 
    ```
	2.Start two subscribers:

    ```powershell
	python client.py 127.0.0.1 5000 SUBSCRIBER
	```
    3.Start one publisher:

    ```powershell
	python client.py 127.0.0.1 5000 PUBLISHER
	```

    4.In publisher terminal type:
    ```powershell
    Hello subscribers
    ```

    5.In any subscriber terminal, typing text should not be forwarded to others (subscriber messages are not broadcast).
	
**Notes on Task 2 implementation**

- `server.py` accepts TCP connections and spawns a handler (thread) per client to support concurrent clients.
- Each client is launched with a third CLI argument that indicates its role:
    ```powershell
	python client.py 127.0.0.1 5000 PUBLISHER
	python client.py 127.0.0.1 5000 SUBSCRIBER
	```
- When a client typed line is received:
    - The server prints the message on its own console (for logging/debugging).
    - If the sender is a `PUBLISHER`, the server forwards that message (the plain text line) to every     connected SUBSCRIBER socket.
    - If the sender is a `SUBSCRIBER`, the server does not forward the message (subscribers do not rebroadcast).




## **Task 3 — Topic-Based Filtering**

**Goal**  
Improve Task 2 so publishers publish messages under a topic/subject and subscribers only receive messages for the topics they subscribed to.

**How it works**  
- `server.py` maintains a mapping of `topic -> set(of subscriber sockets)`.  
- Clients connect and provide role and topic as CLI args; the server registers subscribers under their topic and treats publishers as message sources for a specific topic.  
- When a `PUBLISHER` sends a line, the server forwards that line only to subscribers registered for the same topic.

**How to run (example)**  
- Start server:
```powershell
python server.py 5000
```
- start multiple publishers on different topics:
```powershell
python client.py 127.0.0.1 5000 PUBLISHER NEWS
python client.py 127.0.0.1 5000 PUBLISHER SPORTS
```
- start multiple subscribers each subscribing to a topic:
```powershell
python client.py 127.0.0.1 5000 SUBSCRIBER SPORTS
python client.py 127.0.0.1 5000 SUBSCRIBER NEWS
python client.py 127.0.0.1 5000 SUBSCRIBER TECH
```
- Publish a message from a PUBLISHER NEWS client — you can see that message arriving only on NEWS subscribers.
- Repeat for SPORTS (and see that TECH subscriber receives nothing if no publisher on TECH)

**Demo attachments**
- short screencast videos demonstrating Tasks 1, 2 and 3 (one video per task). 


	- [![Demo thumbnail](demos/Task1.png)](demos/Task1_demo.mp4)   **CLI exchange of messages and client termination**


	- [![Demo thumbnail](demos/Task2.png)](demos/Task2_demo.mp4)  **multiple clients with publisher/subscriber roles**


	- [![Demo thumbnail](demos/Task3.png)](demos/Task3_demo.mp4)  **publishers and subscribers exchanging topic-filtered messages**


