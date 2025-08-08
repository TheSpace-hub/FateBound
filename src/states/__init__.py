from typing import Type

from .state import State
from .intro import Intro
from .menu import Menu
from .login import Login
from .level import Level


class AllStates:
    """
    Класс, который хранит все состояния игры.

    Этот класс содержит словарь, в котором хранятся все доступные состояния,
    а также их соответствующие классы. Состояния могут быть использованы для
    управления логикой переходов между различными экранами и этапами игры.
    """

    states: dict[str, Type[State]] = {
        'Intro': Intro,
        'Menu': Menu,
        'Level': Level,
        'Login': Login,
    }
