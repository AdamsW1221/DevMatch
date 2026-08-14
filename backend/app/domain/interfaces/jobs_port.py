"""DevMatch — Puerto (contrato) para el cliente de búsqueda de empleos."""
from abc import ABC, abstractmethod

from app.domain.entities.job import Job


class JobsPort(ABC):
    """
    Contrato abstracto para proveedores de ofertas de trabajo.
    Permite intercambiar JSearch por cualquier otra fuente sin
    modificar la lógica de negocio.
    """

    @abstractmethod
    async def search(
        self,
        query: str,
        location: str = "remote",
        num_pages: int = 1,
    ) -> list[Job]:
        """
        Busca ofertas de trabajo que coincidan con la query.

        Args:
            query: Términos de búsqueda (ej: "Python developer FastAPI")
            location: Ubicación o "remote"
            num_pages: Número de páginas de resultados a obtener

        Returns:
            Lista de Job entities ordenadas por relevancia
        """
