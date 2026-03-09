import importlib
import inspect
import logging
import pkgutil
from typing import List, Type

from fastmcp import FastMCP
from core.di.dependency_injector import DependencyContainer
from core.mvc.base_controller import BaseController


class ControllerDiscovery:
    def __init__(self, container: DependencyContainer, fastmcp: FastMCP, package: str):
        self.container = container
        self.fastmcp = fastmcp
        self.controllers_instances: List = []
        self.registered_controllers: List[Type] = []

        self._discover(package)
        self._register_all_controllers()

    @staticmethod
    def create(
        container: DependencyContainer, fastmcp: FastMCP, package: str = "controllers"
    ):
        """Crea una instancia de ControllerDiscovery."""
        return ControllerDiscovery(container, fastmcp, package)

    def _discover(self, package: str):
        """
        Descubre automáticamente clases que heredan de BaseController en el paquete especificado
        y las registra dinámicamente.
        """
        package_path, package_prefix = self._get_package_info(package)

        for _, module_name, is_pkg in pkgutil.walk_packages(
            package_path, package_prefix
        ):
            full_module_name = self._build_full_module_name(
                module_name, package, package_prefix
            )
            module = self._import_module_safely(full_module_name)

            if module:
                self._discover_controllers_in_module(module)

    def _get_package_info(self, package: str) -> tuple[list[str], str]:
        """
        Obtiene la ruta y el prefijo del paquete importándolo.
        Si falla la importación, usa el string del paquete como ruta de directorio.

        Returns:
            tuple: (package_path, package_prefix)
        """
        try:
            package_module = importlib.import_module(package)
            package_path = package_module.__path__
            package_prefix = package_module.__name__ + "."
        except ImportError as e:
            logging.error(f"No se pudo importar el paquete {package}: {e}")
            package_path = [package]
            package_prefix = ""

        return package_path, package_prefix

    def _build_full_module_name(
        self, module_name: str, package: str, package_prefix: str
    ) -> str:
        """
        Construye el nombre completo del módulo según si `package_prefix` está disponible.

        Args:
            module_name: Nombre del módulo proveniente de pkgutil.walk_packages
            package: Nombre original del paquete
            package_prefix: Prefijo del paquete (vacío si falló la importación)

        Returns:
            str: Nombre completo del módulo
        """
        if package_prefix:
            # Ya incluye el prefijo completo
            return module_name
        else:
            return f"{package}.{module_name}"

    def _import_module_safely(self, full_module_name: str):
        """
        Importa un módulo de forma segura, registrando errores y devolviendo None si falla.

        Args:
            full_module_name: Nombre completo del módulo a importar

        Returns:
            Objeto del módulo si la importación tiene éxito; en caso contrario, None
        """
        try:
            return importlib.import_module(full_module_name)
        except ImportError as e:
            logging.error(f"No se pudo importar el módulo {full_module_name}: {e}")
            return None

    def _discover_controllers_in_module(self, module):
        """
        Descubre y registra clases controladoras en un módulo dado.

        Args:
            module: Objeto del módulo a inspeccionar para encontrar controladores
        """
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if self._is_controller_class(obj):
                self._register_controller_class(obj)

    def _is_controller_class(self, obj) -> bool:
        """
        Comprueba si un objeto es una clase controladora concreta (subclase de BaseController,
        no BaseController en sí, y no abstracta).

        Args:
            obj: Objeto a comprobar

        Returns:
            bool: True si `obj` es una clase controladora concreta; False en caso contrario
        """
        return (
            issubclass(obj, BaseController)
            and obj is not BaseController
            and not inspect.isabstract(obj)
        )

    def _register_controller_class(self, controller_cls: Type):
        """
        Registra una clase controladora si aún no ha sido registrada.

        Args:
            controller_cls: Clase controladora a registrar
        """
        if controller_cls not in self.registered_controllers:
            self.registered_controllers.append(controller_cls)
            logging.info(
                f"Controlador descubierto y registrado: {controller_cls.__name__}"
            )

    def _register_all_controllers(self):
        """
        Instancia y registra todas las clases que heredan de BaseController.
        """
        for controller_cls in self.registered_controllers:
            instance = controller_cls(
                container=self.container, fastmcp=self.fastmcp
            )
            self.controllers_instances.append(instance)
            logging.info(
                f"Controlador {controller_cls.__name__} instanciado y registrado."
            )
