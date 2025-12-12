from typing import List, Optional

from .container import Container


class PackagerResult:
    """
    Packager result. If the packaging operation was unsuccessful, the container list is empty.
    """

    def __init__(self, containers: Optional[List[Container]], duration: int, timeout: bool):
        self.containers = containers if containers is not None else []
        self.duration = duration
        self.timeout = timeout

    def get_containers(self) -> List[Container]:
        """
        Get list of containers necessary for the targeted packaging.
        
        Returns:
            Non-empty list if packaging was successful, otherwise an empty list.
        """
        return self.containers

    def get_duration(self) -> int:
        return self.duration

    def get(self, index: int) -> Container:
        return self.containers[index]

    def size(self) -> int:
        return len(self.containers)

    def is_success(self) -> bool:
        return len(self.containers) > 0

    def is_timeout(self) -> bool:
        return self.timeout

    def __str__(self) -> str:
        status = "success" if self.is_success() else "failure"
        return f"PackagerResult[{status}, containers={len(self.containers)}, duration={self.duration}ms, timeout={self.timeout}]"

    def __repr__(self) -> str:
        return self.__str__()

