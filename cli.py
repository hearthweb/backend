import typer
from cryptography.fernet import Fernet

from app import init
from app.auth.models.user import User
from app.database import init_db, session_scope

app = typer.Typer()


@app.callback()
def startup():
    init()


@app.command(
    help="Create a user",
)
def create_user(
    email: str = typer.Option(prompt=True),
    password: str = typer.Option(
        prompt=True,
        hide_input=True,
        confirmation_prompt=True,
    ),
):
    with session_scope() as session:
        user = User(email=email)
        user.set_password(password)
        session.add(user)
        session.commit()
        typer.secho(f"Created user {email}!", fg=typer.colors.GREEN)


@app.command(
    help="Generate secrets for use in configuration",
)
def generate_secrets():
    typer.echo(
        "TOTP_ENCRYPTION_KEY: "
        + typer.style(
            Fernet.generate_key().decode(),
            fg=typer.colors.GREEN,
        ),
    )


@app.command(
    "init-db",
    help="Initialize the database",
)
def init_db_():
    init_db()
    typer.secho("Database initialized!", fg=typer.colors.GREEN)


if __name__ == "__main__":
    app()
