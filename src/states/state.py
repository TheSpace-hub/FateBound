from typing import TYPE_CHECKING, TypeVar, cast

from abc import ABC

if TYPE_CHECKING:
    from src.game import Game
    from src.components import Sprite

T = TypeVar('T', bound='Sprite')


class State(ABC):
    """
    Основной класс для сцен
    """

    def __init__(self, game: 'Game'):
        self.game: 'Game' = game
        self.sprites: dict[str, 'Sprite'] = {}
        self.boot()

    def get_sprite(self, uuid: str, type_conversion: type[T] | None) -> T | None:
        if uuid in self.sprites:
            return cast(type_conversion, self.sprites[uuid])
        return None

    def add_sprite(self, uuid: str, obj: T) -> T:
        self.sprites[uuid] = obj
        return obj

    def boot(self):
        """
        Вызывается при создании
        """

    def update(self):
        """
        Вызывается каждый кадр
        """
        for sprite in self.sprites.values():
            sprite.update()

    def enter(self):
        """
        Вызывается, когда состояние становится текущим
        """

    def exit(self):
        """
        Вызывается, когда состояние больше не является текущим
        """
