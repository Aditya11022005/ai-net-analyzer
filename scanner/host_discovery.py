import platform
import socket
import re
from scapy.all import ARP, Ether, srp
import ipaddress

def ping_host(ip):
    """
    Check if a host is alive using ping and return latency.
    """
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '1', '-W', '1', ip] if platform.system().lower() != 'windows' else ['ping', param, '1', '-w', '1000', ip]
    try:
        output = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=2, text=True)
        is_alive = output.returncode == 0
        latency = "N/A"
        
        if is_alive:
            # Simple parsing for time=X ms
            match = re.search(r'time=([\d\.]+)\s*ms', output.stdout)
            if match:
                latency = f"{match.group(1)}ms"
        
        return is_alive, latency
    except Exception:
        return False, "N/A"

def get_hostname(ip):
    """
    Get hostname from IP.
    """
    try:
        return socket.gethostbyaddr(ip)[0]
    except socket.herror:
        return "Unknown"

def arp_scan(network):
    """
    Perform ARP scan on a network range (e.g., '192.168.1.0/24').
    Requires root/admin privileges.
    """
    try:
        # Create ARP request packet
        arp = ARP(pdst=network)
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")
        packet = ether/arp

        # Send packet and receive response
        result = srp(packet, timeout=2, verbose=0)[0]

        discovered_hosts = []
        for sent, received in result:
            discovered_hosts.append({
                'ip': received.psrc,
                'mac': received.hwsrc
            })
        return discovered_hosts
    except Exception as e:
        print(f"ARP Scan Error (Likely missing privileges): {e}")
        return []

def discover_hosts(target_input):
    """
    General discovery: determines if target is single IP, range, or CIDR.
    """
    target_input = target_input.strip() # Strip whitespaces
    
    try:
        if '/' in target_input:
            network = ipaddress.ip_network(target_input, strict=False)
            hosts = [str(ip) for ip in network.hosts()]
        elif '-' in target_input:
            # ... existing range logic ...
            start_ip, end_ip = target_input.split('-')
            start_octets = start_ip.split('.')
            end_octet = end_ip.strip()
            if '.' not in end_octet:
                base = '.'.join(start_octets[:-1])
                hosts = [f"{base}.{i}" for i in range(int(start_octets[-1]), int(end_octet) + 1)]
            else:
                start = int(ipaddress.IPv4Address(start_ip))
                end = int(ipaddress.IPv4Address(end_ip))
                hosts = [str(ipaddress.IPv4Address(ip)) for ip in range(start, end + 1)]
        else:
            # Domain or Single IP Check
            try:
                # Check if it's already an IP
                ipaddress.ip_address(target_input)
                hosts = [target_input]
            except ValueError:
                # It's likely a domain, resolve it
                try:
                    ip = socket.gethostbyname(target_input)
                    print(f"[*] Resolved {target_input} to {ip}")
                    return [{
                        'ip': ip,
                        'hostname': target_input,
                        'mac': "Remote Target",
                        'latency': "DNS Resolved",
                        'status': 'Alive'
                    }]
                except socket.gaierror:
                    print(f"[!] Could not resolve domain: {target_input}")
                    return []
            
            # If it's a single IP, go back to our direct scan logic
            return [{
                'ip': target_input,
                'hostname': get_hostname(target_input),
                'mac': "Local/Self",
                'latency': "Direct Scan",
                'status': 'Checking...'
            }]

        # For local network, optionally try ARP first for MACs
        # (This is simplified; a real app might try ARP for the whole subnet if it makes sense)
        arp_results = {}
        if '/' in target_input or '-' in target_input:
             # Try ARP if scanning a range/subnet (heuristic)
             try:
                results = arp_scan(target_input)
                for item in results:
                    arp_results[item['ip']] = item['mac']
             except: pass

        final_hosts = []
        for ip in hosts:
            is_alive, latency = ping_host(ip)
            
            # Fallback: Many hosts block ping, try a quick port check (80, 443, 22)
            if not is_alive:
                for port in [80, 443, 22]:
                    try:
                        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                            s.settimeout(0.5)
                            if s.connect_ex((ip, port)) == 0:
                                is_alive = True
                                latency = "N/A (Port Alive)"
                                break
                    except: pass

            if is_alive:
                final_hosts.append({
                    'ip': ip,
                    'hostname': get_hostname(ip),
                    'mac': arp_results.get(ip, "Unknown"),
                    'latency': latency,
                    'status': 'Alive'
                })
        
        return final_hosts

    except Exception as e:
        print(f"Discovery Error: {e}")
        return []
