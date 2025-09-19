import typer
from .auth import login, logout, status
from .actions import use, run
from . import db

app = typer.Typer(
    name="fastdb",
    help="The official command-line interface for FastDB."
)

app.command()(login)
app.command()(logout)
app.command()(status)
app.command()(use)
app.command()(run)

app.add_typer(db.app, name="db", help="Manage your databases.")

if __name__ == "__main__":
    app()