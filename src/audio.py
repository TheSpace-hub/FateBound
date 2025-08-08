"""
Класс Audio для загрузки и воспроизведения звуков
"""
import logging
import pygame as pg
from pygame.mixer import SoundType


class Audio:
    """
    Класс Audio для загрузки и воспроизведения звуков
    """

    def __init__(self):
        self.sounds: dict[str, SoundType] = {}

    def load_sound(self, name, path):
        """
        Загрузить звуковой файл

        :param name: имя звука
        :param path: путь к звуковому файлу
        """
        if name in self.sounds:
            logging.warning("Звук %s уже загружен", name)
            return
        self.sounds[name] = pg.mixer.Sound(path)

    def load_sounds(self, sounds):
        """
        Загрузить несколько звуков

        :param sounds: словарь звуков, где ключ — имя звука,
                       а значение — путь к звуковому файлу
        """
        for name in sounds:
            self.load_sound(name, sounds[name])

    def play(self, name, loops: int = 0):
        """
        Воспроизвести звук

        :param loops: Кол-во повторений
        :param name: имя звука
        """
        if name in self.sounds:
            self.sounds[name].play(loops=loops)

    def set_volume(self, name, volume: float):
        if name in self.sounds:
            self.sounds[name].set_volume(volume)

    def stop(self, name=None):
        """
        Остановить звук

        :param name: имя звука
        """
        if name is None:
            # остановить все звуки
            for sound_name, sound in self.sounds.items():
                sound.stop()
        else:
            if name in self.sounds:
                self.sounds[name].stop()
