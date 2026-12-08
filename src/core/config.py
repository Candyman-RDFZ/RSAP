"""Configuration file for RSAP
Copyright (C) 2026 Candy_man.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

import sys
import pathlib
import platform

NAME = 'RSAP'
ORG = 'Candy_man'
VERSION = '2.8a'
ID = 'io.github.Candyman-RDFZ.RSAP'

PLATFORM = platform.system()

EXEC = getattr(sys, 'frozen', False)
ASSETS_ROOT = (pathlib.Path(sys._MEIPASS) if EXEC else pathlib.Path(__file__).parents[1]) / 'assets'
LANG_ROOT = (pathlib.Path(sys._MEIPASS) if EXEC else pathlib.Path(__file__).parents[1]) / 'lang'

DEFAULT_DATA = {'tot': 2, 'groups': ['<Default>', 'Test'], '0': {'idx': '1', 'name': 'Raina', 'weight': 1, 'group': '<Default>'}, '1': {'idx': '2', 'name': '<Test>', 'weight': 1, 'group': '<Default>'}}