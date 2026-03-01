import socket
import sys
import time
import psutil
import requests
import subprocess
import speedtest
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

def get_local_ip() -> str:
    """Get local machine IP address."""
    try:
        return socket.gethostbyname(socket.gethostname())
    except (socket.error, OSError):
        return "Unavailable"

def get_public_ip() -> str:
    """Get public IP address from ipify API."""
    try:
        return requests.get("https://api.ipify.org", timeout=3).text
    except (requests.RequestException, requests.Timeout):
        return "Unavailable (offline?)"

def get_network_usage() -> tuple[str, str]:
    """Get network usage statistics in MB."""
    try:
        counters = psutil.net_io_counters()
        sent_mb = counters.bytes_sent / (1024 ** 2)
        recv_mb = counters.bytes_recv / (1024 ** 2)
        return f"{sent_mb:.2f} MB", f"{recv_mb:.2f} MB"
    except Exception as e:
        console.print(f"[red]Error getting network usage: {e}[/red]")
        return "N/A", "N/A"

def check_connection() -> str:
    """Check internet connectivity using ping."""
    try:
        # Cross-platform ping command
        param = "-c" if sys.platform != "win32" else "-n"
        subprocess.check_output(
            ["ping", param, "1", "8.8.8.8"],
            stderr=subprocess.DEVNULL,
            timeout=5
        )
        return "Online"
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return "Offline"

def get_speedtest_results(skip_speedtest: bool = False) -> tuple[str, str]:
    """Run speed test to get download/upload speeds in Mbps."""
    if skip_speedtest:
        return "Skipped", "Skipped"
    
    try:
        console.print("\n[bold yellow]Running speed test... (this may take a few seconds)[/bold yellow]")
        st = speedtest.Speedtest()
        st.get_best_server()
        download = st.download() / 1_000_000  # Mbps
        upload = st.upload() / 1_000_000      # Mbps
        return f"{download:.2f} Mbps", f"{upload:.2f} Mbps"
    except Exception as e:
        console.print(f"[red]Speed test failed: {e}[/red]")
        return "N/A", "N/A"

def show_dashboard(skip_speedtest: bool = False) -> None:
    """Display network statistics dashboard."""
    connection_status = check_connection()
    local_ip = get_local_ip()
    public_ip = get_public_ip()
    sent, received = get_network_usage()
    download, upload = get_speedtest_results(skip_speedtest)

    table = Table(title="🌐 Local Network Stats Dashboard", box=box.SIMPLE_HEAVY)
    table.add_column("Metric", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")

    table.add_row("Connection", connection_status)
    table.add_row("Local IP", local_ip)
    table.add_row("Public IP", public_ip)
    table.add_row("Data Sent", sent)
    table.add_row("Data Received", received)
    table.add_row("Download Speed", download)
    table.add_row("Upload Speed", upload)

    console.clear()
    console.print(Panel.fit(table, padding=(1, 2), border_style="blue"))

def main(refresh_interval: int = 5, skip_speedtest: bool = False) -> None:
    """Main loop with auto-refresh."""
    try:
        while True:
            show_dashboard(skip_speedtest)
            console.print(f"\n[dim]Refreshing in {refresh_interval} seconds... (Press Ctrl+C to exit)[/dim]")
            time.sleep(refresh_interval)
    except KeyboardInterrupt:
        console.print("\n[bold red]Exiting...[/bold red]")

if __name__ == "__main__":
    main()