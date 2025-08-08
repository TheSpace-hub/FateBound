"""
Этот модуль обрабатывает ввод от пользователя.
"""

import pygame as pg
import pygame.constants as pgc


class Input:
    """
    Класс Input для обработки ввода от пользователя
    """

    def __init__(self):
        self.keys_down = set()
        self.keys_pressed = -1
        pygame_keys = (pgc.KMOD_LSHIFT, pgc.KMOD_RSHIFT, pgc.KMOD_SHIFT,
                       pgc.KMOD_LCTRL, pgc.KMOD_RCTRL, pgc.KMOD_CTRL, pgc.KMOD_LALT,
                       pgc.KMOD_RALT, pgc.KMOD_ALT, pgc.KMOD_LMETA, pgc.KMOD_RMETA,
                       pgc.KMOD_META, pgc.KMOD_CAPS, pgc.KMOD_NUM, pgc.KMOD_MODE)
        keys_aliases = (
            'lshift', 'rshift', 'shift', 'lctrl', 'rctrl', 'ctrl', 'lalt', 'ralt', 'alt', 'lmeta', 'rmeta', 'meta',
            'caps',
            'num', 'mode')
        self.modifier_key_names = dict(zip(pygame_keys, keys_aliases))

    @staticmethod
    def is_key_down(key: int):
        """
        Проверить, нажата ли клавиша

        :param key: клавиша для проверки
        """
        return pg.key.get_pressed()[key]

    def get_entered_key(self):
        """
        Получить нажатую клавишу

        :return: код нажатой клавиши или None, если клавиша не нажата
        """
        if self.keys_pressed != -1:
            return self.keys_pressed
        return None

    def get_entered_symbol(self):
        """
        Получить введенный символ

        :return: символ, соответствующий нажатой клавише, или None, если символ не может быть получен
        """
        if 97 <= self.keys_pressed <= 122 or 48 <= self.keys_pressed <= 57:
            return chr(self.keys_pressed)
        return None

    def update(self):
        """
        Обновить состояние ввода
        """
        self.keys_pressed = -1

    def handle_event(self, event):
        """
        Обработать событие ввода

        :param event: событие для обработки
        """
        if event.type == pg.KEYDOWN:
            self.keys_pressed = event.key
