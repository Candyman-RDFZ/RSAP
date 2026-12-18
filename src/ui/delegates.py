from PySide6.QtCore import Qt
from PySide6.QtWidgets import QStyledItemDelegate, QSpinBox, QLineEdit

class LnedtDelegate(QStyledItemDelegate):
	def createEditor(self, parent, option, index):
		editor = QLineEdit(parent)
		editor.setFrame(True)
		return editor
	
	def setEditorData(self, editor, index):
		value = index.data(Qt.ItemDataRole.EditRole) or ''
		editor.setText(value)

	def setModelData(self, editor, model, index):
		model.setData(index, editor.text(), Qt.ItemDataRole.EditRole)

class SpinboxDelegate(QStyledItemDelegate):
	def createEditor(self, parent, option, index):
		editor = QSpinBox(parent)
		editor.setFrame(True)
		editor.setRange(0, 10000)
		return editor

	def setEditorData(self, editor, index):
		value = index.data(Qt.ItemDataRole.EditRole) or 1
		editor.setValue(int(value))

	def setModelData(self, editor, model, index):
		editor.interpretText()
		model.setData(index, editor.value(), Qt.EditRole)