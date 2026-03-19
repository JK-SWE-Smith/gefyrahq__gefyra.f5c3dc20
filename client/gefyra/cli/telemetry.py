import logging
import configparser
import uuid
from pathlib import Path

import click

from gefyra.configuration import __VERSION__
from gefyra.cli.utils import AliasedGroup, standard_error_handler


logger = logging.getLogger("gefyra")

########################################################################################
# Telemetry information
# We are collecting anonymous data about the usage of Gefyra as CLI
# All the data we collect is published here: ``
# This data is supposed to help us develop Gefyra and make it a better tool, prioritize
# issues and work on bugs, features and review of pull requests.
# If you do not which to send telemetry data this is totally fine.
# Just opt out via `gefyra telemetry off`.
########################################################################################

SENTRY_DSN = (
    "https://97c8c0409cb74a079a93f05021b329f0@o146863.ingest.sentry.io/4505119985172480"
)


import logging
import configparser
import uuid
from pathlib import Path

import click

from gefyra.configuration import __VERSION__
from gefyra.cli.utils import AliasedGroup, standard_error_handler


logger = logging.getLogger("gefyra")

########################################################################################
# Telemetry information
# We are collecting anonymous data about the usage of Gefyra as CLI
# All the data we collect is published here: ``
# This data is supposed to help us develop Gefyra and make it a better tool, prioritize
# issues and work on bugs, features and review of pull requests.
# If you do not which to send telemetry data this is totally fine.
# Just opt out via `gefyra telemetry off`.
########################################################################################

SENTRY_DSN = (
    "https://97c8c0409cb74a079a93f05021b329f0@o146863.ingest.sentry.io/4505119985172480"
)


class CliTelemetry:
    dir_name = '.gefyra'
    file_name = 'config.ini'

    def __init__(self):
        """Initialize the CliTelemetry object."""
        self.config_dir = Path.home() / self.dir_name
        self.config_path = self.config_dir / self.file_name
        self.tracker = None
        self.config = configparser.ConfigParser()
        if self.config_path.exists():
            self.load_config(self.config_path)

    def _init_tracker(self, user_id):
        """Initialize the Sentry tracker with the given user ID."""
        try:
            import sentry_sdk
            from sentry_sdk import init
            from sentry_sdk.integrations.logging import LoggingIntegration
            
            # Configure Sentry
            sentry_logging = LoggingIntegration(
                level=logging.INFO,
                event_level=logging.WARNING
            )
            
            init(
                dsn=SENTRY_DSN,
                integrations=[sentry_logging],
                release=f"gefyra@{__VERSION__}",
                user={"id": user_id},
                traces_sample_rate=0.1,
            )
            self.tracker = sentry_sdk
            logger.info("Telemetry tracker initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize telemetry tracker: {e}")
            self.tracker = None

    def _get_user_id(self, config):
        """Get the user ID from the config, or None if not found."""
        if config.has_option("telemetry", "user_id"):
            return config.get("telemetry", "user_id")
        return None

    def load_config(self, path):
        """Load configuration from the given path."""
        self.config.read(path)

    def create_config(self, path):
        """Create a new configuration file with a user ID."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        user_id = self.create_id()
        
        self.config["telemetry"] = {}
        self.config["telemetry"]["user_id"] = user_id
        self.config["telemetry"]["enabled"] = "true"
        
        with open(path, "w") as f:
            self.config.write(f)
        
        return user_id

    def create_id(self):
        """Create a new unique user ID."""
        return str(uuid.uuid4())

    def off(self):
        """Turn off telemetry."""
        self.config["telemetry"] = self.config.get("telemetry", {})
        self.config["telemetry"]["enabled"] = "false"
        
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w") as f:
            self.config.write(f)
        
        self.tracker = None
        logger.info("Telemetry disabled")

    def on(self, test=False):
        """Turn on telemetry."""
        # Ensure config exists
        if not self.config_path.exists():
            user_id = self.create_config(self.config_path)
        else:
            # Reload config to get latest state
            self.load_config(self.config_path)
            user_id = self._get_user_id(self.config)
            
            if not user_id:
                user_id = self.create_id()
                self.config["telemetry"] = self.config.get("telemetry", {})
                self.config["telemetry"]["user_id"] = user_id
                self.config["telemetry"]["enabled"] = "true"
                with open(self.config_path, "w") as f:
                    self.config.write(f)
            else:
                # Update enabled status
                self.config["telemetry"]["enabled"] = "true"
                with open(self.config_path, "w") as f:
                    self.config.write(f)
        
        # Initialize tracker unless in test mode
        if not test:
            self._init_tracker(user_id)
        
        logger.info("Telemetry enabled")


@click.group(
    name="telemetry", cls=AliasedGroup, help="Manage Gefyra's CLI telemetry settings"
)
@click.pass_context
def telemetry(ctx):
    pass


@telemetry.command("on", help="Turn on Gefyra's CLI telemetry")
@standard_error_handler
@click.pass_context
def on(ctx: click.Context):
    ctx.obj["telemetry"].on()


@telemetry.command("off", help="Turn off Gefyra's CLI telemetry")
@standard_error_handler
@click.pass_context
def off(ctx: click.Context):
    ctx.obj["telemetry"].off()


@telemetry.command("show", help="Shows Gefyra's current telemetry settings")
@standard_error_handler
@click.pass_context
def show(ctx: click.Context):
    if ctx.obj["telemetry"] and getattr(ctx.obj["telemetry"], "tracker", None):
        click.echo("Telemetry is enabled.")
    else:
        click.echo("Telemetry is disabled.")


@click.group(
    name="telemetry", cls=AliasedGroup, help="Manage Gefyra's CLI telemetry settings"
)
@click.pass_context
def telemetry(ctx):
    pass


@telemetry.command("on", help="Turn on Gefyra's CLI telemetry")
@standard_error_handler
@click.pass_context
def on(ctx: click.Context):
    ctx.obj["telemetry"].on()


@telemetry.command("off", help="Turn off Gefyra's CLI telemetry")
@standard_error_handler
@click.pass_context
@telemetry.command("off", help="Turn off Gefyra's CLI telemetry")
@standard_error_handler
@click.pass_context
def off(ctx: click.Context):
    """TODO: Implement this function"""
    ctx.obj["telemetry"].off()


@telemetry.command("show", help="Shows Gefyra's current telemetry settings")
@standard_error_handler
@click.pass_context
def show(ctx: click.Context):
    if ctx.obj["telemetry"] and getattr(ctx.obj["telemetry"], "tracker", None):
        click.echo("Telemetry is enabled.")
    else:
        click.echo("Telemetry is disabled.")
