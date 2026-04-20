import socket
from concurrent.futures import ThreadPoolExecutor

COMMON_PORTS = {
    21: 'FTP',
    22: 'SSH',
    23: 'Telnet',
    25: 'SMTP',
    53: 'DNS',
    80: 'HTTP',
    110: 'POP3',
    135: 'RPC',
    139: 'NetBIOS',
    143: 'IMAP',
    443: 'HTTPS',
    445: 'SMB',
    993: 'IMAPS',
    995: 'POP3S',
    1723: 'PPTP',
    3306: 'MySQL',
    3389: 'RDP',
    5432: 'PostgreSQL',
    5900: 'VNC',
    8000: 'Dev-Server',
    8080: 'HTTP-Alt',
    8888: 'Web-Proxy',
    9000: 'API-Port',
    9100: 'Printer',
    27017: 'MongoDB',
    6379: 'Redis'
}

def scan_port(ip, port):
    """
    Check if a single port is open on an IP.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1.0) # Increased timeout for reliability
            result = s.connect_ex((ip, port))
            if result == 0:
                # Optional: try simple banner grab
                try:
                    s.sendall(b"Hello\r\n")
                    banner = s.recv(1024).decode(errors='ignore').strip()
                except:
                    banner = ""
                return port, True, banner
    except:
        pass
    return port, False, ""

def scan_ports(ip, port_list):
    """
    Scan a list of ports on an IP using threading.
    """
    open_ports = []
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = {executor.submit(scan_port, ip, port): port for port in port_list}
        for future in futures:
            port, is_open, banner = future.result()
            if is_open:
                service = COMMON_PORTS.get(port, "Unknown")
                open_ports.append({
                    'port': port,
                    'service': service,
                    'banner': banner
                })
    return open_ports

def get_ports_to_scan(mode, custom_range=None):
    """
    Return a list of ports based on scan mode.
    """
    if mode == "fast":
        return [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3389, 8080]
    elif mode == "common":
        return list(COMMON_PORTS.keys())
    elif mode == "custom" and custom_range:
        try:
            start, end = map(int, custom_range.split('-'))
            return list(range(start, end + 1))
        except:
            return []
    return list(COMMON_PORTS.keys())
