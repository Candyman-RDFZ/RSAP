"""Miscellaneous utils for RSAP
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

from PySide6.QtCore import QSize
from PySide6.QtGui import QGuiApplication
import pathlib

from core.config import ASSETS_ROOT, LANG_ROOT

def get_window_dimension() -> QSize:
	screen = QGuiApplication.primaryScreen()
	width = screen.size().width() * 2 // 5
	height = width // 2
	return QSize(width, height)

def get_hidewnd_dimension() -> QSize:
	screen = QGuiApplication.primaryScreen()
	width = height = screen.geometry().height() - screen.availableGeometry().height()
	if width == 0:
		width = height = screen.size().width() // 25
	return QSize(width, height)

def get_hidewnd_pos(wnd_w: int, wnd_h: int) -> tuple:
	screen = QGuiApplication.primaryScreen()
	geom = screen.availableGeometry()
	return (geom.x() + geom.width() - wnd_w, geom.y() + geom.height() - wnd_h)

def get_settings_wnd_dimension() -> QSize:
	screen = QGuiApplication.primaryScreen()
	width = int(screen.size().width() * 0.31)
	height = width * 3 // 2
	return QSize(width, height)

def get_about_wnd_dimension() -> QSize:
	screen = QGuiApplication.primaryScreen()
	width = int(screen.size().width() * 0.35)
	height = width
	return QSize(width, height)

def get_dlg_dimension() -> QSize:
	screen = QGuiApplication.primaryScreen()
	width = int(screen.size().width() * 0.31 * 0.6)
	height = screen.size().width() // 10
	return QSize(width, height)

def sanitize_path(path: str, lang=False) -> str:
	if not lang:
		return str(ASSETS_ROOT / path)
	else:
		return str(LANG_ROOT / path)

def get_people(data: dict, group: str) -> list:
	tot = data['tot']
	res = []
	for i in range(tot):
		if data[str(i)]['group'] == group:
			res.append(str(i))
	return res

def get_tot(data: dict, group: str) -> int:
	atot = data['tot']
	res = 0
	for i in range(atot):
		if data[str(i)]['group'] == group:
			res += 1
	return res

def get_tot_weight(data: dict, group: str) -> int:
	tot = data['tot']
	tot_weight = 0
	for i in range(tot):
		if data[str(i)]['group'] == group:
			tot_weight += data[str(i)]['weight']
	return tot_weight