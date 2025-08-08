"""
Это основной файл игры. Он отвечает за цикл игры и
изменение состояний.
"""
import logging
import math
import random
from typing import TYPE_CHECKING, Type

import sys
import pygame as pg
from pygame import K_ESCAPE

from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT, GAME_TITLE, FPS, BACKGROUND_COLOR
from src.states import AllStates
from src.audio import Audio
from src.input import Input
from src.oauth.account import Account
from src.logs import Logs

if TYPE_CHECKING:
    from src.states import State


class Game:
    """
    Основной класс игры
    """

    def __init__(self):
        Logs.init()
        pg.init()

        self.states: dict[Type['State'], 'State'] = {}
        self.state: 'State' | None = None
        self.account: Account = Account()
        self.screen: pg.Surface = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pg.NOFRAME)
        self.clock: pg.time.Clock = pg.time.Clock()
        self.input: Input = Input()
        self.audio: Audio = Audio()
        self.init_states()

        self.running: bool = True
        self.ms: int = 0
        self.delta_time: float = 0

        self.shake_time = 0
        self.shake_duration = 0
        self.shake_power = 0

        pg.display.set_caption(GAME_TITLE)

    def register_state(self, state: 'State'):
        self.states[state.__class__] = state

    def init_states(self):
        """
        Инициализация состояний
        """
        for state in AllStates.states.values():
            self.register_state(state(self))

        first_state_name = list(self.states.keys())[0].__name__
        self.change_state(first_state_name)

    def change_state(self, state: str):
        """
        Изменить сцену
        """
        state: Type['State'] = AllStates.states[state]
        if state not in self.states:
            logging.log(logging.ERROR, 'Сцена не зарегистрирована')
            return

        if self.state is not None:
            self.state.exit()

        self.state = self.states[state]
        self.state.enter()
        logging.info("Смена сцены на %s", str(self.state.__class__.__name__))

    def loop(self):
        """
        Основной цикл игры
        """
        while self.running:
            if self.input.is_key_down(K_ESCAPE):
                self.quit()
            self.ms = pg.time.get_ticks()
            self.delta_time = self.clock.tick(FPS) / 1000

            self.handle_events()

            self.update()
            self.draw()

    @staticmethod
    def quit():
        """
        Выход из игры
        """
        pg.quit()
        sys.exit()

    def handle_events(self):
        """
        Обработка событий
        """
        self.input.update()
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()
            self.input.handle_event(event)

    def update(self):
        """
        Обновить игру (обновить текущее состояние)
        """
        if self.state:
            self.state.update()

    def start_shake(self, duration, power):
        self.shake_time = 0
        self.shake_duration = duration
        self.shake_power = power

    def _get_shake_offset(self) -> tuple[float, float]:
        if self.shake_time < self.shake_duration:
            self.shake_time += self.delta_time * 10
            # Используем синусоидальную функцию для более плавной тряски
            progress = self.shake_time / self.shake_duration
            power = self.shake_power * (1 - progress)  # Уменьшаем силу со временем

            angle = random.uniform(0, math.pi * 2)
            offset_x = math.cos(angle) * power
            offset_y = math.sin(angle) * power

            return offset_x, offset_y
        return 0, 0

    def draw(self):
        """
        Нарисуйте игру (нарисуйте текущее состояние)
        """
        offset = self._get_shake_offset()

        self.screen.fill(BACKGROUND_COLOR)
        for sprite in self.state.sprites.values():
            self.screen.blit(
                sprite.image, pg.Rect(
                    sprite.rect.x + offset[0],
                    sprite.rect.y + offset[1],
                    0, 0
                )
            )
        pg.display.flip()
