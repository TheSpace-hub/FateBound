import logging
from typing import TYPE_CHECKING

from random import randint
import os
import pygame as pg

from pygame import Vector2

from src.components import ImageSprite
from src.components.player import Player, ViewDirection


if TYPE_CHECKING:
    from src.game import Game
    from src.components import GameField


class Selected:
    """
        Класс, представляющий состояние выбора объекта.
        """
    CAN_NOT_BE_SELECTED = 0
    CAN_SELECTED = 1
    SELECTED = 2


class Enemy(Player):
    """
           Инициализирует врага.

           Параметры:
           game (Game): Объект игры.
           start_pos (tuple[int, int]): Начальная позиция врага.
           speed (int): Скорость движения врага.
           """

    def __init__(self, game: "Game", start_pos: tuple[int, int], speed: int):
        super().__init__(game)
        self.texture = ImageSprite(
            self.game, os.path.join("assets", "images", "enemy.png"), scale=(44, 50)
        )
        self.position = start_pos
        self.speed: int = speed
        self.damage: int = 20
        self.health: int = 50

        self.selected: int = Selected.CAN_NOT_BE_SELECTED
        self.moving: bool = True

    def update_view(self):
        """
                Обновляет вид врага.

                Этот метод обновляет позицию врага на экране и
                обрабатывает его визуальные эффекты, такие как
                состояние здоровья и выбор.
                """
        game_field: "GameField" = self.game.state.get_sprite("game_field", None)
        target_player: "Player" = self.game.state.get_sprite("player", None)

        if game_field is None or target_player is None:
            return
        self.rect.x, self.rect.y = self.get_view_position()

        self.image.fill((0, 0, 255, 0))
        self.image.blit(
            pg.transform.flip(
                self.texture.image, self.view_direction == ViewDirection.LEFT, False
            ),
            (0, 0),
        )

        self.draw_select()

        if self.health == 0:
            self.image.set_alpha(max(self.image.get_alpha() - 15, 0))
            if self.image.get_alpha() == 0:
                del self

    def deal_damage(self, realizer_position: tuple[int, int], amount: int = 1):
        """
        Наносит урон врагу.

        Параметры:
        realizer_position (tuple[int, int]): Позиция источника урона.
        amount (int): Количество урона.
        """
        super().deal_damage(realizer_position, amount)

    def impact_from_damage(self):
        """
        Обрабатывает воздействие от полученного урона.
        """
        if self.acceleration_from_push.length() != 0:
            self.position = (

                self.position[0] + self.acceleration_from_push.x,
                self.position[1] + self.acceleration_from_push.y,
            )
            self.acceleration_from_push /= 1.1
            if self.acceleration_from_push.length() < 0.1:
                self.acceleration_from_push = Vector2()

    def get_view_position(self) -> tuple[int, int]:
        """
            Получает позицию для отображения врага на экране.

            Возвращает:
                tuple[int, int]: Координаты для отображения врага.
            """
        game_field: "GameField" = self.game.state.get_sprite("game_field", None)

        return (
            self.position[0]
            + self.game.screen.get_width() // 2
            - game_field.position[0]
            - 22,
            self.position[1]
            + self.game.screen.get_height() // 2
            - game_field.position[1]
            - 25,
        )

    def draw_select(self):
        """
                    Рисует визуальные эффекты выбора для врага.

                    В зависимости от состояния selected, рисует рамку и круг вокруг врага.
                    """
        if self.selected == Selected.CAN_NOT_BE_SELECTED:
            return

        colors: dict[int, tuple[int, int, int, int]] = {
            Selected.CAN_SELECTED: (128, 128, 128, 128),
            Selected.SELECTED: (255, 0, 0, 255),
        }

        color = colors[self.selected]

        pg.draw.line(self.image, color, [0, 10], [0, self.image.get_size()[1] - 10], 2)
        pg.draw.line(
            self.image,
            color,
            [self.image.get_size()[0] - 2, 10],
            [self.image.get_size()[0] - 2, self.image.get_size()[1] - 10],
            2,
        )
        pg.draw.line(self.image, color, [10, 0], [self.image.get_size()[0] - 10, 0], 2)
        pg.draw.line(
            self.image,
            color,
            [10, self.image.get_size()[1] - 2],
            [self.image.get_size()[0] - 10, self.image.get_size()[1] - 2],
            2,
        )

        pg.draw.circle(
            self.image,
            color,
            [self.image.get_size()[0] / 2, self.image.get_size()[1] / 2],
            10,
            2,
        )
        pg.draw.circle(
            self.image,
            color,
            [self.image.get_size()[0] / 2, self.image.get_size()[1] / 2],
            3,
        )



    def movement_input(self):
        """
           Обрабатывает ввод для движения врага.

           Враг будет двигаться в сторону игрока с определенной вероятностью.
           Если враг не может двигаться или игрок не найден, движение не происходит.
           """
        level_cover = self.game.state.get_sprite("level_cover", None)
        if not level_cover.running:
            return

        target_player: "Player" = self.game.state.get_sprite("player", None)
        if not target_player.is_spawned:
            return
        if randint(0, 100) == 10:
            self.moving = not self.moving

        if target_player is None:
            return

        direction: Vector2 = Vector2(
            target_player.position[0], target_player.position[1]
        ) - Vector2(self.position[0], self.position[1])
        if direction.length() > 20:
            velocity: Vector2 = (
                    direction.normalize() * self.speed * self.game.delta_time
            )
            if not self.moving:
                self.position = (
                    int(self.position[0] + velocity.x),
                    int(self.position[1] + velocity.y),
                )
        else:
            target_player.deal_damage(self.position, 10)

    def update(self):
        """
        Обновление каждый кадр
        """
        self.update_view()
        if self.health > 0:
            self.movement_input()
        self.impact_from_damage()
