"""
Игрок
"""
import logging
from typing import TYPE_CHECKING

import pygame as pg
from pygame import Vector2
import os

from src.components.map_generation import generator
from src.components.sprite import Sprite
from src.components.image import ImageSprite

if TYPE_CHECKING:
    from src.game import Game
    from src.components import Enemy
    from src.components import LevelCover
    from src.components import Tile
    from src.components import GameField


class ViewDirection:
    LEFT = 0
    RIGHT = 1
    UP = 2
    DOWN = 3


class Step:
    STOP = 0
    LEFT = 1
    RIGHT = 2


class Player(Sprite):
    """
    Спрайт игрока
    """

    def __init__(self, game: 'Game'):
        super().__init__(game, (44, 50),
                         (game.screen.get_width() // 2 - 22,
                          game.screen.get_height() // 2 - 25))
        self.textures: dict[str, ImageSprite] = {
            'down_stop': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'down_stop.png'),
                                     scale=(44, 50)),
            'left_stop': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'left_stop.png'),
                                     scale=(44, 50)),
            'right_stop': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'left_stop.png'),
                                      scale=(44, 50)).flip(True, False),
            'up_stop': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'up_stop.png'),
                                   scale=(44, 50)),

            'down_walk_1': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'down_walk.png'),
                                       scale=(44, 50)),
            'left_walk_1': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'left_walk_1.png'),
                                       scale=(44, 50)),
            'right_walk_1': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'left_walk_1.png'),
                                        scale=(44, 50)).flip(True, False),
            'up_walk_1': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'up_walk.png'),
                                     scale=(44, 50)),

            'down_walk_2': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'down_walk.png'),
                                       scale=(44, 50)).flip(True, False),
            'left_walk_2': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'left_walk_2.png'),
                                       scale=(44, 50)),
            'right_walk_2': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'left_walk_2.png'),
                                        scale=(44, 50)).flip(True, False),
            'up_walk_2': ImageSprite(self.game, os.path.join('assets', 'images', 'player', 'up_walk.png'),
                                     scale=(44, 50)).flip(True, False),
        }

        self.is_spawned: bool = False
        self.position: tuple[int, int] = (0, 0)
        self.view_direction: int = ViewDirection.RIGHT
        self.step: int = Step.STOP

        self.speed: int = 300
        self.acceleration_from_push: Vector2 = Vector2()
        self.health: int = 100
        self.energy: int = 50
        self.max_energy: int = 50  # Максимальное значение энергии
        self.range_of_weapon: int = 150
        self.damage_of_weapon: float = 50

        self.hit_cooldown: int = 0
        self.hit_speed: int = 10
        self.hit_target: 'Enemy' | None = None

        self.energy_recovery_timer: float = 0
        self.energy_recovery_rate: float = 0.5

        self.shift_hold: bool = False

    def update_view(self):
        """
        Обновление вида
        """

        self.image.fill((0, 0, 255, 0))
        if self.is_spawned:
            self.image.blit(
                self.get_player_now_image().image,
                (0, 0)
            )
        else:
            a = self.get_player_now_image().image.convert_alpha()
            a.set_alpha(0)
            self.image.blit(
                a,
                (0, 0)
            )

    def update(self):
        """
        Обновление каждый кадр
        """
        self.update_view()
        if self.health != 0 and self.is_spawned:
            self.movement_input()
            self.attack_input()
            self.energy_recovery()
        elif not self.is_spawned:
            self.teleport_input()
        self.impact_from_damage()

        if self.hit_cooldown > 0:
            self.hit_cooldown -= 1

    def tp_to_free_position(self):
        pos = generator.get_spawn_point()
        self.position = pos[0] * 40 - self.game.screen.get_width() // 2 - 22, pos[
            1] * 40 - self.game.screen.get_height() // 2 - 25

    def get_player_now_image(self) -> ImageSprite:
        direction: dict[int, str] = {
            ViewDirection.UP: 'up',
            ViewDirection.DOWN: 'down',
            ViewDirection.LEFT: 'left',
            ViewDirection.RIGHT: 'right',
        }
        step: dict[int, str] = {
            Step.STOP: 'stop',
            Step.LEFT: 'walk_1',
            Step.RIGHT: 'walk_2'
        }
        return self.textures[direction[self.view_direction] + '_' + step[self.step]]

    def teleport_input(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_LSHIFT] or keys[pg.K_RSHIFT]:
            if not self.shift_hold:
                self.teleport()
            self.shift_hold = True
        else:
            self.shift_hold = False

    def teleport(self):
        pos = (pg.mouse.get_pos()[0] - self.game.screen.get_width() // 2 + self.position[
            0], pg.mouse.get_pos()[1] - self.game.screen.get_height() // 2 + self.position[1])

        field: list[list['Tile']] = self.game.state.get_sprite('game_field', None).field
        player_rect = pg.Rect(self.game.screen.get_width() // 2 - 22,
                              self.game.screen.get_height() // 2 - 25, 44, 50)
        for y in range(len(field)):
            for x in range(len(field[y])):
                tile = field[y][x]
                tile_rect = pg.Rect(x * 40 - pos[0], y * 40 - pos[1], 40, 40)
                if player_rect.colliderect(tile_rect) and (tile is None or tile.collision):
                    return

        self.position = pos
        self.game.audio.play('tp')
        self.game.start_shake(30, 10)
        self.is_spawned = True

    def movement_input(self):
        """
        Считывание клавиш и движение
        """
        level_cover: 'LevelCover' = self.game.state.get_sprite('level_cover', None)
        if not level_cover.running:
            return

        game_field: 'GameField' = self.game.state.get_sprite('game_field', None)
        field: list[list['Tile' | None]] = game_field.field

        keys = pg.key.get_pressed()
        input_vector = Vector2()

        if keys[pg.K_a] or keys[pg.K_LEFT]:
            input_vector.x -= 1
            self.view_direction = ViewDirection.LEFT
        if keys[pg.K_d] or keys[pg.K_RIGHT]:
            input_vector.x += 1
            self.view_direction = ViewDirection.RIGHT
        if keys[pg.K_w] or keys[pg.K_UP]:
            input_vector.y -= 1
            self.view_direction = ViewDirection.UP
        if keys[pg.K_s] or keys[pg.K_DOWN]:
            input_vector.y += 1
            self.view_direction = ViewDirection.DOWN

        self.step = Step.STOP

        if input_vector.length() > 0:
            if self.is_spawned:
                self.game.audio.set_volume('walk', 1)
            velocity: Vector2 = input_vector.normalize() * self.speed * self.game.delta_time

            player_rect = pg.Rect(self.game.screen.get_width() // 2 - 22,
                                  self.game.screen.get_height() // 2 - 25, 44, 50)

            self.position = (
                self.position[0] + velocity.x,
                self.position[1] + velocity.y
            )

            position = self.position[0]
            if self.view_direction == ViewDirection.UP or self.view_direction == ViewDirection.DOWN:
                position = self.position[1]
            if int(position / 100) % 2 == 0:
                self.step = Step.LEFT
            else:
                self.step = Step.RIGHT

            for y in range(len(field)):
                for x in range(len(field[y])):
                    tile = field[y][x]
                    if tile is not None:
                        tile_rect = pg.Rect(x * 40 - self.position[0], y * 40 - self.position[1], 40, 40)
                        if tile.collision and player_rect.colliderect(tile_rect):
                            if self.is_spawned:
                                self.position = (
                                    self.position[0] - velocity.x,
                                    self.position[1] - velocity.y
                                )
        else:
            self.game.audio.set_volume('walk', 0)

    def impact_from_damage(self):
        """
        Обработка последствий от урона
        """

        game_field: 'GameField' = self.game.state.get_sprite('game_field', None)
        field: list[list['Tile' | None]] = game_field.field

        player_rect = pg.Rect(self.game.screen.get_width() // 2 - 22,
                              self.game.screen.get_height() // 2 - 25, 44, 50)

        if self.acceleration_from_push.length() != 0:
            self.position = (

                self.position[0] + self.acceleration_from_push.x,
                self.position[1] + self.acceleration_from_push.y,
            )
            for y in range(len(field)):
                for x in range(len(field[y])):
                    tile = field[y][x]
                    if tile is not None:
                        tile_rect = pg.Rect(x * 40 - self.position[0], y * 40 - self.position[1], 40, 40)
                        if tile.collision and player_rect.colliderect(tile_rect):
                            self.position = (
                                self.position[0] - self.acceleration_from_push.x,
                                self.position[1] - self.acceleration_from_push.y,
                            )
            self.acceleration_from_push /= 1.1
            if self.acceleration_from_push.length() < 0.1:
                self.acceleration_from_push = Vector2()

    def deal_damage(self, realizer_position: tuple[int, int], amount: int = 1):
        """
        Нанесение урона
        """
        if self.acceleration_from_push.length() != 0:
            return

        logging.info("Получен урон %s", self.__class__.__name__)
        self.game.start_shake(3, 5)
        if self.__class__.__name__ == 'Enemy':
            self.game.audio.play('player_hit')

        self.health = max(self.health - amount, 0)

        direction: Vector2 = (Vector2(self.position[0], self.position[1])
                              - Vector2(realizer_position[0], realizer_position[1]))
        if direction.length() == 0:
            direction.x += 0.1
        self.acceleration_from_push = direction.normalize() * 15

    def hit(self, enemy: 'Enemy'):
        if self.hit_cooldown == 0 and self.energy >= 5:
            self.hit_cooldown = self.hit_speed
            self.hit_target = enemy
            enemy.deal_damage(self.position, int(self.damage_of_weapon))

    def attack_input(self):
        enemies: list['Enemy'] = self.game.state.enemies
        for enemy in enemies:
            if self.ready_to_hit(enemy) and pg.mouse.get_pressed()[0]:
                self.hit(enemy)

    def ready_to_hit(self, enemy: 'Enemy') -> bool:
        return (enemy.get_view_position()[0] <= pg.mouse.get_pos()[0] <= enemy.get_view_position()[0] +
                enemy.image.get_size()[0] and
                enemy.get_view_position()[1] <= pg.mouse.get_pos()[1] <= enemy.get_view_position()[1] +
                enemy.image.get_size()[1] and
                (Vector2(enemy.get_view_position()) -
                 Vector2(self.game.screen.get_width() // 2 - 22,
                         self.game.screen.get_height() // 2 - 25)).length() < self.range_of_weapon)

    def can_hit(self, enemy: 'Enemy') -> bool:
        return (Vector2(enemy.get_view_position()) -
                Vector2(self.game.screen.get_width() // 2 - 22,
                        self.game.screen.get_height() // 2 - 25)).length() < self.range_of_weapon

    def energy_recovery(self):
        """
        Восстановление энергии со временем
        """
        self.energy_recovery_timer += self.game.delta_time
        if self.energy_recovery_timer >= self.energy_recovery_rate:
            if self.energy < self.max_energy:  # Проверка, чтобы не превышать максимум
                self.energy += 1
            self.energy_recovery_timer = 0
