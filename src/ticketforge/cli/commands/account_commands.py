import argparse
from getpass import getpass

from ticketforge.cli.output import BOLD, DIM, GREEN, colorize
from ticketforge.cli.settings import DEFAULT_BASE_URL, Settings, SettingsStore
from ticketforge.client.account_client import AccountClient
from ticketforge.client.ticket_client import TicketClient
from ticketforge.services.ticket_service import TicketService

_REGISTER_COMMAND = "register"
_SETUP_COMMAND = "setup"
_WHOAMI_COMMAND = "whoami"
_LOGOUT_COMMAND = "logout"


def add_credentials_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--username")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)


def add_account_parsers(
    subcommands: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    register = subcommands.add_parser(_REGISTER_COMMAND, help="create a TicketForge account")
    add_credentials_arguments(register)
    register.set_defaults(handler=handle_register)

    setup = subcommands.add_parser(_SETUP_COMMAND, help="log in and save credentials")
    add_credentials_arguments(setup)
    setup.set_defaults(handler=handle_setup)

    whoami = subcommands.add_parser(_WHOAMI_COMMAND, help="show the logged-in account")
    whoami.set_defaults(handler=handle_whoami)

    logout = subcommands.add_parser(_LOGOUT_COMMAND, help="remove saved credentials")
    logout.set_defaults(handler=handle_logout)


def prompt_credentials(args: argparse.Namespace) -> tuple[str, str]:
    """Ask only for what was not passed as a flag; the password is never a flag."""
    username = args.username or input("Username: ").strip()
    return username, getpass("Password: ")


def handle_register(args: argparse.Namespace, store: SettingsStore) -> None:
    username, password = prompt_credentials(args)
    AccountClient(args.base_url).register_user(username, password)
    print(
        f"{colorize('Account created', GREEN)} for {username}. "
        f"Run 'ticketforge {_SETUP_COMMAND}' to log in."
    )


def handle_setup(args: argparse.Namespace, store: SettingsStore) -> None:
    username, password = prompt_credentials(args)
    TicketService(TicketClient(args.base_url, username, password)).verify_credentials()
    store.save(Settings(base_url=args.base_url, username=username, password=password))
    print(f"{colorize('Logged in', GREEN)} as {colorize(username, BOLD)}. Settings saved.")


def handle_whoami(args: argparse.Namespace, store: SettingsStore) -> None:
    settings = store.load()
    print(f"{colorize(settings.username, BOLD)} {colorize('@ ' + settings.base_url, DIM)}")


def handle_logout(args: argparse.Namespace, store: SettingsStore) -> None:
    if store.delete():
        print(f"{colorize('Logged out', GREEN)}. Saved credentials removed.")
    else:
        print("You are not logged in.")
