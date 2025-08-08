import json
import requests


class UserData:
    """
    Класс для хранения данных пользователя.

    Attributes:
        uuid (str): Уникальный идентификатор пользователя.
        login (str): Логин пользователя.
        display_name (str): Отображаемое имя пользователя.
        default_email (str): Электронная почта пользователя.
        default_avatar_id (str): Идентификатор аватара пользователя.
    """

    def __init__(self, uuid=None, login='Аноном', display_name='Аноним', default_email=None,
                 default_avatar_id=None):
        self.uuid = uuid
        self.login = login
        self.display_name = display_name
        self.default_email = default_email
        self.default_avatar_id = default_avatar_id


class Account:
    """
    Класс для управления учетной записью пользователя.

    Attributes:
        oauth_token (str): Токен OAuth для аутентификации.
        data (UserData): Объект, содержащий данные о пользователе.
    """

    def __init__(self, oauth_token=None):
        """
        Инициализирует экземпляр класса Account.

        :param oauth_token: Токен OAuth для аутентификации пользователя (по умолчанию None).
        """
        self.oauth_token = oauth_token
        self.data: UserData = UserData()

        self.refresh_data()

    def refresh_data(self):
        """
        Обновляет данные пользователя, выполняя запрос к API.

        Если токен OAuth предоставлен, данные пользователя загружаются из API Яндекса.
        В противном случае создается объект UserData с анонимными данными.

        :return: Объект UserData с актуальными данными пользователя.
        """
        if self.oauth_token:
            response = requests.get('https://login.yandex.ru/info',
                                    headers={
                                        'Authorization': self.oauth_token
                                    })

            data = json.loads(response.text)
            self.data = UserData(
                data['id'], data['login'], data['display_name'], data['default_email'], data['default_avatar_id']
            )
        else:
            self.data = UserData()

        return self.data
