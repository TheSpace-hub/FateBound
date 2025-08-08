"""
Внутриигровой интерфейс
"""
from typing import TYPE_CHECKING
import os
import random

import pygame as pg

from src.components.enemy import Selected
from src.components.sprite import Sprite
from src.components import Player, TextSprite, Enemy, ImageSprite
from src.components.text import TextAlign

if TYPE_CHECKING:
    from src.game import Game


class InGameInterface(Sprite):
    """Класс, представляющий интерфейс внутри игры."""

    def __init__(self, game: 'Game'):
        """
        Инициализация интерфейса игры.

        :param game: Экземпляр игры.
        """
        super().__init__(game, (1920, 1080))
        self.attack_image = ImageSprite(self.game, os.path.join('assets', 'images', 'attack.png'),
                                        scale=(44, 50))
        self.tip = ''

    def update_view(self):
        """
        Обновляет отображение интерфейса игрока.

        Очищает экран и перерисовывает элементы интерфейса:
        здоровье, энергию, радиус атаки и атаку игрока.
        """
        self.image.fill((0, 0, 0, 0))
        self.draw_health()
        self.draw_enemies_count()
        self.draw_attack_radius()
        self.draw_player_attack()
        self.draw_help()
        self.draw_tip()
        self.draw_level()

    def draw_tip(self):
        text = TextSprite(self.game, (30, 1000), self.tip, 16,
                          (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'),
                          TextAlign.LEFT)
        self.image.blit(text.image, text.rect)

    def draw_help(self):
        if self.game.state.level == 0:
            text = TextSprite(self.game, (960, 950), 'Нажмите на короля, чтобы войти в подземелье', 32,
                              (255, 255, 255),
                              os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
            self.image.blit(text.image, text.rect)
            return
        player: 'Player' = self.game.state.get_sprite('player', Player)
        if player.is_spawned:
            return

        text = TextSprite(self.game, (960, 950), 'Наведете на место спавна и нажмите Shift', 32,
                          (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def draw_attack_radius(self):
        """
        Рисует радиус атаки игрока на экране.

        Изменяет цвет круга в зависимости от состояния игрока.
        Если игрок движется, цвет будет красным, иначе — серым.
        """
        player: 'Player' = self.game.state.get_sprite('player', Player)
        if not player.is_spawned:
            return

        color = (128, 128, 128, 128)
        if player.acceleration_from_push.length() != 0:
            color = (128, 0, 0, 128)

        pg.draw.circle(self.image, color,
                       [self.game.screen.get_size()[0] / 2, self.game.screen.get_size()[1] / 2],
                       player.range_of_weapon, 2)

    def update_enemies_select(self):
        """
        Обновляет состояние выбора врагов.

        Устанавливает статус выбора для каждого врага в зависимости
        от того, может ли игрок его поразить или готов к атаке.
        """
        player: 'Player' = self.game.state.get_sprite('player', Player)
        if not player.is_spawned:
            return
        for enemy in list[Enemy](self.game.state.enemies):
            enemy.selected = Selected.CAN_NOT_BE_SELECTED
            if player.can_hit(enemy):
                enemy.selected = Selected.CAN_SELECTED
            if player.ready_to_hit(enemy):
                enemy.selected = Selected.SELECTED

    def draw_health(self):
        """
        Рисует индикатор здоровья игрока на экране.

        Отображает круг с текущим здоровьем игрока в центре.
        """
        player: 'Player' = self.game.state.get_sprite('player', Player)

        pg.draw.circle(self.image, (255, 0, 0), [50, 50], 20)
        text = TextSprite(self.game, (50, 50), str(player.health), 24,
                          (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def draw_enemies_count(self):
        """
        Рисует индикатор энергии игрока на экране.

        Отображает круг с текущей и максимальной энергией игрока.
        """
        pg.draw.circle(self.image, (0, 100, 255), [140, 50], 20)

        there, enemies = len(self.game.state.enemies), int(self.game.state.level ** 1.3 + 5)
        if self.game.state.level == 0:
            there, enemies = 0, 0
        text = TextSprite(self.game, (140, 50), f"{there}/{enemies}", 16,
                          (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def draw_level(self):
        """
        Рисует индикатор энергии игрока на экране.

        Отображает круг с текущей и максимальной энергией игрока.
        """
        pg.draw.circle(self.image, (192, 192, 192), [230, 50], 20)
        level = self.game.state.level
        text = TextSprite(self.game, (230, 50), str(level), 16,
                          (255, 255, 255),
                          os.path.join('assets', 'fonts', 'PressStart2P-Regular.ttf'))
        self.image.blit(text.image, text.rect)

    def draw_player_attack(self):
        """
        Рисует визуализацию атаки игрока.

        Если игрок атакует цель, отображает изображение атаки,
        поворачивая его на случайный угол.
        """
        player: 'Player' = self.game.state.get_sprite('player', Player)
        if not player.is_spawned:
            return
        if player.hit_target is not None and player.hit_speed - player.hit_cooldown < 10:
            hit_image: pg.Surface = self.attack_image.image.copy()
            mask = pg.Surface((57, 59), pg.SRCALPHA)
            pg.draw.rect(mask, (255, 255, 255, 255),
                         pg.Rect(0, 0, 57, 59))
            hit_image.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)
            hit_image = pg.transform.rotate(hit_image, random.randint(0, 360))
            self.image.blit(hit_image, player.hit_target.get_view_position())

    def update(self):
        """
        Обновляет состояние интерфейса.

        Вызывает обновление отображения интерфейса и состояния выбора врагов.
        """
        self.update_view()
        self.update_enemies_select()
