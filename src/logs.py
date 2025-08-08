import logging
import os.path


class Logs:
    @classmethod
    def init(cls):
        """
        Инициализирует систему логирования.

        Этот метод настраивает корневой логгер, удаляя все предыдущие
        обработчики и добавляя новый обработчик для записи логов в файл
        и вывода их в консоль. Логи записываются в формате, включающем
        временную метку, уровень логирования и сообщение.
        """
        logging.root.handlers = []

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            handlers=[
                logging.FileHandler(
                    os.path.join('logs', 'app.log'),
                    encoding='utf-8',
                    mode='w'),
                logging.StreamHandler()
            ]
        )
