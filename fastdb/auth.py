import typer
import requests
from getpass import getpass
from rich.console import Console
from rich.text import Text
from rich.align import Align

from . import config

console = Console()

API_BASE_URL = "http://localhost:8000"

FASTDB_BANNER = """
        ███████╗  █████╗  ███████╗ ████████╗ ██████╗  ██████╗ 
        ██╔════╝ ██╔══██╗ ██╔════╝ ╚══██╔══╝ ██╔══██╗ ██╔══██╗
        █████╗   ███████║ ███████╗    ██║    ██║  ██║ ██████╔╝
        ██╔══╝   ██╔══██║ ╚════██║    ██║    ██║  ██║ ██╔══██╗
        ██║      ██║  ██║ ███████║    ██║    ██████╔╝ ██████╔╝
        ╚═╝      ╚═╝  ╚═╝ ╚══════╝    ╚═╝    ╚═════╝  ╚═════╝ 
"""

def display_banner():
    banner_text = Text(FASTDB_BANNER)
    banner_text.stylize("bright_cyan")
        
    console.print()
    console.print(banner_text)
    console.print("           [bold cyan]Welcome to FastDB CLI! Your cloud database tool.[/bold cyan]")
    console.print("-" * 70)
    console.print()

def login():
    email = typer.prompt("Email")
    password = getpass("Password: ")

    try:
        with console.status("[cyan]Authenticating...", spinner="dots", spinner_style="cyan"):
            response = requests.post(
                f"{API_BASE_URL}/auth/login",
                json={"email": email, "password": password}
            )
            response.raise_for_status()

        token_data = response.json()
        config.update_config("auth_token", token_data["access_token"])
        display_banner()
    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", "Unknown error")
        console.print(f"\n[bold red]Login failed:[/bold red] {detail}")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"\n[bold red]An unexpected error occurred:[/bold red] {e}")
        raise typer.Exit(code=1)

def logout():
    config.update_config("auth_token", None)
    config.update_config("current_database", None)
    console.print("Logged out successfully.")

def status():
    token = config.get_config_value("auth_token")
    if not token:
        console.print("You are not logged in. Run [bold cyan]fastdb login[/bold cyan].")
        raise typer.Exit()

    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/api/users/me", headers=headers)
        response.raise_for_status()
        user_data = response.json()
        
        console.print()
        console.print(f"[bold green]Logged in as:[/] [cyan]{user_data['email']}[/]")
        
        current_db = config.get_config_value("current_database")
        if current_db:
            console.print(f"[bold]Target Database:[/] [cyan]{current_db}[/]")
        else:
            console.print("No target database selected. Run [bold cyan]fastdb use <db_name>[/bold cyan].")
        console.print()
        
    except requests.exceptions.HTTPError:
        console.print("[bold red]Your session has expired or is invalid.[/bold red] Please log in again.")
        config.update_config("auth_token", None)
        raise typer.Exit(code=1)
