# NetScan Intelligence - Mini Viva Questions & Answers

### 1. What is the core purpose of NetScan Intelligence?
**Answer:** NetScan Intelligence is an educational network scanner designed to discover hosts, scan ports, and provide rule-based insights into device types and service exposures on authorized networks.

### 2. How did you implement host discovery?
**Answer:** We used two methods: ICMP Ping (using the `ping` utility through Python's `subprocess`) and ARP Scanning (using the `scapy` library) for identifying active devices on the local network.

### 3. What is the advantage of using Multi-threading in your port scanner?
**Answer:** Port scanning is a network-bound task. By using a `ThreadPoolExecutor`, we can check multiple ports simultaneously rather than one by one, significantly reducing the total scan time.

### 4. How does the "AI Insight" work without an external API?
**Answer:** It uses a rule-based heuristic engine. It maps specific port combinations (e.g., 80/443 for web servers, 9100 for printers) and hostnames to predefined device categories and risk levels stored in a local Python dictionary.

### 5. Why did you include three different interfaces (CLI, GUI, Web)?
**Answer:** This demonstrates the versatility of modular Python code. The core "Scanner" logic is separated from the "UI" logic, allowing the same backend to power a terminal tool, a desktop app, and a web dashboard.

### 6. What libraries did you use?
**Answer:** 
- `scapy` for network packet manipulation.
- `flask` for the web backend.
- `customtkinter` for the modern desktop GUI.
- `rich` for the CLI styling.
- `socket` for the underlying port checks.

### 8. Can you explain the OSI 7 layers relevant to this scanner?
**Answer:** Our scanner primarily operates at Layer 2 (ARP/MAC), Layer 3 (IP/ICMP), and Layer 4 (TCP/UDP Ports). The "Discovery" phase is Layer 3, while "Port Scanning" is Layer 4.

### 9. What is the difference between TCP and UDP scanning?
**Answer:** TCP is connection-oriented (uses a 3-way handshake), making it reliable for detecting services like HTTP. UDP is connectionless and faster but harder to scan accurately as it doesn't always send a response back.

### 10. How does the system handle "Advanced" networking queries?
**Answer:** We have a local knowledge base (txt/pdf) that contains data on OSI models, TCP/UDP differences, and protocol definitions. The NetScan AI uses TF-IDF to retrieve these specific explanations when a user asks a question.
