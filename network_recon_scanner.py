import socket
import subprocess
from datetime import datetime

# Common ports and their associated services
COMMON_PORTS = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    8080: "HTTP-Proxy"
}

def resolve_target(domain):
    print(f"=== 1. IP Resolution for {domain} ===")
    try:
        ip_address = socket.gethostbyname(domain)
        print(f"Target Domain : {domain}")
        print(f"Resolved IP   : {ip_address}\n")
        return ip_address
    except socket.gaierror:
        print(f"[-] Could not resolve domain: {domain}\n")
        return None

def dns_lookup(domain):
    print(f"=== 2. DNS Records (nslookup) for {domain} ===")
    try:
        result = subprocess.run(
            ["nslookup", domain],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(result.stdout.strip())
    except Exception as e:
        print(f"[-] DNS lookup failed: {e}")
    print()

def scan_ports(ip_address):
    print(f"=== 3. Common Port Scan on {ip_address} ===")
    open_ports = []
    for port, service in COMMON_PORTS.items():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.8)
        result = sock.connect_ex((ip_address, port))
        if result == 0:
            print(f"[OPEN] Port {port:<5} ({service})")
            open_ports.append((port, service))
        sock.close()
    
    if not open_ports:
        print("No common open ports detected.")
    print()
    return open_ports

def grab_http_banner(domain):
    print(f"=== 4. HTTP Header / Banner Grabbing ===")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        sock.connect((domain, 80))
        request = f"HEAD / HTTP/1.1\r\nHost: {domain}\r\nConnection: close\r\n\r\n"
        sock.sendall(request.encode())
        response = sock.recv(1024).decode(errors="ignore")
        sock.close()
        
        for line in response.splitlines()[:6]:
            print(line)
    except Exception as e:
        print(f"[-] Could not grab HTTP banner: {e}")
    print()

if __name__ == "__main__":
    # Use a safe, authorized test target like scanme.nmap.org
    target_domain = input("Enter target domain (e.g., scanme.nmap.org): ").strip() or "scanme.nmap.org"
    print(f"\nStarting Reconnaissance at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    ip = resolve_target(target_domain)
    if ip:
        dns_lookup(target_domain)
        scan_ports(ip)
        grab_http_banner(target_domain)
