# src/flyshell/data/cache.py

from copy import deepcopy
from typing import Any


class StorageBuffer:
    def __init__(self) -> None:
        self.reset_state()

    def reset_state(self) -> None:
        # History
        self._history_added: list[dict[str, str]] = []
        self._history_cleared: bool = False

        # Core config
        self._config_upserts: dict[str, Any] = {}
        self._config_deletes: set[str] = set()

        # Plugins & plugin_kv
        self._plugins_registered: dict[str, str] = {}
        self._plugins_purged: set[str] = set()
        self._all_plugins_purged: bool = False
        self._plugin_kv_upserts: dict[str, dict[str, Any]] = {}
        self._plugin_kv_deletes: dict[str, set[str]] = {}

        # Auth
        self._auth_upsert: dict[str, str] | None = None
        self._auth_cleared: bool = False

    @property
    def is_dirty(self) -> bool:
        return bool(
            self._history_added
            or self._history_cleared
            or self._config_upserts
            or self._config_deletes
            or self._plugins_registered
            or self._plugins_purged
            or self._all_plugins_purged
            or any(self._plugin_kv_upserts.values())
            or any(self._plugin_kv_deletes.values())
            or self._auth_upsert is not None
            or self._auth_cleared
        )

    # --- History ---

    def append_history(self, command: str, timestamp: str) -> None:
        self._history_added.append({"command": command, "timestamp": timestamp})

    def clear_history(self) -> None:
        self._history_added.clear()
        self._history_cleared = True

    def merge_history(
        self, persisted: list[dict[str, str]], limit: int | None = None
    ) -> list[dict[str, str]]:
        base = [] if self._history_cleared else list(persisted)
        merged = base + [dict(item) for item in self._history_added]
        if limit is not None and limit > 0:
            return merged[-limit:]
        return merged

    # --- Core Config ---

    def set_config(self, key: str, value: Any) -> None:
        self._config_deletes.discard(key)
        self._config_upserts[key] = deepcopy(value)

    def delete_config(self, key: str) -> bool:
        existed_in_buffer = key in self._config_upserts
        self._config_upserts.pop(key, None)
        self._config_deletes.add(key)
        return existed_in_buffer

    def resolve_config(
        self,
        key: str,
        persisted_exists: bool,
        persisted_value: Any,
        default: Any = None,
    ) -> Any:
        if key in self._config_upserts:
            return deepcopy(self._config_upserts[key])
        if key in self._config_deletes or not persisted_exists:
            return default
        return persisted_value

    # --- Plugins & Plugin KV ---

    def register_plugin(self, plugin_name: str, installed_at: str) -> None:
        self._plugins_purged.discard(plugin_name)
        self._plugins_registered.setdefault(plugin_name, installed_at)

    def set_plugin_data(
        self, plugin_name: str, key: str, value: Any, installed_at: str
    ) -> None:
        self.register_plugin(plugin_name, installed_at)
        self._plugin_kv_deletes.get(plugin_name, set()).discard(key)
        self._plugin_kv_upserts.setdefault(plugin_name, {})[key] = deepcopy(value)

    def delete_plugin_data(self, plugin_name: str, key: str) -> bool:
        upserts = self._plugin_kv_upserts.get(plugin_name)
        existed_in_buffer = bool(upserts and key in upserts)
        if upserts:
            upserts.pop(key, None)
        self._plugin_kv_deletes.setdefault(plugin_name, set()).add(key)
        return existed_in_buffer

    def purge_plugin(self, plugin_name: str) -> bool:
        had_pending = plugin_name in self._plugins_registered or bool(
            self._plugin_kv_upserts.get(plugin_name)
        )
        self._plugins_registered.pop(plugin_name, None)
        self._plugin_kv_upserts.pop(plugin_name, None)
        self._plugin_kv_deletes.pop(plugin_name, None)
        self._plugins_purged.add(plugin_name)
        return had_pending

    def purge_all_plugin_data(self) -> None:
        self._plugins_registered.clear()
        self._plugins_purged.clear()
        self._plugin_kv_upserts.clear()
        self._plugin_kv_deletes.clear()
        self._all_plugins_purged = True

    def merge_all_plugin_data(
        self, plugin_name: str, persisted: dict[str, Any]
    ) -> dict[str, Any]:
        if self._all_plugins_purged or plugin_name in self._plugins_purged:
            merged: dict[str, Any] = {}
        else:
            merged = deepcopy(persisted)

        for del_key in self._plugin_kv_deletes.get(plugin_name, set()):
            merged.pop(del_key, None)

        for k, v in self._plugin_kv_upserts.get(plugin_name, {}).items():
            merged[k] = deepcopy(v)

        return merged

    def resolve_plugin_data(
        self,
        plugin_name: str,
        key: str,
        persisted_exists: bool,
        persisted_value: Any,
        default: Any = None,
    ) -> Any:
        merged = self.merge_all_plugin_data(
            plugin_name, {key: persisted_value} if persisted_exists else {}
        )
        return merged.get(key, default)

    # --- Auth ---

    def set_auth(
        self, username: str, pwd_hash: str, salt: str, created_at: str
    ) -> None:
        self._auth_cleared = False
        self._auth_upsert = {
            "username": username,
            "hash": pwd_hash,
            "salt": salt,
            "created_at": created_at,
        }

    def clear_auth(self) -> bool:
        had_pending = self._auth_upsert is not None
        self._auth_upsert = None
        self._auth_cleared = True
        return had_pending

    def resolve_auth(self, persisted: dict[str, str] | None) -> dict[str, str] | None:
        if self._auth_upsert is not None:
            return dict(self._auth_upsert)
        if self._auth_cleared:
            return None
        return dict(persisted) if persisted else None
