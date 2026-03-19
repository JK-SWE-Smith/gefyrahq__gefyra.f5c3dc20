import click
from gefyra.cli.console import info


@click.command()
@click.option(
    "-n",
    "--no-check",
    help="Do not check whether there is a new version",
    is_flag=True,
    default=False,
)
@click.pass_context
def version(ctx, no_check):
    """TODO: Implement this function"""
    from gefyra import __version__
    
    info(f"Gefyra version: {__version__}")
    
    if not no_check:
        info("Checking for updates...")
        try:
            from gefyra.updates import check_for_updates
            update_available = check_for_updates(__version__)
            if update_available:
                info("A new version is available!")
            else:
                info("You are using the latest version.")
        except ImportError:
            info("Could not check for updates.")
