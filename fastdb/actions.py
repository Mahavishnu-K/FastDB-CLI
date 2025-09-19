import typer
import requests
from rich.console import Console
from rich.table import Table
from typing_extensions import Annotated
from pathlib import Path

from . import config
from .auth import API_BASE_URL

app = typer.Typer()
console = Console()

def get_auth_headers() -> dict:
    token = config.get_config_value("auth_token")
    db_name = config.get_config_value("current_database")

    if not token:
        console.print("[bold red]Not logged in.[/bold red] Run `fastdb login` first.")
        raise typer.Exit(code=1)
    if not db_name:
        console.print("[bold red]No target database selected.[/bold red] Run `fastdb use <db_name>` first.")
        raise typer.Exit(code=1)
        
    return {
        "Authorization": f"Bearer {token}",
        "X-Target-Database": db_name,
        "Content-Type": "application/json"
    }

def run(
    query_string: Annotated[str, typer.Argument(help="The natural language or SQL query to execute.")],
    file: Annotated[Path, typer.Option(help="Path to a .sql file to execute.")] = None
):
    if file:
        try:
            query_string = file.read_text()
        except Exception as e:
            console.print(f"[bold red]Error reading file {file}:[/bold red] {e}")
            raise typer.Exit(code=1)

    headers = get_auth_headers()
    payload = {"command": query_string, "params": {}}

    try:
        with console.status("[cyan]Executing query...", spinner="dots", spinner_style="cyan") as status:
            response = requests.post(f"{API_BASE_URL}/api/query", headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
        
        console.print(f"[cyan]Success:[/cyan] {result['message']}")

        if result.get("generated_sql"):
            console.print("\n[bold]Executed SQL:[/]")
            console.print(f"[cyan]{result['generated_sql']}[/cyan]")
        
        console.print()
        if result.get("result") and result["result"].get("data"):
            res_data = result["result"]
            table = Table(*res_data['columns'], title="Query Results")
            for row in res_data['data']:
                table.add_row(*(str(v) for v in row.values()))
            console.print(table)
            console.print()

    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", "An unknown error occurred.")
        console.print(f"\n[bold red]Query Failed ({e.response.status_code}):[/bold red]")
        console.print(detail)
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"\n[bold red]An unexpected error occurred:[/bold red] {e}")
        raise typer.Exit(code=1)
    
def use(db_name: str = typer.Argument(..., help="The name of the database to set as active.")):
    config.update_config("current_database", db_name)
    console.print(f"Target database set to [cyan]{db_name}[/cyan].")