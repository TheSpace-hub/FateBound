"""
Кнопка
"""

from typing import TYPE_CHECKING, Callable
import os
from enum import Enum

import pygame as pg

from .text import TextSprite

from src.components.sprite import Sprite

if TYPE_CHECKING:
    from src.game import Game


class ButtonStatus(Enum):
    """Перечисление для статусов кнопки."""
    NONE = 0
    HOLD = 1
    PRESSED = 2
    HOVERED = 3


class ButtonView(Enum):
    """Перечисление для видов кнопки."""
    NORMAL = 0
    HOVERED = 1
    PRESSED = 2


class ButtonSprite(Sprite):
    """Класс для создания кнопки с текстом и обработкой событий мыши."""

    def __init__(self, game: 'Game', x: int, y: int, size_x: int, size_y: int, text: str,
                 func: Callable[[ButtonStatus], None] = None, enabled: bool = True):
        """
        Инициализация кнопки.

        :param game: Экземпляр игры, к которому принадлежит кнопка.
        :param x: Позиция по оси X.
        :param y: Позиция по оси Y.
        :param size_x: Ширина кнопки.
        :param size_y: Высота кнопки.
        :param text: Текст, отображаемый на кнопке.
        :param func: Функция обратного вызова для обработки статуса кнопки.
        :param enabled: Флаг, указывающий, доступна ли кнопка.
        """
        super().__init__(game, (size_x, size_y))
        self.rect.x = x
        self.rect.y = y

        self.x, self.y = x, y
        self.size_x, self.size_y = size_x, size_y
        self.text = text
        self.func = lambda status: print('Pressed') if status == ButtonStatus.PRESSED else print(end='')
        self.last_status = ButtonStatus.NONE
        self.last_view = ButtonView.NORMAL

        self.view: ButtonView = ButtonView.NORMAL

        self.enabled = enabled
        if func is not None:
            self.func = func

    def update_view(self):
        """Обновляет отображение кнопки в зависимости от её состояния."""
        color: dict[ButtonView, tuple[int, int, int]] = {
            ButtonView.PRESSED: (58, 58, 58),
            ButtonView.HOVERED: (23, 23, 23),
            ButtonView.NORMAL: (32, 32, 32),
        }
        if self.view == ButtonView.PRESSED or not self.enabled:
            self.image.fill((58, 58, 58))
        elif self.view == ButtonView.HOVERED:
            self.image.fill((23, 23, 23))
        elif self.view == ButtonView.NORMAL:
            self.image.fill((32, 32, 32))

        text = TextSprite(self.game, (self.image.get_size()[0] // 2, self.image.get_size()[1] // 2),
                          self.text, 24, (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def update(self):
        """
        Обновляет состояние кнопки и обрабатывает взаимодействие с мышью.

        Проверяет положение курсора мыши относительно кнопки и обновляет её состояние
        в зависимости от действий пользователя (нажатие и наведение).
        """

        if (self.x < pg.mouse.get_pos()[0] < self.x + self.size_x and self.y < pg.mouse.get_pos()[1]
                < self.y + self.size_y and self.enabled):
            if self.last_view != ButtonView.HOVERED or self.last_view != ButtonView.PRESSED:
                self.view = ButtonView.HOVERED
                self.update_view()
                if self.last_status == ButtonStatus.NONE:
                    self.game.audio.play('button_hover')
                    self.last_status = ButtonStatus.HOVERED
            if pg.mouse.get_pressed()[0]:
                self.view = ButtonView.PRESSED
                self.update_view()
                self.func(ButtonStatus.HOLD)
                self.last_status = ButtonStatus.HOLD
            elif self.last_status == ButtonStatus.HOLD:
                self.func(ButtonStatus.PRESSED)
                self.game.audio.play('button_click')
                self.last_status = ButtonStatus.NONE
        else:
            self.view = ButtonView.NORMAL
            self.update_view()
            self.last_status = ButtonStatus.NONE
