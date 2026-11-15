"""Custom logging formats for RSAP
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

import logging

from core.utils import sanitize_path as p

class IndentedFormatter(logging.Formatter):
	def format(self, record):
		raw_msg = record.getMessage()
		msg = super().format(record)
		pre = msg.split(raw_msg, 1)[0]
		indent = ' ' * len(pre)

		return msg.replace('\n', '\n' + indent)

class ColoredFormatter(logging.Formatter):
	COLORS = {
		logging.INFO: '\033[94m',
		logging.WARNING: '\033[33m',
		logging.ERROR: '\033[31m'
	}
	RESET = '\033[0m'

	def format(self, record):
		levelname = record.levelname
		raw_msg = record.getMessage()
		msg = super().format(record)
		pre = msg.split(raw_msg, 1)[0]

		color = self.COLORS.get(record.levelno)
		if color:
			record.levelname = f'{color}{levelname}{self.RESET}'
		try:
			msg = super().format(record)
			indent = ' ' * len(pre)
			return msg.replace('\n', '\n' + indent)
		finally:
			record.levelname = levelname
