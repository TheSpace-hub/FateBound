from typing import TYPE_CHECKING
import os.path

import pygame as pg

from src.components.sprite import Sprite
from src.components.image import ImageSprite

if TYPE_CHECKING:
    from src.game import Game


class Tile(Sprite):
    """Класс, представляющий плитку игрового мира."""

    def __init__(self, game: 'Game', texture: str, collision: bool):
        """
        Инициализация плитки.

        :param game: Экземпляр игры.
        :param texture: Название текстуры плитки (без расширения).
        :param collision: Флаг, указывающий, происходит ли столкновение с плиткой.
        """
        super().__init__(game, (40, 40))
        self.texture: str = texture
        self.collision: bool = collision
        self.update_view()

    def update_view(self):
        """
        Обновляет отображение плитки.

        Заполняет плитку черным цветом и загружает текстуру,
        масштабируя её до размера плитки.
        """
        self.image.fill((0, 0, 0))  # Заливает фон черным цветом
        texture = pg.transform.scale(
            ImageSprite(self.game, os.path.join('assets', 'textures', f'{self.texture}.png')).image,
            self.image.get_size()
        )
        texture.convert_alpha()
        texture.set_alpha(128)
        self.image.blit(texture, (0, 0))  # Накладывает текстуру на плитку
