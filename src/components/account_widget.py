from typing import TYPE_CHECKING

import os
from io import BytesIO

import pygame as pg
import requests

from src.components import TextSprite
from src.components.sprite import Sprite

if TYPE_CHECKING:
    from src.game import Game


class AccountWidget(Sprite):
    """Класс для отображения виджета аккаунта, включая аватар и имя пользователя."""

    def __init__(self, game: 'Game'):
        """
        Инициализация виджета аккаунта.

        :param game: Экземпляр игры, к которому принадлежит виджет.
        """
        super().__init__(game, (100, 80), (20, 20))
        self.update_view()

    def update_view(self):
        """Обновляет общий вид виджета, включая аватар и имя пользователя."""
        self.image = pg.Surface((100, 80), pg.SRCALPHA, 32).convert_alpha()
        self.update_avatar()  # Обновляем аватар пользователя
        self.update_username()  # Обновляем имя пользователя
        pg.draw.rect(self.image, (128, 128, 128), self.image.get_rect(), 2, 10)

    def update_username(self):
        """Обновляет отображение имени пользователя в виджете."""
        text = TextSprite(self.game,
                          (self.image.get_size()[0] // 2, self.image.get_size()[1] - 15),
                          self.game.account.data.display_name[:9], 8, (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def update_avatar(self):
        """Обновляет отображение аватара пользователя в виджете."""
        if self.game.account.data.default_avatar_id:
            response = requests.get(
                f'https://avatars.yandex.net/get-yapic/{self.game.account.data.default_avatar_id}/islands-middle'
            )
        else:
            response = requests.get(
                'https://avatars.yandex.net/get-yapic/0/islands-middle'
            )

        avatar = pg.image.load(BytesIO(response.content)).convert_alpha()
        mask = pg.Surface((84, 84), pg.SRCALPHA)
        pg.draw.circle(mask, (255, 255, 255, 255), (21, 21), 21)  # Создаем маску для круглого аватара
        avatar.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)  # Применяем маску к аватару
        self.image.blit(avatar, (self.image.get_size()[0] // 2 - 21, 10))  # Добавляем аватар на изображение виджета

    def update(self):
        self.update_view()
