from typing import TYPE_CHECKING
import os
from enum import Enum

import pygame as pg

from .text import TextSprite

from src.components.sprite import Sprite

if TYPE_CHECKING:
    from src.game import Game
    from src.components import ButtonSprite


class ResponseAnimation(Enum):
    """Перечисление для анимаций ответа."""
    NONE = 0
    ERROR = 1
    SUCCESS = 2


class AuthCodeInput(Sprite):
    """Класс для ввода кода аутентификации с визуальными эффектами и анимациями."""

    def __init__(self, game: 'Game', continue_button: 'ButtonSprite'):
        """
        Инициализация поля ввода кода аутентификации.

        :param game: Экземпляр игры, к которому принадлежит поле ввода.
        :param continue_button: Кнопка продолжения, связанная с вводом кода.
        """
        super().__init__(game, (810, 150))
        self.rect.x = self.game.screen.get_size()[0] // 2 - self.image.get_size()[0] // 2
        self.rect.y = self.game.screen.get_size()[1] // 2 - self.image.get_size()[1] // 2

        self.code = ''
        self.error_message = ''

        self.continue_button = continue_button

        self.response_animation = ResponseAnimation.NONE
        self.response_animation_state = 127

        self.update_view()

    def update_view(self):
        """Обновляет отображение поля ввода кода и сообщения об ошибке."""
        pg.draw.rect(self.image, (28, 28, 28), pg.Rect(0, 0, 810, 100))
        for i in range(16):
            if len(self.code) > i:
                self.draw_field_for_letter(i, self.code[i])
            else:
                self.draw_field_for_letter(i, '')

        if self.response_animation_state < -127:
            self.response_animation = ResponseAnimation.NONE
            self.response_animation_state = 127

        text = TextSprite(self.game, (0, 100), self.error_message, 16, (255, 0, 0),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        text.rect.center = pg.Rect(0, 100, 810, 50).center
        self.image.blit(text.image, text.rect)

    def draw_field_for_letter(self, index, letter):
        """
        Рисует поле для отдельной буквы кода.

        :param index: Индекс буквы в коде.
        :param letter: Символ для отображения в поле.
        """
        pg.draw.rect(self.image, (128, 128, 128), pg.Rect(10 + index * 50, 10, 40, 80), border_radius=10)
        if self.response_animation != ResponseAnimation.NONE:
            if self.response_animation == ResponseAnimation.ERROR:
                pg.draw.rect(self.image,
                             (
                                 255 - abs(self.response_animation_state), 128, 128
                             ),
                             pg.Rect(10 + index * 50, 10, 40, 80), 2, 10)
            elif self.response_animation == ResponseAnimation.SUCCESS:
                pg.draw.rect(self.image,
                             (
                                 128, 255 - abs(self.response_animation_state), 128
                             ),
                             pg.Rect(10 + index * 50, 10, 40, 80), 2, 10)
            self.response_animation_state -= 1

        text = TextSprite(self.game, (30 + index * 50, 50), letter, 32, (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def update(self):
        """Обновляет состояние поля ввода и обрабатывает ввод пользователя."""
        super().update()

        self.update_view()
        if self.game.input.get_entered_key() and self.response_animation == ResponseAnimation.NONE:
            if self.game.input.get_entered_key() == pg.K_BACKSPACE:
                self.code = self.code[:-1]
            elif self.game.input.get_entered_symbol():
                self.code += self.game.input.get_entered_symbol()
                if len(self.code) > 16:
                    self.code = self.code[:16]

    def play_error_animation(self):
        """Запускает анимацию ошибки."""
        self.response_animation = ResponseAnimation.ERROR
        self.response_animation_state = 127

    def play_success_animation(self):
        """Запускает анимацию успеха."""
        self.response_animation = ResponseAnimation.SUCCESS
        self.response_animation_state = 127
