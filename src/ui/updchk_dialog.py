"""Update checker dialog for RSAP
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

from PySide6.QtWidgets import QMessageBox, QVBoxLayout, QLabel, QPushButton

from core.translator import tr

class UpdchkDialog(QMessageBox):
	def __init__(self, parent):
		super().__init__(parent)
		self.parent = parent
		
		self.setWindowTitle(tr('updchk_chk') + ' - RSAP')
		self.setIcon(QMessageBox.Information)
		self.setText(tr('updchk_chking'))

		self.abort_btn = QPushButton(tr('updchk_abrt'))
		self.abort_btn.clicked.connect(self.abort)
		self.addButton(self.abort_btn, QMessageBox.ButtonRole.RejectRole)

	def reload_lang(self):
		self.setWindowTitle(tr('updchk_chk') + ' - RSAP')
		self.setText(tr('updchk_chking'))
		self.abort_btn.setText(tr('updchk_abrt'))

	def closeEvent(self, event):
		event.ignore()

	def reject(self):
		pass

	def abort(self):
		self.parent.updchk.abort()
		self.force_close()

	def force_close(self):
		super().reject()
