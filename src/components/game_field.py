from concurrent.futures import ThreadPoolExecutor
from concurrent.futures._base import Future

from typing import TYPE_CHECKING

from src.components.sprite import Sprite
from src.components.tile import Tile
from src.components.map_generation import generator

if TYPE_CHECKING:
    from src.game import Game
    from src.components import Player


class GameField(Sprite):
    """Класс игрового поля, представляющий карту с тайлами."""

    def __init__(self, game: 'Game', level: int):
        """
        Инициализация игрового поля.

        :param game: Экземпляр игры.
        """
        super().__init__(game, (1920, 1080))

        self.field: list[list[Tile] | None] = []
        self.position: tuple[int, int] = (0, 0)

        self.executor = ThreadPoolExecutor(max_workers=1)

        self.future: Future | None = None
        self.collected: bool = False
        self.map_level: int = level

        self.update_for_level(level)


    def update_for_level(self, level: int):
        self.future: Future = self.executor.submit(self.generate_filed, level == 0)
        self.map_level: int = level
        self.collected = False

    def update_view(self):
        """
        Обновляет отображение игрового поля на экране.

        Заполняет изображение игрового поля тайлами в зависимости от их состояния.
        """
        self.image.fill((0, 0, 0, 0))
        for y in range(len(self.field)):
            for x in range(len(self.field[y])):
                tile = self.field[y][x]
                if tile is not None:
                    self.image.blit(
                        tile.image, (x * 40 - self.position[0], y * 40 - self.position[1])
                    )

    def generate_filed(self, is_lobby: bool) -> list[list[Tile]]:
        """
        Генерирует игровое поле на основе булевой карты.

        Создает тайлы в зависимости от значений в булевой карте,
        где True соответствует одному типу тайла, а False — другому.
        """

        if is_lobby:
            field = []
            for y in range(6):
                row: list[Tile | None] = []
                for x in range(6):
                    if y == 0 or y == 5 or x == 0 or x == 5:
                        row.append(Tile(self.game, 'mossy_stone_bricks', True))
                    else:
                        row.append(Tile(self.game, 'cracked_deepslate_bricks', False))
                field.append(row)
            return field

        bool_map = generator.get_bool_map()

        field = []
        for y in range(len(bool_map)):
            row: list[Tile | None] | None = []
            for x in range(len(bool_map[y])):
                if bool_map[y][x] is None:
                    row.append(None)
                    continue
                if bool_map[y][x]:
                    tile = Tile(self.game, 'cracked_deepslate_bricks', False)
                else:
                    tile = Tile(self.game, 'mossy_stone_bricks', True)
                row.append(tile)
            field.append(row)

        return field

    def get_position_relative_to_mouse(self, mouse_pos: tuple[int, int]) -> tuple[int, int]:
        """
        Получает позицию относительно мыши.

        :param mouse_pos: Позиция мыши на экране.
        :return: Кортеж с координатами (x, y) относительно позиции игрока.
        """
        player: 'Player' = self.game.state.get_sprite('player', None)
        position: tuple[int, int] = player.position[0] + mouse_pos[0], player.position[1] + mouse_pos[1]
        return position

    def update(self):
        """
        Обновляет состояние игрового поля.

        Устанавливает позицию поля относительно позиции игрока и обновляет отображение.
        """
        if self.future.done():
            self.field = self.future.result()

        player: 'Player' = self.game.state.get_sprite('player', None)
        self.position = player.position
        self.update_view()
