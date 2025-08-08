from typing import TYPE_CHECKING

import os
import pygame as pg

from src.components import ImageSprite, Enemy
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


class King(Enemy):
    """
           Инициализирует врага.

           Параметры:
           game (Game): Объект игры.
           start_pos (tuple[int, int]): Начальная позиция врага.
           speed (int): Скорость движения врага.
           """

    def __init__(self, game: "Game", start_pos: tuple[int, int], speed: int):
        super().__init__(game, start_pos, speed)
        self.texture = ImageSprite(
            self.game, os.path.join('assets', 'images', 'king.png'), scale=(44, 50)
        )
        self.damage: int = 0
        self.health: int = 1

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
        super().impact_from_damage()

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

    def update(self):
        """
        Обновление каждый кадр
        """
        self.update_view()
        self.impact_from_damage()
