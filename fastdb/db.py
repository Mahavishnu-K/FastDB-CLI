import typer
import requests
from rich.console import Console
from rich.table import Table

from . import config
from .auth import API_BASE_URL

app = typer.Typer()
console = Console()

@app.command(name="list")
def list_command(
    tables: bool = typer.Option(
        False, 
        "--tables", 
        "-t", 
        help="List tables in the current target database instead of databases."
    )
):
    token = config.get_config_value("auth_token")
    if not token:
        console.print("You are not logged in. Run [bold cyan]fastdb login[/bold cyan].")
        raise typer.Exit(code=1)

    if tables:
        list_tables_in_current_db(token)
    else:
        list_all_databases(token)

def list_all_databases(token: str):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        with console.status("[cyan]Fetching databases...", spinner="dots", spinner_style="cyan"):
            response = requests.get(f"{API_BASE_URL}/api/databases/", headers=headers)
            response.raise_for_status()
            databases = response.json()

        console.print()
        table = Table("Virtual Name", "Your Role", "Created At", title="Database List")
        for db in databases:
            table.add_row(db['virtual_name'], db['current_user_role'], db['created_at'])
        
        console.print(table)
        console.print()

    except requests.exceptions.HTTPError as e:
        console.print(f"[bold red]Failed to fetch databases:[/bold red] {e.response.text}")
        raise typer.Exit(code=1)

def list_tables_in_current_db(token: str):
    current_db = config.get_config_value("current_database")
    if not current_db:
        console.print("[bold red]No target database selected.[/bold red] Run `fastdb use <db_name>` first.")
        raise typer.Exit(code=1)
        
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Target-Database": current_db
    }

    console.print(f"Listing tables for database: [cyan]{current_db}[/cyan]")
    try:
        with console.status("[cyan]Fetching tables...", spinner="dots", spinner_style="cyan"):
            response = requests.get(f"{API_BASE_URL}/api/schema/tables", headers=headers)
            response.raise_for_status()
            table_names = response.json()

        if not table_names:
            console.print("No tables found in this database.")
            return

        console.print()
        table = Table("Table Name", title=f"Tables in '{current_db}'")
        for name in table_names:
            table.add_row(name)
        
        console.print(table)
        console.print()

    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", "An unknown error occurred.")
        console.print(f"[bold red]Failed to fetch tables:[/bold red] {detail}")
        raise typer.Exit(code=1)