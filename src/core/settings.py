"""File that handles settings for RSAP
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

from PySide6.QtCore import QSettings
from core.config import NAME, ORG, DEFAULT_DATA
from core.utils import get_window_dimension as g

import json
import logging
from random import randint
lgr = logging.getLogger(__name__)

settings = QSettings(ORG, NAME)

def save(key: str, value):
	global settings
	lgr.info(f'Saved settings {key} to {value}')
	settings.setValue(key, value)

def load(key: str, default):
	global settings
	if not settings.contains(key):
		lgr.info(f'Settings {key} does not yet exist. Setting to default value {default}')
		save(key, default)
	return settings.value(key)

def exp(filepath):
	l = load
	antirep_enabled = int(l('antirep_enabled', 1))
	antirep_num = int(l('antirep_num', int(l('data', DEFAULT_DATA)['tot']) // 2))
	ats_num = int(l('ats_num', 20))
	ats_time = int(l('ats_time', 100))
	data = dict(l('data', DEFAULT_DATA))
	initsz = l('initsz', g())
	initsz = (initsz.width(), initsz.height())
	seed_type = int(l('seed_type', 0))
	rand_seed = int(l('rand_seed', randint(0, int(1e15))))
	stay_on_top = int(l('stay_on_top', 1))
	wnd_behavior = int(l('wnd_behavior', 0))

	data = {
		'antirep_enabled': antirep_enabled,
		'antirep_num': antirep_num,
		'ats_num': ats_num,
		'ats_time': ats_time,
		'data': data,
		'seed_type': seed_type,
		'rand_seed': rand_seed,
	}

	with open(filepath, 'w', encoding='utf-8') as file:
		json.dump(data, file, indent=4)

def imp(filepath):
	s = save
	data = {}
	with open(filepath, 'r', encoding='utf-8') as file:
		data = json.load(file)
	s('antirep_enabled', data['antirep_enabled'])
	s('antirep_num', data['antirep_num'])
	s('ats_num', data['ats_num'])
	s('ats_time', data['ats_time'])
	s('data', data['data'])
	s('seed_type', data['seed_type'])
	s('rand_seed', data['rand_seed'])
