import logging
from datetime import datetime, timezone
from typing import Dict, Optional

from azure.core.credentials import AccessToken
from azure.identity import DefaultAzureCredential
from azure.identity.aio import DefaultAzureCredential as AsyncDefaultAzureCredential

from core.common.disposable import IDisposable

# Segundos antes de la expiración en que se considera que el token necesita renovarse.
# Azure AD emite tokens de 1 hora; 5 min de buffer es la práctica recomendada.
_DEFAULT_REFRESH_BUFFER_SECONDS = 300
_ERR_DISPOSED = "AzureCredentialManager ya ha sido disposed"


class AzureCredentialManager(IDisposable):
    """Gestiona las credenciales de Azure (síncronas y asíncronas).

    Para uso con clientes del SDK de Azure (BlobServiceClient, SecretClient, etc.)
    el refresh de token es completamente automático a través del caché MSAL interno.

    Para uso directo de tokens (llamadas HTTP propias, contraseñas de BD, etc.),
    usar get_token() / get_token_async(), que implementan caché propio con
    renovación proactiva configurable mediante token_refresh_buffer.
    """

    def __init__(
        self,
        create_sync: bool = True,
        create_async: bool = True,
        token_refresh_buffer: int = _DEFAULT_REFRESH_BUFFER_SECONDS,
    ):
        self._logger = logging.getLogger(__name__)
        self.sync_credential: Optional[DefaultAzureCredential] = None
        self.async_credential: Optional[AsyncDefaultAzureCredential] = None
        self._disposed = False
        self._token_refresh_buffer = token_refresh_buffer
        self._sync_token_cache: Dict[str, AccessToken] = {}
        self._async_token_cache: Dict[str, AccessToken] = {}

        if create_sync:
            self.sync_credential = DefaultAzureCredential(
                exclude_interactive_browser_credential=False,
            )
            self._logger.debug("DefaultAzureCredential (sync) creado")

        if create_async:
            self.async_credential = AsyncDefaultAzureCredential(
                exclude_interactive_browser_credential=False,
            )
            self._logger.debug("DefaultAzureCredential (async) creado")

    @property
    def sync(self) -> Optional[DefaultAzureCredential]:
        if self._disposed:
            raise RuntimeError(_ERR_DISPOSED)
        return self.sync_credential

    @property
    def async_cred(self) -> Optional[AsyncDefaultAzureCredential]:
        if self._disposed:
            raise RuntimeError(_ERR_DISPOSED)
        return self.async_credential

    def _is_token_valid(self, token: AccessToken) -> bool:
        """Retorna True si el token no está expirado ni dentro del buffer de renovación."""
        now = datetime.now(timezone.utc).timestamp()
        return token.expires_on > (now + self._token_refresh_buffer)

    def get_token(self, *scopes: str) -> AccessToken:
        """Obtiene un AccessToken válido para los scopes dados (uso directo de token).

        Retorna el token cacheado si aún es válido. Si expiró o está dentro
        del buffer de renovación, solicita uno nuevo a DefaultAzureCredential
        y actualiza el caché.

        Args:
            scopes: Uno o más scopes de Azure AD (ej: "https://management.azure.com/.default").

        Returns:
            AccessToken con los campos .token (str) y .expires_on (Unix timestamp int).

        Raises:
            RuntimeError: Si el manager fue disposed o la credencial sync no está inicializada.
        """
        if self._disposed:
            raise RuntimeError(_ERR_DISPOSED)
        if not self.sync_credential:
            raise RuntimeError(
                "Credencial sincrónica no está inicializada (create_sync=False)"
            )

        cache_key = " ".join(sorted(scopes))
        cached = self._sync_token_cache.get(cache_key)

        if cached and self._is_token_valid(cached):
            self._logger.debug("Token sync válido en caché para: %s", cache_key)
            return cached

        self._logger.debug("Renovando token sync para: %s", cache_key)
        token = self.sync_credential.get_token(*scopes)
        self._sync_token_cache[cache_key] = token
        self._logger.debug(
            "Token sync renovado, expira en: %s",
            datetime.fromtimestamp(token.expires_on, tz=timezone.utc).isoformat(),
        )
        return token

    async def get_token_async(self, *scopes: str) -> AccessToken:
        """Obtiene un AccessToken válido de forma asíncrona (uso directo de token).

        Retorna el token cacheado si aún es válido. Si expiró o está dentro
        del buffer de renovación, solicita uno nuevo a AsyncDefaultAzureCredential
        y actualiza el caché.

        Args:
            scopes: Uno o más scopes de Azure AD (ej: "https://management.azure.com/.default").

        Returns:
            AccessToken con los campos .token (str) y .expires_on (Unix timestamp int).

        Raises:
            RuntimeError: Si el manager fue disposed o la credencial async no está inicializada.
        """
        if self._disposed:
            raise RuntimeError(_ERR_DISPOSED)
        if not self.async_credential:
            raise RuntimeError(
                "Credencial asíncrona no está inicializada (create_async=False)"
            )

        cache_key = " ".join(sorted(scopes))
        cached = self._async_token_cache.get(cache_key)

        if cached and self._is_token_valid(cached):
            self._logger.debug("Token async válido en caché para: %s", cache_key)
            return cached

        self._logger.debug("Renovando token async para: %s", cache_key)
        token = await self.async_credential.get_token(*scopes)
        self._async_token_cache[cache_key] = token
        self._logger.debug(
            "Token async renovado, expira en: %s",
            datetime.fromtimestamp(token.expires_on, tz=timezone.utc).isoformat(),
        )
        return token

    async def dispose(self) -> None:
        if self._disposed:
            return

        try:
            if self.async_credential:
                await self.async_credential.close()

            if self.sync_credential:
                self.sync_credential.close()

            self._sync_token_cache.clear()
            self._async_token_cache.clear()
            self._disposed = True
            self._logger.info("AzureCredentialManager disposed exitosamente")
        except Exception as e:
            self._logger.error(f"Error al cerrar credenciales de Azure: {e}")
            raise
