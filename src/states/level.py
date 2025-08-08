import logging
import os
from concurrent.futures._base import Future
from random import randint
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING

from src.components import Player, GameField, Enemy, InGameInterface, LevelCover, King
from .state import State

if TYPE_CHECKING:
    from src.game import Game


class Level(State):
    """
    Класс, представляющий уровень игры.

    Этот класс управляет состоянием уровня, включая создание спрайтов игрока,
    врагов и интерфейса, а также обработкой логики обновления уровня.
    """

    def __init__(self, game: 'Game'):
        """
        Инициализирует уровень игры.

        :param game: Объект игры, с которым связан уровень.
        """
        self.enemies: list[Enemy | King] = []
        self.level: int = 0

        super().__init__(game)

    def boot(self):
        """
        Загружает спрайты для уровня.

        Этот метод создает необходимые спрайты для игрового поля, игрока,
        интерфейса и уровня, а также добавляет врагов на уровень.
        """

        self.game.audio.load_sound('walk', os.path.join('assets', 'sounds', 'walk.wav'))
        self.game.audio.load_sound('player_hit', os.path.join('assets', 'sounds', 'player_hit.wav'))
        self.game.audio.load_sound('tp', os.path.join('assets', 'sounds', 'tp.wav'))

        self.add_sprite('game_field', GameField(self.game, 0))
        self.add_sprite('player', Player(self.game))
        self.add_sprite('in_game_interface', InGameInterface(self.game))

        self.update_level(0)

    def enter(self):
        self.game.audio.play('walk', -1)
        self.game.audio.set_volume('walk', 0)

    def collect_level(self):
        game_field = self.get_sprite('game_field', GameField)

        if self.level == 0:
            king = self.add_sprite(
                'king',
                King(self.game, (-825, -475), 0)
            )

            self.enemies.append(king)
            self.get_sprite('player', Player).position = (-825, -425)
            self.get_sprite('player', Player).is_spawned = True

            self.add_sprite('level_cover', LevelCover(self.game, self.level, 'Лобби'))
            game_field.collected = True
            return

        for i in range(int(self.level ** 1.3 + 5)):
            enemy = self.add_sprite(
                f'enemy_{i}',
                Enemy(self.game, (randint(0, 900), randint(0, 900)), randint(350, 400))
            )
            self.enemies.append(enemy)

        self.get_sprite('player', Player).position = (500, 500)
        self.get_sprite('player', Player).is_spawned = False

        self.add_sprite('level_cover', LevelCover(self.game, self.level, 'Подземелье'))

        game_field.collected = True

    def update_level(self, new_level: int):
        """
        Переходит на следующий уровень.

        Этот метод увеличивает уровень на единицу, создает новое игровое поле
        и добавляет врагов в зависимости от текущего уровня. Также сбрасывает
        позицию игрока в начальную точку.
        """
        game_field = self.get_sprite('game_field', GameField)

        self.level = new_level
        game_field.update_for_level(self.level)

    def update(self):
        """
        Обновляет состояние уровня.

        Этот метод вызывается каждый кадр и проверяет здоровье врагов.
        Если здоровье врага меньше или равно нулю, он удаляется из списка.
        Если все враги уничтожены, вызывается метод для перехода на следующий уровень.
        """
        super().update()
        for enemy in self.enemies:
            if enemy.health <= 0:
                self.enemies.remove(enemy)
        game_field = self.get_sprite('game_field', GameField)
        if game_field.future.running():
            self.get_sprite('in_game_interface', InGameInterface).tip = 'Идёт создание уровня...'
        else:
            self.get_sprite('in_game_interface', InGameInterface).tip = ''

        if game_field.future.done() and not game_field.collected:
            self.collect_level()

        if game_field.field is not None and game_field.field != [] and game_field.future.done():
            if len(self.enemies) == 0:
                self.update_level(self.level + 1)
            elif self.get_sprite('player', Player).health <= 0:
                self.level = 0
                for enemy in self.enemies:
                    enemy.health = 0
                self.update_level(self.level)
                self.get_sprite('player', Player).health = 100


