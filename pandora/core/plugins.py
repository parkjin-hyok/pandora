import importlib
from typing import Any


class PluginLoader:
    def __init__(self):
        self.plugins: dict[str, Any] = {}

    def load(self, module_path: str, class_name: str) -> Any:
        full_key = f"{module_path}.{class_name}"
        if full_key in self.plugins:
            return self.plugins[full_key]

        module = importlib.import_module(module_path)
        plugin_class = getattr(module, class_name)
        plugin = plugin_class()
        self.plugins[full_key] = plugin
        return plugin
