import argparse

from ticketforge.cli.output import (
    DIM,
    GREEN,
    colorize,
    format_custom_field_details,
    format_custom_field_table,
)
from ticketforge.cli.settings import SettingsStore
from ticketforge.client.custom_field_client import CustomFieldClient
from ticketforge.services.custom_field_service import CustomFieldService

_LIST_FIELDS_COMMAND = "list-fields"
_CREATE_FIELD_COMMAND = "create-field"
_UPDATE_FIELD_COMMAND = "update-field"
_DELETE_FIELD_COMMAND = "delete-field"


# --- Service wiring -----------------------------------------------------------
def create_custom_field_service(store: SettingsStore) -> CustomFieldService:
    """Wire saved credentials into a service. Raises ConfigurationError before `setup`."""
    settings = store.load()
    client = CustomFieldClient(settings.base_url, settings.username, settings.password)
    return CustomFieldService(client)


# --- Argument parsers ---------------------------------------------------------
def add_custom_field_id_argument(command: argparse.ArgumentParser) -> None:
    command.add_argument("id", help="custom field id")


def add_label_option(command: argparse.ArgumentParser) -> None:
    command.add_argument("--label", required=True)


def add_custom_field_parsers(
    subcommands: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    list_fields = subcommands.add_parser(_LIST_FIELDS_COMMAND, help="list your custom fields")
    list_fields.set_defaults(handler=handle_list_fields)

    create_field = subcommands.add_parser(_CREATE_FIELD_COMMAND, help="create a custom field")
    create_field.add_argument("name")
    add_label_option(create_field)
    create_field.set_defaults(handler=handle_create_field)

    update_field = subcommands.add_parser(
        _UPDATE_FIELD_COMMAND, help="change the label of a custom field"
    )
    add_custom_field_id_argument(update_field)
    add_label_option(update_field)
    update_field.set_defaults(handler=handle_update_field)

    delete_field = subcommands.add_parser(_DELETE_FIELD_COMMAND, help="delete a custom field")
    add_custom_field_id_argument(delete_field)
    delete_field.set_defaults(handler=handle_delete_field)


# --- Command handlers ---------------------------------------------------------
def handle_create_field(args: argparse.Namespace, store: SettingsStore) -> None:
    custom_field = create_custom_field_service(store).create_custom_field(args.name, args.label)
    print(f"{colorize('Created', GREEN)} custom field")
    print(format_custom_field_details(custom_field))


def handle_update_field(args: argparse.Namespace, store: SettingsStore) -> None:
    custom_field = create_custom_field_service(store).update_custom_field(args.id, args.label)
    print(f"{colorize('Updated', GREEN)} custom field")
    print(format_custom_field_details(custom_field))


def handle_delete_field(args: argparse.Namespace, store: SettingsStore) -> None:
    create_custom_field_service(store).delete_custom_field(args.id)
    print(f"{colorize('Deleted', GREEN)} custom field {args.id}")


def handle_list_fields(args: argparse.Namespace, store: SettingsStore) -> None:
    custom_fields = create_custom_field_service(store).list_custom_fields()
    if not custom_fields:
        print("No custom fields found.")
        return
    print(format_custom_field_table(custom_fields))
    print(colorize(f"\nShowing {len(custom_fields)} custom field(s) in total.", DIM))
