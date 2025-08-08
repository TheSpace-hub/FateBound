"""
Класс, представляющий экран загрузки уровня.
"""
from typing import TYPE_CHECKING
import os

import pygame as pg

from src.components.sprite import Sprite
from src.components import TextSprite

if TYPE_CHECKING:
    from src.game import Game


class LevelCover(Sprite):
    """Класс, представляющий экран загрузки уровня."""

    def __init__(self, game: 'Game', level: int, name: str, wait: int = 50):
        """
        Инициализация экрана загрузки уровня.

        :param game: Экземпляр игры.
        :param level: Номер уровня.
        :param name: Название уровня.
        :param wait: Время ожидания перед исчезновением экрана (по умолчанию 50).
        """
        super().__init__(game, (game.screen.get_size()[0], game.screen.get_size()[1] // 2))
        self.rect.y = self.image.get_size()[1] // 2

        self.wait: int = wait
        self.level: int = level
        self.name: str = name
        self.offset_of_text_as_percentage: float = 1

        self.running: bool = False

    def update(self):
        """
        Обновляет состояние экрана загрузки.

        Вызывает обновление отображения и проверяет,
        достигла ли прозрачность изображения нуля.
        """
        self.update_view()
        if self.image.get_alpha() == 0:
            pass

    def update_view(self):
        """
        Обновляет отображение экрана загрузки.

        Заполняет фон серым цветом, отображает границу и текст,
        а также управляет уменьшением прозрачности.
        """
        self.image.fill((32, 32, 32, 128))
        pg.draw.rect(self.image, (128, 128, 128),
                     pg.Rect(-5, 0, self.image.get_size()[0] + 10, self.image.get_size()[1]), 5)

        if self.offset_of_text_as_percentage > -1.5:
            self.offset_of_text_as_percentage -= max(0.075 * self.offset_of_text_as_percentage ** 2, 0.01) * self.game.delta_time * 50
        else:
            if not self.running:
                self.image.set_alpha(max(self.image.get_alpha() - 10, 0))
                self.running = self.image.get_alpha() == 0

        enemies_count: int = len(self.game.state.enemies)

        if self.game.state.level == 0:
            text = TextSprite(self.game, (0, 0), f'Лобби', 68,
                              (255, 255, 255), os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
            boundary_of_field_of_view: int = self.image.get_size()[0] // 2 + text.image.get_size()[0] // 2
            self.image.blit(text.image,
                            (self.image.get_size()[
                                 0] // 2 + self.offset_of_text_as_percentage * boundary_of_field_of_view,
                             self.image.get_size()[1] // 2))
            return

        text = TextSprite(self.game, (0, 0), f'{self.name} // {self.level}', 68,
                          (255, 255, 255), os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        enemies_count_text = TextSprite(self.game, (0, 0), f'Враги: {enemies_count}', 32,
                          (255, 255, 255), os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        boundary_of_field_of_view: int = self.image.get_size()[0] // 2 + text.image.get_size()[0] // 2
        enemies_boundary_of_field_of_view: int = self.image.get_size()[0] // 2 + enemies_count_text.image.get_size()[0] // 2
        self.image.blit(text.image,
                        (self.image.get_size()[0] // 2 + self.offset_of_text_as_percentage * boundary_of_field_of_view,
                         self.image.get_size()[1] // 2))
        self.image.blit(enemies_count_text.image,
                        (self.image.get_size()[0] // 2 + self.offset_of_text_as_percentage * enemies_boundary_of_field_of_view,
                         self.image.get_size()[1] // 2 + 150))
