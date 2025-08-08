from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

from pygame import Surface, Rect, sprite, SRCALPHA

if TYPE_CHECKING:
    from src.game import Game


class Sprite(sprite.Sprite, ABC):
    def __init__(self, game: 'Game', size: tuple[int, int], pos: tuple[int, int] = (0, 0)):
        super().__init__()
        self.game: 'Game' = game
        self.image: Surface = Surface((size[0], size[1]), SRCALPHA, 32).convert_alpha()
        self.rect: Rect = self.image.get_rect()
        self.rect.x, self.rect.y = pos[0], pos[1]

    @abstractmethod
    def update_view(self):
        """
        Обновить изображение
        """
        self.image: Surface = Surface(
            (self.image.get_size()[0], self.image.get_size()[1]),
            SRCALPHA, 32).convert_alpha()

    def update(self):
        """
        Обновление каждый кадр
        """
