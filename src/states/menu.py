"""
Главное меню
"""
import logging

from src.components import ButtonSprite, ButtonStatus, AccountWidget
from .state import State


class Menu(State):
    """
    Сцена главного меню
    """

    def __init__(self, game):
        super().__init__(game)

    def boot(self):
        """
        Создание объектов для начала игры
        """
        self.sprites['play_button'] = ButtonSprite(self.game,
                                                   self.game.screen.get_size()[0] // 2 - 125,
                                                   self.game.screen.get_size()[1] // 2 - 40,
                                                   250, 80, 'Играть',
                                                   self._on_play_button_pressed)

        # self.sprites['login_button'] = ButtonSprite(self.game,
        #                                             self.game.screen.get_size()[0] - 175,
        #                                             self.game.screen.get_size()[1] - 125,
        #                                             150, 100, 'Вход',
        #                                             self._on_login_button_pressed)

        # self.sprites['account_widget'] = AccountWidget(self.game)

    def enter(self):
        """
        Вхождение в игру
        """
        super().enter()
        # self.sprites['account_widget'].update_view()

    def _on_play_button_pressed(self, status):
        """
        Переключение сцены, когда нажата кнопка играть
        """
        if status == ButtonStatus.PRESSED:
            self.game.change_state('Level')
            logging.info("Начало игры")

    def _on_login_button_pressed(self, status):
        """
        Переключение сцены, когда нажата кнопка вход
        """
        if status == ButtonStatus.PRESSED:
            self.game.change_state('Login')
            logging.info("Переход в регистрацию")
