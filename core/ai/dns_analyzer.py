import socket
import requests
import whois

def get_http_headers(domain):
    """
    Fetch HTTP headers to identify server technology.
    """
    try:
        url = f"http://{domain}"
        response = requests.get(url, timeout=3)
        headers = response.headers
        server = headers.get('Server', 'Unknown Server')
        powered_by = headers.get('X-Powered-By', 'Unknown Tech')
        return {
            "server": server,
            "tech": powered_by,
            "headers": dict(headers)
        }
    except:
        return {"server": "Unreachable", "tech": "Unknown", "headers": {}}

def get_whois_info(domain):
    """
    Fetch WHOIS registration details.
    """
    try:
        w = whois.whois(domain)
        return {
            "registrar": w.registrar,
            "creation_date": str(w.creation_date),
            "expiration_date": str(w.expiration_date),
            "org": w.org,
            "country": w.country
        }
    except:
        return None

def brute_subdomains(domain):
    """
    Quickly check common subdomains for a domain.
    """
    common_subdomains = ['www', 'mail', 'ftp', 'blog', 'admin', 'dev', 'api']
    found = []
    print(f"[*] Brute-forcing subdomains for {domain}...")
    
    for sub in common_subdomains:
        target = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(target)
            found.append({"subdomain": target, "ip": ip})
        except:
            pass
    return found

def analyze_domain_full(domain):
    """
    Perform deep analysis of a domain.
    """
    print(f"[*] Starting Advanced Analysis for {domain}...")
    headers = get_http_headers(domain)
    subdomains = brute_subdomains(domain)
    whois_data = get_whois_info(domain)
    
    return {
        "domain": domain,
        "server_info": headers,
        "subdomains": subdomains,
        "whois": whois_data
    }
