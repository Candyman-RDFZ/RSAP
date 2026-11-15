"""File that manages translations for RSAP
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

from core.config import ORG, NAME
from core.utils import sanitize_path as p
from core.settings import load as l

import json

LANG_MAP = {0: 'en-US', 1: 'zh-CN', 2: 'zh-TR'}
translation = {}

def upd_lang():
	global lang, translation
	lang = int(l('lang', 0))
	with open(p(LANG_MAP[lang] + '.json', True), 'r', encoding='utf-8') as file:
		translation = json.load(file)

upd_lang()

def get_lang():
	global lang
	return LANG_MAP[lang]

def tr(key, **kwargs):
	template = translation[key]
	return template.format(**kwargs) if kwargs else template
