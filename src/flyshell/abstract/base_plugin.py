# src/flyshell/abstract/base_plugin.py

from flyshell import data
from flyshell.descriptors import confirm, stderr, stdin, stdout
from flyshell.parsing import FlagParser

from pathlib import Path
from typing import Any


class BasePlugin:
    name: str = "Unnamed Plugin"
    description: str = "No description provided."
    version: str = "1.0.0"
    author: str = "Unknown"
    identifier: str = ""
    usage: str = ""
    extended_help: str = ""
    api_keys: list[str] | None = None
    third_pty_libs: list[str] | None = None

    def __init__(self, context: dict) -> None:
        self.api_keys = list(self.api_keys) if self.api_keys else []
        self.third_pty_libs = list(self.third_pty_libs) if self.third_pty_libs else []
        self.context = context
        self.plugin_name = context.get("plugin_name", self.name)
        self.storage = context.get("storage", {})
        self.api_keys_data = context.get("api_keys", {})
        self.env_file_path = context.get("env_path", None)
        self.flags = FlagParser(self.name or self.__class__.__name__, is_plugin=False)
        self.on_load()

    def add_flag(self, name: str, short: str | None = None) -> FlagParser:
        return self.flags.add_flag(name, short=short)

    def parse_flags(self, args: str | list[str]) -> tuple[list[str], str] | None:
        return self.flags.parse(args)

    def get_api_key(self, key_name: str, default: Any = None) -> Any:
        if key_name in self.api_keys_data:
            return self.api_keys_data[key_name]
        target = key_name.lower()
        for k, v in self.api_keys_data.items():
            if k.lower() == target:
                return v
        return default

    def on_load(self) -> None:
        pass

    def on_unload(self) -> None:
        pass

    @property
    def stdin(self):
        return stdin

    @property
    def stdout(self):
        return stdout

    @property
    def stderr(self):
        return stderr

    @property
    def confirm(self):
        return confirm

    def execute(self, args: list) -> Any:
        raise NotImplementedError("Plugins must implement the execute method")

    def help(self) -> None:
        lines = [
            f"Plugin: {self.name} (v{self.version})",
            f"Description: {self.description}",
            f"Author: {self.author}",
        ]
        if self.usage:
            lines.append(f"Usage: {self.usage}")
        if self.extended_help:
            lines.append("\nDetails:")
            lines.append(self.extended_help)
        if self.api_keys:
            lines.append("\nThis plugin requires one or more API keys.")
        if self.third_pty_libs:
            lines.append("\nThis plugin requires third party dependencies.")
        stdout("\n".join(lines))

    def show_docs(self) -> bool:
        plugin_path = self.context.get("file_path")
        if plugin_path:
            p = Path(plugin_path)
            doc_file = (p.parent / "README.md") if p.is_file() else (p / "README.md")
            if doc_file.exists():
                stdout(f"Documentation: {self.name}")
                stdout(doc_file.read_text(encoding="utf-8"))
                stdout("End of docs")
                return True
        if self.__doc__:
            stdout(f"Documentation: {self.name}")
            stdout(self.__doc__.strip())
            stdout("End of docs")
            return True
        return False

    def get_data(self, key: str, default: Any = None) -> Any:
        return self.storage.get(key, default)

    def set_data(self, key: str, value: Any) -> None:
        self.storage[key] = value
        self.save_storage()

    def delete_data(self, key: str) -> bool:
        if key in self.storage:
            del self.storage[key]
            self.save_storage()
            return True
        return False

    def load_storage(self) -> dict:
        fresh_data = data.get_all_plugin_data(self.plugin_name)
        self.storage = fresh_data
        self.context["storage"] = fresh_data
        return self.storage

    def save_storage(self) -> None:
        existing_keys = set(data.get_all_plugin_data(self.plugin_name).keys())
        for stale_key in existing_keys - set(self.storage.keys()):
            data.delete_plugin_data(self.plugin_name, stale_key)
        for k, v in self.storage.items():
            data.set_plugin_data(self.plugin_name, k, v)
        self.context["storage"] = self.storage
