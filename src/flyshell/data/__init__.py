# src/flyshell/data/__init__.py

from flyshell.data.auth import clear_auth, get_auth, set_auth
from flyshell.data.cache import StorageBuffer
from flyshell.data.config import delete_config, get_config, set_config
from flyshell.data.db_manager import (
    clear_all_caches,
    clear_cache,
    dump_all_caches,
    dump_cache,
    get_buffer,
    get_cache_summary,
    get_connection,
    get_storage_size,
    initialise,
)
from flyshell.data.env import (
    create_env,
    delete_env_entry,
    get_env_path,
    read_env_file,
    set_env_entry,
)
from flyshell.data.history import append_history, clear_history, get_history
from flyshell.data.plugins import (
    delete_plugin_data,
    get_all_plugin_data,
    get_plugin_data,
    purge_all_plugin_data,
    purge_plugin,
    register_plugin,
    set_plugin_data,
)

__all__ = [
    "StorageBuffer",
    "append_history",
    "clear_all_caches",
    "clear_auth",
    "clear_cache",
    "clear_history",
    "create_env",
    "delete_config",
    "delete_env_entry",
    "delete_plugin_data",
    "dump_all_caches",
    "dump_cache",
    "get_all_plugin_data",
    "get_auth",
    "get_buffer",
    "get_cache_summary",
    "get_config",
    "get_connection",
    "get_env_path",
    "get_history",
    "get_plugin_data",
    "get_storage_size",
    "initialise",
    "purge_all_plugin_data",
    "purge_plugin",
    "read_env_file",
    "register_plugin",
    "set_auth",
    "set_config",
    "set_env_entry",
    "set_plugin_data",
]
