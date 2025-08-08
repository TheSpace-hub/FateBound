"""Плашка с достижением"""

from typing import TYPE_CHECKING
import os

import pygame as pg

from src.components import ImageSprite
from src.components.sprite import Sprite
from .text import TextSprite, TextAlign

if TYPE_CHECKING:
    from src.game import Game


class Achievement(Sprite):
    """Класс для отображения плашки достижения с изображением, названием и описанием."""

    def __init__(self, game: "Game", image: str, name: str, description: str):
        """
        Инициализация плашки достижения.

        :param game: Экземпляр игры, к которому принадлежит достижение.
        :param image: Имя файла изображения достижения (без расширения).
        :param name: Название достижения.
        :param description: Описание достижения.
        """
        super().__init__(game, (640, 50))
        self.texture = ImageSprite(
            self.game, os.path.join("assets", "images", f"{image}.png"), (40, 40)
        )
        self.name: str = name
        self.description: str = description

        self.update_view()

    def update_view(self):
        """Обновляет отображение плашки достижения, включая фон, название и изображение."""
        pg.draw.rect(self.image, (128, 128, 128), pg.Rect(0, 0, 640, 50))
        name = TextSprite(
            self.game,
            (60, 5),
            self.name,
            16,
            (255, 255, 255),
            os.path.join("assets", "fonts", "PressStart2P-Regular.ttf"),
            TextAlign.LEFT
        )
        self.image.blit(name.image, name.rect)
        self.image.blit(self.texture.image, (5, 5))
