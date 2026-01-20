from typing import Protocol, Dict, Any, Optional
# Protocolo para plugins de dominios con metodos parse y run.
# El atributo domain identifica el dominio del plugin.


class DomainPlugin(Protocol):
    domain: str

    def parse(self, text: str) -> Dict[str, Any]:
        ...

    def run(self, meta_state: Dict[str, Any]) -> Dict[str, Any]:
        ...


class DomainRegistry:
    def __init__(self):
        self._plugins: Dict[str, DomainPlugin] = {}

    def register(self, plugin: DomainPlugin) -> None:
        self._plugins[plugin.domain] = plugin

    def get(self, domain: str) -> Optional[DomainPlugin]:
        return self._plugins.get(domain)
