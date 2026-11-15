"""Logging setup function for RSAP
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
import logging

from .fmts import ColoredFormatter, IndentedFormatter
from core.utils import sanitize_path as p

def setup_logging(level=logging.INFO):
	logger = logging.getLogger()
	logger.setLevel(level)

	fmt = '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
	console_handler = logging.StreamHandler(sys.stdout)
	if sys.stdout is not None and sys.stdout.isatty():
		console_handler.setFormatter(ColoredFormatter(fmt=fmt))
	else:
		console_handler.setFormatter(IndentedFormatter(fmt=fmt))

	logger.addHandler(console_handler)
