"""Custom table widget for displaying data for RSAP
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

from PySide6.QtCore import Qt, QMimeData
from PySide6.QtGui import QDrag, QPixmap, QPainter
from PySide6.QtWidgets import QTreeWidget, QAbstractItemView, QTreeWidgetItem, QDialog, QPushButton, QMessageBox

from .set_data_dialog import AddDialog, EditDialog, AddGroupDialog
from .delegates import SpinboxDelegate, LnedtDelegate
from core.translator import tr
from core.utils import get_people, get_tot_weight

class NameTableWidget(QTreeWidget):

	MIME_TYPE = 'application/x-qabstractitemmodeldatalist'

	def __init__(self, parent, add_btn: QPushButton, edit_btn: QPushButton, del_btn: QPushButton, addg_btn: QPushButton, editg_btn: QPushButton, delg_btn: QPushButton):
		super().__init__(parent)
		self.add_btn = add_btn
		self.edit_btn = edit_btn
		self.del_btn = del_btn
		self.addg_btn = addg_btn
		self.editg_btn = editg_btn
		self.delg_btn = delg_btn
		self.del_btn.setShortcut('Del')

		self.add_btn.clicked.connect(self.addp)
		self.edit_btn.clicked.connect(self.editp)
		self.del_btn.clicked.connect(self.delp)

		self.addg_btn.clicked.connect(self.addg)
		self.editg_btn.clicked.connect(self.editg)
		self.delg_btn.clicked.connect(self.delg)

		self.setDragEnabled(True)
		self.setAcceptDrops(True)
		self.setDropIndicatorShown(True)
		self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
		self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
		self.setDefaultDropAction(Qt.DropAction.MoveAction)
		self.setExpandsOnDoubleClick(False)
		self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

		self.ln_delegate = LnedtDelegate(self)
		self.setItemDelegate(self.ln_delegate)

		self.spn_delegate = SpinboxDelegate(self)
		self.setItemDelegateForColumn(2, self.spn_delegate)

		self.setColumnCount(4)
		self.setHeaderLabels([tr('nametb_idx'), tr('nametb_name'), tr('nametb_wei'), tr('nametb_ch')])

		self.dragged_items = []

		self.itemChanged.connect(self.recalc_chances)
		self.itemSelectionChanged.connect(self.upd_btns)
		self.itemDoubleClicked.connect(self.on_double_click)
		self.upd_btns()

	def upd_btns(self):
		all_group = True
		all_people = True
		sel_items = self.selectedItems()
		for item in sel_items:
			if self.indexOfTopLevelItem(item) != -1:
				all_people = False
			else:
				all_group = False
		self.edit_btn.setEnabled(all_people and bool(sel_items))
		self.del_btn.setEnabled(all_people and bool(sel_items))

		self.editg_btn.setEnabled(all_group and len(sel_items) == 1 and '<Default>' not in [item.text(0) for item in sel_items])
		self.delg_btn.setEnabled(all_group and len(sel_items) >= 1 and '<Default>' not in [item.text(0) for item in sel_items])

	def reload_lang(self):
		self.setHeaderLabels([tr('nametb_idx'), tr('nametb_name'), tr('nametb_wei'), tr('nametb_ch')])

	def addp(self):
		selected = {id(item) for item in self.selectedItems()}
		found = ''

		for gid in range(self.topLevelItemCount()):
			group = self.topLevelItem(gid)
			if id(group) in selected:
				found = group.text(0)
		if not found or len(selected) > 1:
			found = '<Default>'

		group_list = [self.topLevelItem(i) for i in range(self.topLevelItemCount())]
		add_dialog = AddDialog(self, 1, [cur_group.text(0) for cur_group in group_list], found)
		if add_dialog.exec() != QDialog.Accepted:
			return
		idx, name, weight, group = add_dialog.values()

		for group_ in group_list:
			if group_.text(0) == group:
				gitem = group_

		self.clearSelection()
		new_item = self.add_child(gitem, idx, name, str(weight))
		new_item.setSelected(True)
		self.scrollToItem(new_item)
		self.recalc_chances()

	def editp(self):
		selected = list({item for item in self.selectedItems()})
		multi = len(selected) > 1

		idxs = list(dict.fromkeys([item.text(0) for item in self.selectedItems()]))
		names = list(dict.fromkeys([item.text(1) for item in self.selectedItems()]))

		group_list = [self.topLevelItem(i) for i in range(self.topLevelItemCount())]

		if not multi:
			sel_item = self.selectedItems()[0]
			cur_weight = int(sel_item.text(2))
			dialog = EditDialog(self, idxs, names, cur_weight, False, [cur_group.text(0) for cur_group in group_list], sel_item.parent().text(0))
			if dialog.exec() != QDialog.Accepted:
				return
			idx, name, weight, group = dialog.values()
			sel_item.setText(0, idx)
			sel_item.setText(1, name)
			sel_item.setText(2, str(weight))

			for g in group_list:
				if g.text(0) == group:
					gitem = g

			if gitem != sel_item.parent():
				item_idx = sel_item.parent().indexOfChild(sel_item)
				sel_item.parent().takeChild(item_idx)
				self.add_child(gitem, idx, name, str(weight))
		else:
			same_group = True
			cur_group = selected[0].parent().text(0)
			for i in range(1, len(selected)):
				if selected[i].parent().text(0) != cur_group:
					same_group = False
			if not same_group:
				cur_group = '<Default>'
			dialog = EditDialog(self, idxs, names, 1, True, [cur_group.text(0) for cur_group in group_list], cur_group)
			if dialog.exec() != QDialog.Accepted:
				return
			weight, group = dialog.values()

			for g in group_list:
				if g.text(0) == group:
					gitem = g

			for item in selected:
				item.setText(2, str(weight))
				if item.parent() != gitem:
					item.parent().takeChild(item.parent().indexOfChild(item))
					self.add_child(gitem, item.text(0), item.text(1), item.text(2))

		self.recalc_chances()

	def delp(self):
		for item in self.selectedItems():
			item.parent().takeChild(item.parent().indexOfChild(item))
		self.recalc_chances()

	def _add_editg(self, edit):
		if edit:
			cur_gitem = self.selectedItems()[0]
			cur_gname = cur_gitem.text(0)
			dialog = AddGroupDialog(self, self.indexOfTopLevelItem(cur_gitem), [self.topLevelItem(i).text(0) for i in range(self.topLevelItemCount())], cur_gname, True)
		else:
			dialog = AddGroupDialog(self, -1, [self.topLevelItem(i).text(0) for i in range(self.topLevelItemCount())])
			
		if dialog.exec() != QDialog.Accepted:
			return
		gname = dialog.values()
		group_list = [self.topLevelItem(i).text(0) for i in range(self.topLevelItemCount())]

		while gname in group_list:
			if edit: break
			msgbox = QMessageBox(self)
			msgbox.setIcon(QMessageBox.Critical)
			msgbox.setWindowTitle(tr('updchk_error') + ' - RSAP')
			msgbox.setText(tr('nametb_gdup', gname=gname))

			ok_btn = msgbox.addButton(tr('stgwnd_ok'), QMessageBox.ButtonRole.AcceptRole)
			cancel_btn = msgbox.addButton(tr('stgwnd_cancel'), QMessageBox.ButtonRole.RejectRole)
			msgbox.exec()

			if msgbox.clickedButton() == cancel_btn:
				return
			
			dialog = AddGroupDialog(self)
			if dialog.exec() != QDialog.Accepted:
				return
			gname = dialog.values()

		self.clearSelection()
		if not edit:
			new_item = self.add_group(gname)
			new_item.setSelected(True)
			self.scrollToItem(new_item)
		else:
			for gid in range(self.topLevelItemCount()):
				cur_item = self.topLevelItem(gid)
				if cur_item.text(0) == cur_gname:
					cur_item.setText(0, gname)

	def addg(self):
		self._add_editg(False)
	def editg(self):
		self._add_editg(True)
	def delg(self):
		sel_items = self.selectedItems()
		for item in sel_items:
			self.takeTopLevelItem(self.indexOfTopLevelItem(item))

	def recalc_chances(self, item=None, col=None):
		if item is not None:
			gitem = item.parent()
			if gitem is None: return
			tot_weight = get_tot_weight(self.get_value(), gitem.text(0))
			for pid in range(gitem.childCount()):
				person = gitem.child(pid)
				cur_chance = f'{(int(person.text(2)) / tot_weight * 100):.2f}%' if tot_weight != 0 else '/'
				person.setText(3, cur_chance)
				person.setToolTip(3, cur_chance)
			return
		for gid in range(self.topLevelItemCount()):
			gitem = self.topLevelItem(gid)
			tot_weight = get_tot_weight(self.get_value(), gitem.text(0))
			for pid in range(gitem.childCount()):
				person = gitem.child(pid)
				cur_chance = f'{(int(person.text(2)) / tot_weight * 100):.2f}%' if tot_weight != 0 else '/'
				person.setText(3, cur_chance)
				person.setToolTip(3, cur_chance)

	def add_group(self, name):
		item = QTreeWidgetItem([name])
		font = item.font(0)
		font.setBold(True)
		item.setFont(0, font)
		item.setToolTip(0, name)

		item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsDragEnabled | Qt.ItemIsEditable)

		self.addTopLevelItem(item)
		return item

	def add_child(self, group, idx, name, weight):
		item = QTreeWidgetItem([idx, name, weight])
		item.setFlags(item.flags() | Qt.ItemIsEditable)
		item.setToolTip(0, idx)
		item.setToolTip(1, name)
		item.setToolTip(2, weight)
		group.addChild(item)
		return item

	def startDrag(self, supportedActions):
		selected = {id(item) for item in self.selectedItems()}
		self.dragged_items = []

		for i in range(self.topLevelItemCount()):
			group = self.topLevelItem(i)
			for j in range(group.childCount()):
				child = group.child(j)
				if id(child) in selected:
					self.dragged_items.append(child)
		
		if not self.dragged_items:
			return

		rects = [self.visualItemRect(item) for item in self.dragged_items]
		width = max(rect.width() for rect in rects)
		height = sum(rect.height() for rect in rects)

		pixmap = QPixmap(width, height)
		pixmap.fill(Qt.GlobalColor.transparent)
		painter = QPainter(pixmap)

		y = 0
		for item, rect in zip(self.dragged_items, rects):
			painter.drawPixmap(0, y, self.viewport().grab(rect))
			y += rect.height()
		painter.end()
		
		drag = QDrag(self)
		mime = QMimeData()
		mime.setData(self.MIME_TYPE, b'move')
		drag.setMimeData(mime)
		drag.setPixmap(pixmap)
		drag.setHotSpot(pixmap.rect().topLeft())
		drag.exec(Qt.DropAction.MoveAction)

	def dragEnterEvent(self, event):
		if event.mimeData().hasFormat(self.MIME_TYPE):
			super().dragEnterEvent(event)
			if event.modifiers() & Qt.ControlModifier:
				event.setDropAction(Qt.DropAction.CopyAction)
			else:
				event.setDropAction(Qt.DropAction.MoveAction)
			event.acceptProposedAction()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		if event.mimeData().hasFormat(self.MIME_TYPE):
			super().dragMoveEvent(event)
			if event.modifiers() & Qt.ControlModifier:
				event.setDropAction(Qt.DropAction.CopyAction)
			else:
				event.setDropAction(Qt.DropAction.MoveAction)
			event.acceptProposedAction()
		else:
			event.ignore()

	def dropEvent(self, event):
		if not event.mimeData().hasFormat(self.MIME_TYPE):
			event.ignore()
			return
		moving = self.dragged_items

		if not moving:
			event.ignore()
			return

		target = self.itemAt(event.position().toPoint())
		if target is None:
			event.ignore()
			return
		position = self.dropIndicatorPosition()
		if target.parent() is None:
			if position != QAbstractItemView.DropIndicatorPosition.OnItem:
				event.ignore()
				return
			dest = target
			index = dest.childCount()
		else:
			dest = target.parent()
			index = dest.indexOfChild(target)
			if any(target is item for item in moving):
				event.ignore()
				return
			if position == QAbstractItemView.DropIndicatorPosition.OnItem:
				index += 1
			elif position == QAbstractItemView.DropIndicatorPosition.AboveItem:
				pass
			elif position == QAbstractItemView.DropIndicatorPosition.BelowItem:
				index += 1
			else:
				event.ignore()
				return
		if event.modifiers() & Qt.ControlModifier:
			new_items = []
			for item in moving:
				clone = item.clone()
				dest.insertChild(index, clone)
				new_items.append(clone)
				index += 1
			event.setDropAction(Qt.DropAction.CopyAction)
		else:
			for item in moving:
				if item.parent() is dest:
					old_index = dest.indexOfChild(item)
					if old_index < index:
						index -= 1
			for item in moving:
				parent = item.parent()
				old_index = parent.indexOfChild(item)
				parent.takeChild(old_index)
			for item in moving:
				dest.addChild(item)
				index += 1

			new_items = moving
			event.setDropAction(Qt.DropAction.MoveAction)

		self.clearSelection()
		for item in new_items:
			item.setSelected(True)
		self.recalc_chances()

		event.accept()

	def on_double_click(self, item, col):
		is_group = self.indexOfTopLevelItem(item) != -1
		if is_group:
			return
		if col == 3: col = 2
		self.editItem(item, col)
		self.recalc_chances()

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_F2:
			item = self.currentItem()
			if item is None: return
			self.on_double_click(item, self.currentColumn())
			event.accept()
			return
		super().keyPressEvent(event)

	def get_value(self) -> dict:
		res = {'groups': []}
		tot = 0

		for gid in range(self.topLevelItemCount()):
			group = self.topLevelItem(gid)
			gname = group.text(0)
			res['groups'].append(gname)
			for pid in range(group.childCount()):
				person = group.child(pid)
				idx = person.text(0)
				name = person.text(1)
				weight = int(person.text(2))
				res[str(tot)] = {'idx': idx, 'name': name, 'weight': weight, 'group': gname}
				tot += 1

		res['tot'] = tot
		return res

	def set_value(self, data: dict):
		self.clear()
		group_list = data['groups']
		for group in group_list:
			group_item = self.add_group(group)
			cur_people = get_people(data, group)
			for ps in cur_people:
				cur_person = data[ps]
				self.add_child(group_item, cur_person['idx'], cur_person['name'], str(cur_person['weight']))
			self.recalc_chances()
			group_item.setExpanded(True)