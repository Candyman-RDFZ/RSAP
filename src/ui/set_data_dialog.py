"""Dialogs for setting person data for RSAP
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

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout, QLabel, QSpinBox, QLayout, QComboBox

from core.utils import get_dlg_dimension as g
from core.translator import tr

class AddDialog(QDialog):
	def __init__(self, parent, default_weight, groups, default_group='<Default>'):
		super().__init__(parent)
		self.setWindowTitle(tr('nametb_addp') + ' - RSAP')
		self.index_edit = QLineEdit()
		self.name_edit = QLineEdit()
		self.weight_edit = QSpinBox()
		self.weight_edit.setValue(int(default_weight))
		self.weight_edit.setRange(0, 10000)
		self.group_edit = QComboBox()
		self.group_edit.addItems(groups)
		self.group_edit.setCurrentText(default_group)
		
		self.form = QFormLayout()
		self.form.addRow(tr('nametb_idx') + ': ', self.index_edit)
		self.form.addRow(tr('nametb_name') + ': ', self.name_edit)
		self.form.addRow(tr('nametb_wei') + ': ', self.weight_edit)
		self.form.addRow(tr('nametb_group') + ': ', self.group_edit)

		self.button_box = QDialogButtonBox()
		self.ok_btn = self.button_box.addButton(tr('stgwnd_ok'), QDialogButtonBox.ButtonRole.AcceptRole)
		self.cancel_btn = self.button_box.addButton(tr('stgwnd_cancel'), QDialogButtonBox.ButtonRole.RejectRole)
		self.button_box.accepted.connect(self.accept)
		self.button_box.rejected.connect(self.reject)
		
		self.layout_ = QVBoxLayout()
		self.layout_.addLayout(self.form)
		self.layout_.addWidget(self.button_box)
		self.setLayout(self.layout_)

		self.layout_.setSizeConstraint(QLayout.SetFixedSize)
	
	def values(self) -> tuple:
		return (self.index_edit.text(), self.name_edit.text(), self.weight_edit.value(), self.group_edit.currentText())

class EditDialog(QDialog):
	def __init__(self, parent, idxs, names, default_weight, multi: bool, groups, default_group='<Default>'):
		super().__init__(parent)
		self.multi = multi
		self.setWindowTitle(tr('nametb_editp') + ' - RSAP')
		self.index_edit = QLineEdit()
		self.name_edit = QLineEdit()
		self.weight_edit = QSpinBox()
		self.weight_edit.setRange(0, 10000)
		if not multi:
			self.weight_edit.setValue(int(default_weight))
		else:
			self.weight_edit.setValue(1)
		
		self.group_edit = QComboBox()
		self.group_edit.addItems(groups)
		self.group_edit.setCurrentText(default_group)
		
		self.form = QFormLayout()
		self.form.addRow(tr('nametb_idx') + ': ', self.index_edit)
		self.form.addRow(tr('nametb_name') + ': ', self.name_edit)
		self.form.addRow(tr('nametb_wei') + ': ', self.weight_edit)
		self.form.addRow(tr('nametb_group') + ': ', self.group_edit)

		self.button_box = QDialogButtonBox()
		self.ok_btn = self.button_box.addButton(tr('stgwnd_ok'), QDialogButtonBox.ButtonRole.AcceptRole)
		self.cancel_btn = self.button_box.addButton(tr('stgwnd_cancel'), QDialogButtonBox.ButtonRole.RejectRole)
		self.button_box.accepted.connect(self.accept)
		self.button_box.rejected.connect(self.reject)

		if not multi:
			self.index_edit.setText(idxs[0])
			self.name_edit.setText(names[0])
		else:
			self.index_edit.setText(', '.join(idxs))
			self.name_edit.setText(', '.join(names))
			self.index_edit.setEnabled(False)
			self.name_edit.setEnabled(False)
		self.index_edit.home(False)
		self.name_edit.home(False)
		self.layout_ = QVBoxLayout()
		self.layout_.addLayout(self.form)
		self.layout_.addWidget(self.button_box)
		self.setLayout(self.layout_)

		self.layout_.setSizeConstraint(QLayout.SetFixedSize)
	
	def values(self):
		if self.multi:
			return (self.weight_edit.value(), self.group_edit.currentText())
		else:
			return (self.index_edit.text(), self.name_edit.text(), self.weight_edit.value(), self.group_edit.currentText())

class AddGroupDialog(QDialog):
	def __init__(self, parent, gid, groups: list, default_gname='', edit=False):
		super().__init__(parent)
		self.setWindowTitle((tr('stgwnd_addg') if not edit else tr('stgwnd_editg')) + ' - RSAP')
		self.gid = gid
		self.groups = groups
		self.name_edit = QLineEdit()
		self.name_edit.setText(default_gname)
		self.name_edit.textChanged.connect(self.upd_gdup)

		self.err_text = QLabel()

		self.form = QFormLayout()
		self.form.addRow(tr('nametb_gname'), self.name_edit)

		self.err_lbl = QLabel(tr('nametb_gdup', gname=''))
		self.err_lbl.setStyleSheet('color: red;')

		self.button_box = QDialogButtonBox()
		self.ok_btn = self.button_box.addButton(tr('stgwnd_ok'), QDialogButtonBox.ButtonRole.AcceptRole)
		self.cancel_btn = self.button_box.addButton(tr('stgwnd_cancel'), QDialogButtonBox.ButtonRole.RejectRole)
		self.button_box.accepted.connect(self.accept)
		self.button_box.rejected.connect(self.reject)

		self.layout_ = QVBoxLayout()
		self.layout_.addLayout(self.form)
		self.layout_.addWidget(self.err_lbl)
		self.err_lbl.hide()
		self.layout_.addWidget(self.button_box)
		self.setLayout(self.layout_)

		self.layout_.setSizeConstraint(QLayout.SetFixedSize)
		self.upd_gdup()

	def upd_gdup(self):
		cur_text = self.name_edit.text()
		if cur_text in self.groups and not self.groups.index(cur_text) == self.gid:
			self.ok_btn.setEnabled(False)
			self.err_lbl.setText(tr('nametb_gdup', gname=cur_text))
			self.err_lbl.show()
			self.name_edit.setStyleSheet('border: 1px solid red;')
		else:
			self.ok_btn.setEnabled(True)
			self.err_lbl.hide()
			self.name_edit.setStyleSheet('')

	def values(self):
		return self.name_edit.text()