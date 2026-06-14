import os
from pathlib import Path
from typing import Optional
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Resolve the absolute path to the project root to find the .env file
ROOT_DIR = Path(__file__).resolve().parent.parent

# Explicitly load .env file
env_file_path = ROOT_DIR / ".env"
if env_file_path.exists():
    load_dotenv(env_file_path)


class Settings(BaseSettings):
    """
    Application settings managed via environment variables and Pydantic.
    Automatically reads from a .env file if present at the project root.
    """

    # --- Databricks Connection Settings ---
    # Example: "adb-xxxxxxxxx.x.azuredatabricks.net" or "xxxxxx.cloud.databricks.com"
    DATABRICKS_HOST: str = Field(
        ...,
        validation_alias="DATABRICKS_HOST"
    )

    # Example: "/sql/1.0/warehouses/xxxxxxxxxxxxxxxx"
    DATABRICKS_HTTP_PATH: str = Field(
        ...,
        validation_alias="DATABRICKS_HTTP_PATH"
    )

    # SecretStr hides the token value when printing/logging settings
    DATABRICKS_TOKEN: SecretStr = Field(
        ...,
        validation_alias="DATABRICKS_TOKEN"
    )

    # --- Optional Default Hierarchies ---
    DEFAULT_CATALOG: Optional[str] = Field(
        "main",
        validation_alias="DEFAULT_CATALOG"
    )
    DEFAULT_SCHEMA: Optional[str] = Field(
        "default",
        validation_alias="DEFAULT_SCHEMA"
    )

    # --- MCP Server Configurations ---
    ENV: str = Field("development", validation_alias="ENV")
    DEBUG: bool = Field(False, validation_alias="DEBUG")

    # Configuration for Pydantic Settings behavior
    model_config = SettingsConfigDict(
        # Looks for .env in the root directory
        env_file=os.path.join(ROOT_DIR, ".env"),
        env_file_encoding="utf-8",
        # If a variable isn't found in .env, look at system environment variables
        extra="ignore"
    )


# Instantiate a singleton settings object to import across the application
try:
    settings = Settings()
except Exception as e:
    import sys
    import json
    error_msg = {
        "error": f"Failed to load settings: {str(e)}",
        "type": type(e).__name__,
        "env_file_exists": env_file_path.exists()
    }
    sys.stderr.write(json.dumps(error_msg) + "\n")
    sys.stderr.flush()
    raise