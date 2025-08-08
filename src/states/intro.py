import os
import pygame as pg

from src.components import TextSprite
from .state import State


class Intro(State):
    """
    Заставка, отображаемая при запуске игры.

    Этот класс управляет загрузкой аудиофайлов и текстовых спрайтов,
    а также обработкой пользовательского ввода для перехода в меню.
    """

    def boot(self):
        """
        Загружает аудиофайлы и создает текстовые спрайты для заставки.

        Этот метод вызывается при инициализации состояния заставки.
        Загружаются звуки для заставки и кнопок, а также создаются спрайты
        для текста заставки и подсказки.
        """
        self.game.audio.load_sound('intro', os.path.join('assets', 'sounds', 'intro.wav'))
        self.game.audio.load_sound('button_click', os.path.join('assets', 'sounds', 'button_click.wav'))
        self.game.audio.load_sound('button_hover', os.path.join('assets', 'sounds', 'button_hover.wav'))

        self.add_sprite('intro_text', self._get_intro_text())
        self.add_sprite('tip_text', self._get_tip_text())

    def enter(self):
        self.game.audio.play('button_click')

    def update(self):
        """
        Обновляет состояние заставки.

        Этот метод вызывается каждый кадр. Проверяет, нажата ли клавиша
        SPACE, и если да, то переключает состояние игры на меню.
        """
        super().update()
        if self.game.input.is_key_down(pg.K_SPACE):
            self.game.change_state('Menu')

    def _get_intro_text(self) -> TextSprite:
        """
        Создает текстовый спрайт для заставки.

        :return: Объект TextSprite с текстом заставки.
        """
        text = TextSprite(self.game, (960, 540),
                          'Fate Bound', 32, (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf')
                          )
        return text

    def _get_tip_text(self) -> TextSprite:
        """
        Создает текстовый спрайт с подсказкой для пользователя.

        :return: Объект TextSprite с подсказкой о переходе в меню.
        """
        text = TextSprite(self.game, (960, 600),
                          'Нажмите ПРОБЕЛ чтобы перейти в меню', 16, (200, 200, 200),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf')
                          )
        return text
