from typing import Optional, Dict, Any

# Clase de Sesiones con las funcionalidades de obtener, establecer y limpiar sesiones activas.
# Mantiene una sesion activa por user_id en memoria.
# get_active: obtiene la sesion activa para un user_id.
# set_active: establece o actualiza la sesion activa para un user_id.
# clear_active: elimina la sesion activa para un user_id.
class SessionStore:
    def get_active(self, user_id: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def set_active(self, user_id: str, session: Dict[str, Any]) -> None:
        raise NotImplementedError

    def clear_active(self, user_id: str) -> None:
        raise NotImplementedError


class InMemorySessionStore(SessionStore):
    def __init__(self):
        self._active: dict[str, Dict[str, Any]] = {}

    def get_active(self, user_id: str) -> Optional[Dict[str, Any]]:
        return self._active.get(user_id)

    def set_active(self, user_id: str, session: Dict[str, Any]) -> None:
        self._active[user_id] = session

    def clear_active(self, user_id: str) -> None:
        self._active.pop(user_id, None)
