import json
import logging

import requests
import webbrowser

from src.components import ButtonSprite, AuthCodeInput, ButtonStatus, AccountWidget
from .state import State

from ..oauth.account import Account


class Login(State):
    def __init__(self, game):
        """
        Инициализирует состояние входа в систему.

        Параметры:
        game (Game): Объект игры, который содержит необходимую информацию
                     о текущем состоянии и экране.
        """
        super().__init__(game)
        self.auth_code_input = None

    def boot(self):
        """
        Инициализирует элементы интерфейса для состояния входа.

        Этот метод создает кнопку входа и добавляет ее в словарь спрайтов,
        чтобы она могла быть отображена на экране. Кнопка размещается
        по центру экрана с учетом заданных координат.
        """
        login_button = self.add_sprite('login_button', ButtonSprite(
            self.game,
            self.game.screen.get_size()[0] // 2 + 415,
            self.game.screen.get_size()[1] // 2 - 65,
            150, 80, 'Вход',
            self.exchange_code_for_token, True
        ))
        self.add_sprite('get_code_button', ButtonSprite(
            self.game,
            self.game.screen.get_size()[0] // 2 - 170,
            self.game.screen.get_size()[1] // 2 - 175,
            340, 80, 'Получить код',
            self._open_login_url

        ))
        self.add_sprite('auth_code_input', AuthCodeInput(
            self.game, login_button
        ))

        self.add_sprite('back_button', ButtonSprite(
            self.game,
            self.game.screen.get_size()[0] - 350,
            self.game.screen.get_size()[1] - 90,
            340, 80, 'В меню',
            self._on_back_button_pressed

        ))

        self.add_sprite('account_widget', AccountWidget(self.game))

    @staticmethod
    def _open_login_url(status: ButtonStatus):
        if status != ButtonStatus.PRESSED:
            return
        webbrowser.open(
            'https://oauth.yandex.ru/authorize?response_type=code&client_id=c226b6b0575f4e0ebef0720b3d374fc7'
        )

    def _on_back_button_pressed(self, status):
        """
        Переключение сцены, когда нажата кнопка вход
        """
        if status == ButtonStatus.PRESSED:
            self.game.change_state('Menu')
            logging.info("Переход в меню")

    def exchange_code_for_token(self, status):
        if status == ButtonStatus.PRESSED:
            auth_code_input: AuthCodeInput = self.get_sprite('auth_code_input', AuthCodeInput)
            if len(auth_code_input.code) != 16:
                auth_code_input.play_error_animation()
                return
            response = requests.post('https://oauth.yandex.ru/token',
                                     data={
                                         'grant_type': 'authorization_code',
                                         'code': auth_code_input.code,
                                         'client_id': 'c226b6b0575f4e0ebef0720b3d374fc7',
                                         'client_secret': '#'
                                     })

            data = json.loads(response.text)
            if response.status_code == 200:
                auth_code_input.error_message = ''
                auth_code_input.code = ''
                auth_code_input.play_success_animation()
                self.game.account = Account(data['access_token'])
            else:
                auth_code_input.error_message = data['error_description']
                auth_code_input.play_error_animation()
