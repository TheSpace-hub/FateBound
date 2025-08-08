"""
Спрайт изображения
"""
from typing import TYPE_CHECKING, Self

import pygame as pg

from src.components.sprite import Sprite

if TYPE_CHECKING:
    from src.game import Game


class ImageSprite(Sprite):
    """
    Класс Sprite для загрузки и отображения изображений
    """

    def __init__(self, game: 'Game', path, scale: tuple[int, int] | None = None):
        super().__init__(game, (0, 0))
        self.image = pg.image.load(path)
        if scale is not None:
            self.change_scale(scale)
        self.rect = self.image.get_rect()

    def change_scale(self, scale: tuple[int, int]) -> Self:
        self.image = pg.transform.scale(
            self.image,
            scale
        )
        return self

    def flip(self, x: bool, y: bool) -> Self:
        self.image = pg.transform.flip(self.image, x, y)
        return self

    def update_view(self):
        pass
