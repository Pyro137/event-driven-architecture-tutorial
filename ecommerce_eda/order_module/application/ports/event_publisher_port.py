from abc import ABC,abstractmethod
from shared_kernel.events import BaseEvent


class EventPublisher(ABC):
    @abstractmethod
    def publish(self, event: BaseEvent) -> None: ...
    
    @abstractmethod
    def publish_raw(self,payload: dict) -> None: ...