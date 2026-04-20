import sys
import os

# Add parent directory to path to allow importing from scanner/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress
from main import run_network_scan
from scanner.reporter import save_report

console = Console()

def show_banner():
    banner = """
    [bold cyan]
    █▄ █ █▀▀ ▀█▀ █▀▀ █▀▀ ▄▀█ █▄ █
    █ ▀█ ██▄  █  ▄██ █▄▄ █▀█ █ ▀█
    [/bold cyan]
    [bold white]NetScan Intelligence[/bold white]
    [italic]Developed by: Aditya Pande, Uday Sutar, Kushal Thakkar[/italic]
    """
    console.print(Panel(banner, border_style="cyan"))

def display_results(results):
    if not results:
        console.print("[bold red]No live hosts discovered.[/bold red]")
        console.print("[yellow]Suggestions:[/yellow]")
        console.print("1. Check if the IP is correct and live.")
        console.print("2. Try running the project with [bold cyan]sudo[/bold cyan] for better results.")
        console.print("3. Ensure your firewall isn't blocking ICMP/Ping.")
        return

    table = Table(title="Scan Results", title_style="bold magenta", border_style="cyan")
    table.add_column("IP Address", style="white")
    table.add_column("Hostname", style="dim white")
    table.add_column("Type", style="green")
    table.add_column("Risk", style="bold red")
    table.add_column("Latency", style="cyan")
    table.add_column("Open Ports", style="yellow")

    for host in results:
        ports_str = ", ".join([str(p['port']) for p in host['ports']])
        table.add_row(
            host['ip'],
            host['hostname'],
            host['device_type'],
            host['risk_level'],
            host.get('latency', 'N/A'),
            ports_str
        )
    
    console.print(table)

def main_menu():
    current_results = []
    
    while True:
        show_banner()
        console.print("\n[bold yellow]Main Menu:[/bold yellow]")
        console.print("1. Scan Single IP / Domain")
        console.print("2. Scan Range (e.g., 192.168.1.1-50)")
        console.print("3. Scan Subnet (e.g., 192.168.1.0/24)")
        console.print("4. View Current Results")
        console.print("5. Export Report")
        console.print("6. Ask AI Question")
        console.print("7. Explain Scan Result")
        console.print("8. Exit")
        
        choice = console.input("\n[bold green]Select an option: [/bold green]")
        
        if choice in ['1', '2', '3']:
            target = console.input("[bold blue]Enter target: [/bold blue]")
            mode = console.input("[bold blue]Scan mode (fast/common): [/bold blue]") or "common"
            
            with Progress() as progress:
                task = progress.add_task("[cyan]Scanning...", total=None)
                current_results = run_network_scan(target, mode)
                progress.update(task, completed=100)
            
            display_results(current_results)
            
        elif choice == '4':
            display_results(current_results)
            
        elif choice == '5':
            if not current_results:
                console.print("[bold red]No data to export![/bold red]")
                continue
            
            fmt = console.input("[bold blue]Export format (json/csv/txt): [/bold blue]") or "json"
            name = console.input("[bold blue]Filename (default: report): [/bold blue]") or "report"
            path = save_report(current_results, fmt, name)
            console.print(f"[bold green]Report saved to: {path}[/bold green]")
            
        elif choice == '6':
            from main import ai_assistant
            query = console.input("[bold blue]Ask NetScan Intelligence: [/bold blue]")
            ans = ai_assistant.ask(query)
            console.print(Panel(f"[bold green]Answer:[/bold green]\n{ans['explanation']}\n\n[dim]Source: {ans['source']} | Confidence: {ans['confidence']}%[/dim]", title="NetScan Intelligence Research", border_style="green"))

        elif choice == '7':
            if not current_results:
                console.print("[bold red]No scan results to explain![/bold red]")
                continue
            ip = console.input("[bold blue]Enter IP to explain: [/bold blue]")
            host = next((h for h in current_results if h['ip'] == ip), None)
            if host:
                console.print(f"[bold cyan]AI Detailed Insight for {ip}:[/bold cyan]")
                console.print(host['insight_summary'])
                
                if host.get('dns_analysis'):
                    dns = host['dns_analysis']
                    console.print(f"\n[bold magenta]Domain Intelligence (Advanced):[/bold magenta]")
                    
                    if dns.get('whois'):
                        w = dns['whois']
                        console.print(f"[green]WHOIS Information:[/green]")
                        console.print(f"  • Registrar: {w.get('registrar')}")
                        console.print(f"  • Created:   {w.get('creation_date')}")
                        console.print(f"  • Org:       {w.get('org')}")
                        console.print(f"  • Country:   {w.get('country')}")

                    console.print(f"\n[green]Server Info:[/green]")
                    console.print(f"  • Server: {dns['server_info']['server']}")
                    console.print(f"  • Tech:   {dns['server_info']['tech']}")
                    
                    if dns['subdomains']:
                        console.print(f"- [dim]Subdomains Found:[/dim]")
                        for sub in dns['subdomains']:
                            console.print(f"  • {sub['subdomain']} ({sub['ip']})")

                console.print("\n[bold yellow]Service Explanations:[/bold yellow]")
                for expl in host['ai_explanations']:
                    console.print(f"- [yellow]Port {expl['port']}[/yellow]: {expl['summary']}")
            else:
                console.print("[bold red]IP not found in current scan.[/bold red]")

        elif choice == '8':
            console.print("[bold cyan]Goodbye![/bold cyan]")
            break
        else:
            console.print("[bold red]Invalid option![/bold red]")

if __name__ == "__main__":
    main_menu()
