from PySide6.QtCore import Qt
from PySide6.QtWidgets import QStyledItemDelegate, QSpinBox

class SpinboxDelegate(QStyledItemDelegate):
	def createEditor(self, parent, option, index):
		editor = QSpinBox(parent)
		editor.setFrame(False)
		editor.setRange(0, 10000)
		return editor

	def setEditorData(self, editor, index):
		value = index.data(Qt.EditRole) or 1
		editor.setValue(int(value))

	def setModelData(self, editor, model, index):
		editor.interpretText()
		model.setData(index, editor.value(), Qt.EditRole)