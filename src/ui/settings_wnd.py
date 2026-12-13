"""Settings file UI for RSAP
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

from PySide6.QtCore import Qt, QSize, QRegularExpression, QUrl, QStandardPaths, QTimer
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog, QTabWidget, QVBoxLayout, QWidget, QHBoxLayout, QPushButton, QLabel, QGroupBox, QButtonGroup, QRadioButton, QCheckBox, QLineEdit, QMessageBox, QSpinBox, QFileDialog, QLayout, QComboBox, QApplication, QStyleFactory, QGridLayout
from PySide6.QtGui import QRegularExpressionValidator

from core.config import DEFAULT_DATA
from core.utils import get_settings_wnd_dimension as g, get_window_dimension as gw, sanitize_path as p
from core.settings import save as s, load as l, imp, exp, imp_csv, exp_csv
from core.translator import tr, upd_lang, get_lang

from ui.name_table import NameTableWidget

from random import randint
import pathlib
import logging

lgr = logging.getLogger(__name__)

class SettingsWnd(QDialog):
	def __init__(self, parent):
		super().__init__(parent)
		self.parent = parent

		lgr.info('Settings window initiated.')

		self.setFixedSize(g())
		self.setWindowTitle(tr('stgwnd_title'))
		self.on_top = self.parent.on_top

		self.layout = QVBoxLayout(self)

		self.tabs = QTabWidget()
		self.general_widget = QWidget()
		self.appr_widget = QWidget()
		self.name_widget = QWidget()
		self.tabs.addTab(self.general_widget, tr('stgwnd_general'))
		self.tabs.addTab(self.appr_widget, tr('stgwnd_appr'))
		self.tabs.addTab(self.name_widget, tr('stgwnd_nc'))
		self.tabs.setCurrentIndex(0)
		self.layout.addWidget(self.tabs)

		self.buttons_layout = QHBoxLayout()

		self.ok = QPushButton(tr('stgwnd_ok'))
		self.cancel = QPushButton(tr('stgwnd_cancel'))
		self.apply = QPushButton(tr('stgwnd_apply'))
		self.help = QPushButton(tr('stgwnd_help'))

		self.buttons_layout.addWidget(self.help, alignment=Qt.AlignmentFlag.AlignLeft)
		self.buttons_layout.addStretch()
		self.buttons_layout.addWidget(self.ok, alignment=Qt.AlignmentFlag.AlignRight)
		self.buttons_layout.addWidget(self.cancel, alignment=Qt.AlignmentFlag.AlignRight)
		self.buttons_layout.addWidget(self.apply, alignment=Qt.AlignmentFlag.AlignRight)

		self.ok.setDefault(True)
		self.ok.clicked.connect(self.ok_callback)
		self.apply.clicked.connect(self.save_settings)
		self.cancel.clicked.connect(self.close)
		self.help.clicked.connect(self.open_help)

		self.layout.addLayout(self.buttons_layout)

		self.general_layout = QVBoxLayout()
		self.general_widget.setLayout(self.general_layout)
		self.general_layout.setSpacing(0)

		self.wnd_settings = QGroupBox(tr('stgwnd_wnd'))
		self.wnd_layout = QVBoxLayout()
		self.wnd_settings.setLayout(self.wnd_layout)
		self.general_layout.addWidget(self.wnd_settings)
		
		self.wnd_behavior_layout = QHBoxLayout()
		self.wnd_behavior = QLabel(tr('stgwnd_bhv'))
		self.wnd_behavior_layout.addWidget(self.wnd_behavior)
		self.wnd_bg = QButtonGroup()
		self.wnd_btns = []

		for txt in ['stgwnd_fixed', 'stgwnd_rsz']:
			rb = QRadioButton(tr(txt))
			self.wnd_bg.addButton(rb)
			self.wnd_behavior_layout.addWidget(rb)
			self.wnd_btns.append(rb)
		self.wnd_btns[int(l('wnd_behavior', 0))].setChecked(True)
		self.wnd_behavior_layout.addStretch()
		self.sot_chk = QCheckBox(tr('stgwnd_sot'))
		self.sot_chk.setChecked(int(l('stay_on_top', 1)))
		self.wnd_behavior_layout.addWidget(self.sot_chk)

		self.wnd_behavior_layout.setSpacing(0)
		self.wnd_layout.addLayout(self.wnd_behavior_layout)

		self.wnd_initsz_layout = QHBoxLayout()
		self.initsz_lbl = QLabel(tr('stgwnd_initsz'))
		self.wnd_initsz_layout.addWidget(self.initsz_lbl)

		self.initsz_x = QSpinBox()
		self.initsz_x.setRange(100, 1000)
		self.initsz_x.setSuffix(tr('stgwnd_px'))
		self.initsz_wd = QLabel(tr('stgwnd_w'))
		try:
			self.initsz_x.setValue(int(l('initsz', gw()).width()))
		except:
			self.initsz_x.setValue(int(l('initsz', gw())[0]))
		self.wnd_initsz_layout.addWidget(self.initsz_wd, alignment=Qt.AlignmentFlag.AlignLeft)
		self.wnd_initsz_layout.addWidget(self.initsz_x, alignment=Qt.AlignmentFlag.AlignLeft)

		self.initsz_y = QSpinBox()
		self.initsz_y.setRange(100, 1000)
		self.initsz_y.setSuffix(tr('stgwnd_px'))
		self.initsz_he = QLabel(tr('stgwnd_h'))
		try:
			self.initsz_y.setValue(int(l('initsz', gw()).height()))
		except:
			self.initsz_y.setValue(int(l('initsz', gw())[1]))
		self.wnd_initsz_layout.addWidget(self.initsz_he, alignment=Qt.AlignmentFlag.AlignLeft)
		self.wnd_initsz_layout.addWidget(self.initsz_y, alignment=Qt.AlignmentFlag.AlignLeft)
		self.wnd_initsz_layout.addStretch()

		self.wnd_layout.addLayout(self.wnd_initsz_layout)

		self.seed_settings = QGroupBox(tr('stgwnd_seed'))
		self.seed_layout_ = QVBoxLayout()
		self.seed_layout = QHBoxLayout()
		self.seed_settings.setLayout(self.seed_layout_)
		self.general_layout.addWidget(self.seed_settings)

		self.seed_type_lbl = QLabel(tr('stgwnd_type'))
		self.seed_layout.addWidget(self.seed_type_lbl)

		self.seed_bg = QButtonGroup()
		self.seed_type = int(l('seed_type', 0))
		self.cur_seed = l('rand_seed', randint(0, int(1e15)))
		self.seed_btns = []

		for txt in ['stgwnd_rand', 'stgwnd_cst']:
			rb = QRadioButton(tr(txt))
			self.seed_bg.addButton(rb)
			self.seed_layout.addWidget(rb)
			self.seed_btns.append(rb)
		self.seed_btns[self.seed_type].setChecked(True)
		self.seed_bg.idClicked.connect(self.seed_btn_changed)

		self.seed_entry = QLineEdit()
		self.seed_entry.setValidator(QRegularExpressionValidator(QRegularExpression(r'[0-9]{1,15}'), self.seed_entry))
		self.seed_entry.setText(str(self.cur_seed) if self.seed_type else tr('stgwnd__rand'))
		self.seed_entry.setEnabled(self.seed_type)
		self.seed_layout.addWidget(self.seed_entry)

		self.seed_layout_.addLayout(self.seed_layout)

		self.seed_warn = QLabel(tr('stgwnd_seedwarn'))
		self.seed_warn.setWordWrap(True)
		self.seed_layout_.addWidget(self.seed_warn)

		self.autostop_settings = QGroupBox(tr('stgwnd_ats'))
		self.autostop_layout = QVBoxLayout()
		self.autostop_settings.setLayout(self.autostop_layout)
		self.general_layout.addWidget(self.autostop_settings)

		self.ats_num_layout = QHBoxLayout()
		self.ats_num_lbl = QLabel(tr('stgwnd_pp'))
		self.ats_num_layout.addWidget(self.ats_num_lbl)
		self.ats_num = QSpinBox()
		self.ats_num.setSuffix(tr('stgwnd_ps'))
		self.ats_num.setRange(1, 500)
		self.ats_num.setSingleStep(1)
		self.ats_num.setValue(int(l('ats_num', 20)))
		self.ats_num_layout.addWidget(self.ats_num)
		self.autostop_layout.addLayout(self.ats_num_layout)

		self.ats_time_layout = QHBoxLayout()
		self.ats_time_lbl = QLabel(tr('stgwnd_dl'))
		self.ats_time_layout.addWidget(self.ats_time_lbl)
		self.ats_time = QSpinBox()
		self.ats_time.setSuffix(tr('stgwnd_ms'))
		self.ats_time.setRange(10, 1000)
		self.ats_time.setSingleStep(10)
		self.ats_time.setValue(int(l('ats_time', 100)))
		self.ats_time_layout.addWidget(self.ats_time)
		self.autostop_layout.addLayout(self.ats_time_layout)

		self.antirep_settings = QGroupBox(tr('stgwnd_antirep'))
		self.antirep_layout_ = QVBoxLayout()
		self.antirep_settings.setLayout(self.antirep_layout_)
		self.general_layout.addWidget(self.antirep_settings)
		
		self.antirep_enabled = int(l('antirep_enabled', 1))
		self.antirep_chk = QCheckBox(tr('stgwnd_enb'))
		self.antirep_chk.setChecked(self.antirep_enabled)
		self.antirep_chk.checkStateChanged.connect(self.antirep_changed)
		self.antirep_layout_.addWidget(self.antirep_chk)

		self.antirep_layout = QHBoxLayout()
		self.antirep_layout_.addLayout(self.antirep_layout)
		self.antirep_lbl = QLabel(tr('stgwnd_norep'))
		self.antirep_layout.addWidget(self.antirep_lbl)

		self.antirep_num = int(l('antirep_num', int(l('data', DEFAULT_DATA)['tot']) // 2))
		self.antirep_numspn = QSpinBox()
		self.antirep_numspn.setRange(1, l('data', DEFAULT_DATA)['tot'])
		self.antirep_numspn.setSingleStep(1)
		self.antirep_numspn.setValue(self.antirep_num if self.antirep_enabled else 1)
		self.antirep_numspn.setSuffix(tr('stgwnd_ps'))
		self.antirep_numspn.setEnabled(self.antirep_enabled)
		self.antirep_layout.addWidget(self.antirep_numspn)

		self.antirep_note = QLabel(tr('stgwnd_note'))
		self.antirep_layout_.addWidget(self.antirep_note)

		self.ie_settings = QGroupBox(tr('stgwnd_impexp'))
		self.ie_layout = QHBoxLayout()
		self.ie_settings.setLayout(self.ie_layout)
		self.general_layout.addWidget(self.ie_settings)

		self.ie_lbl = QLabel(tr('stgwnd_impexpnote'))
		self.ie_lbl.setWordWrap(True)
		self.ie_layout.addWidget(self.ie_lbl)

		self.ie_btn = QVBoxLayout()
		self.import_btn = QPushButton(tr('stgwnd_impexp').split('/')[0])
		self.import_btn.clicked.connect(self.import_settings)
		self.ie_btn.addWidget(self.import_btn)
		self.export_btn = QPushButton(tr('stgwnd_impexp').split('/')[1])
		self.export_btn.clicked.connect(self.export_settings)
		self.ie_btn.addWidget(self.export_btn)
		self.ie_layout.addLayout(self.ie_btn)

		self.general_layout.addStretch()

		# -------------------------------

		self.appr_layout = QVBoxLayout()
		self.appr_widget.setLayout(self.appr_layout)

		self.theme_widget = QGroupBox(tr('stgwnd_theme'))
		self.appr_layout.addWidget(self.theme_widget)
		self.theme_layout_ = QVBoxLayout()
		self.theme_layout = QHBoxLayout()

		self.theme_warn = QLabel(tr('stgwnd_themewarn'))
		self.theme_warn.setWordWrap(True)
		self.theme_layout_.addWidget(self.theme_warn)

		self.style_layout = QHBoxLayout()
		self.theme_layout_.addLayout(self.style_layout)
		self.style_lbl = QLabel(tr('stgwnd_style'))
		self.style_layout.addWidget(self.style_lbl)

		self.style_cbb = QComboBox()
		self.style_cbb.addItems(list(QStyleFactory.keys()))

		if l('style', QApplication.style().name()) not in QStyleFactory.keys():
			s('style', QApplication.style().name())

		self.style_cbb.setCurrentIndex(self.style_cbb.findText(l('style', QApplication.style().name()), flags=~Qt.MatchFixedString))
		self.style_layout.addWidget(self.style_cbb)
		self.style_layout.addStretch()

		self.theme_layout_.addLayout(self.theme_layout)
		self.theme_widget.setLayout(self.theme_layout_)

		self.theme_lbl = QLabel(tr('stgwnd_seltheme'))
		self.theme_layout.addWidget(self.theme_lbl)

		self.theme_cbb = QComboBox()
		self.theme_cbb.addItems([tr('stgwnd_sysdef'), tr('stgwnd_light'), tr('stgwnd_dark')])
		self.theme_cbb.setCurrentIndex(int(l('theme', 0)))
		self.theme_layout.addWidget(self.theme_cbb)

		self.theme_layout.addStretch()

		self.lang_widget = QGroupBox(tr('stgwnd_lang'))
		self.appr_layout.addWidget(self.lang_widget)
		self.lang_layout = QHBoxLayout()
		self.lang_widget.setLayout(self.lang_layout)

		self.lang_lbl = QLabel(tr('stgwnd_sellang'))
		self.lang_layout.addWidget(self.lang_lbl)

		self.lang_cbb = QComboBox()
		self.lang_cbb.addItems(['English', '简体中文', '繁體中文'])
		self.lang_cbb.setCurrentIndex(int(l('lang', 0)))
		self.lang_layout.addWidget(self.lang_cbb)

		self.lang_layout.addStretch()

		self.appr_layout.addStretch()

		# --------------------------------

		self.name_layout_ = QVBoxLayout()
		self.name_widget.setLayout(self.name_layout_)

		self.name_warn = QLabel(tr('stgwnd_namewarn'))
		self.name_warn.setWordWrap(True)
		self.name_layout_.addWidget(self.name_warn)

		self.name_layout = QHBoxLayout()
		self.name_layout_.addLayout(self.name_layout)

		self.btns_widget = QWidget()
		self.btns_layout = QVBoxLayout()
		self.btns_widget.setLayout(self.btns_layout)
		self.btns_layout.setContentsMargins(5, 0, 5, 0)

		self.add_btn = QPushButton(tr('stgwnd_add'))
		self.edit_btn = QPushButton(tr('stgwnd_edit'))
		self.del_btn = QPushButton(tr('stgwnd_del'))

		self.btns_layout.addWidget(self.add_btn)
		self.btns_layout.addWidget(self.edit_btn)
		self.btns_layout.addWidget(self.del_btn)

		self.addg_btn = QPushButton(tr('stgwnd_addg'))
		self.editg_btn = QPushButton(tr('stgwnd_editg'))
		self.delg_btn = QPushButton(tr('stgwnd_delg'))

		self.btns_layout.addSpacing(self.height() // 30)
		self.btns_layout.addWidget(self.addg_btn)
		self.btns_layout.addWidget(self.editg_btn)
		self.btns_layout.addWidget(self.delg_btn)

		self.name_table = NameTableWidget(self, self.add_btn, self.edit_btn, self.del_btn, self.addg_btn, self.editg_btn, self.delg_btn)
		tmp_font = self.add_btn.font()
		tmp_font.setPointSize(tmp_font.pointSize() * 6 // 5)
		self.name_table.setFont(tmp_font)
		self.name_table.set_value(dict(l('data', DEFAULT_DATA)))
		self.name_layout.addWidget(self.name_table, stretch=1)
		self.name_layout.addWidget(self.btns_widget, alignment=Qt.AlignmentFlag.AlignTop)

		self.layout.setSizeConstraint(QLayout.SetFixedSize)

	def seed_btn_changed(self, button_id):
		self.seed_type = self.seed_btns[1].isChecked()
		if self.seed_type:
			self.seed_entry.setText(str(self.cur_seed))
		else:
			try:
				self.cur_seed = int(self.seed_entry.text())
			except: pass
			self.seed_entry.setText(tr('stgwnd__rand'))
		self.seed_entry.setEnabled(self.seed_type)

	def antirep_changed(self, state):
		if self.antirep_enabled == self.antirep_chk.isChecked():
			return
		self.antirep_enabled = self.antirep_chk.isChecked()
		if self.antirep_enabled:
			self.antirep_numspn.setValue(self.antirep_num)
		else:
			self.antirep_num = self.antirep_numspn.value()
			self.antirep_numspn.setValue(1)
		self.antirep_numspn.setEnabled(self.antirep_enabled)

	def reload_settings(self, soft=False):
		if not soft:
			self.tabs.setCurrentIndex(0)
		self.wnd_btns[int(l('wnd_behavior', 0))].setChecked(True)
		self.antirep_numspn.setRange(1, max(1, l('data', DEFAULT_DATA)['tot']))
		self.sot_chk.setChecked(int(l('stay_on_top', 1)))
		try:
			self.initsz_x.setValue(int(l('initsz', gw()).width()))
		except:
			self.initsz_x.setValue(int(l('initsz', gw())[0]))
		try:
			self.initsz_y.setValue(int(l('initsz', gw()).height()))
		except:
			self.initsz_y.setValue(int(l('initsz', gw())[1]))
		self.seed_type = int(l('seed_type', 0))
		self.cur_seed = l('rand_seed', randint(0, int(1e15)))
		self.seed_btn_changed(0)
		self.ats_num.setValue(int(l('ats_num', 20)))
		self.ats_time.setValue(int(l('ats_time', 100)))
		self.antirep_enabled = int(l('antirep_enabled', 1))

		self.antirep_chk.setChecked(self.antirep_enabled)
		self.antirep_num = int(l('antirep_num', int(l('data', DEFAULT_DATA)['tot']) // 2))
		self.antirep_numspn.setRange(1, l('data', DEFAULT_DATA)['tot'])
		self.antirep_changed(0)

		self.style_cbb.adjustSize()
		self.theme_cbb.adjustSize()

		self.name_table.set_value(dict(l('data', DEFAULT_DATA)))

	def reload_lang(self):
		self.setWindowTitle(tr('stgwnd_title'))
		self.tabs.setTabText(0, tr('stgwnd_general'))
		self.tabs.setTabText(1, tr('stgwnd_appr'))
		self.tabs.setTabText(2, tr('stgwnd_nc'))
		self.ok.setText(tr('stgwnd_ok'))
		self.cancel.setText(tr('stgwnd_cancel'))
		self.apply.setText(tr('stgwnd_apply'))
		self.help.setText(tr('stgwnd_help'))
		self.wnd_settings.setTitle(tr('stgwnd_wnd'))
		self.wnd_behavior.setText(tr('stgwnd_bhv'))
		self.wnd_btns[0].setText(tr('stgwnd_fixed'))
		self.wnd_btns[1].setText(tr('stgwnd_rsz'))
		self.sot_chk.setText(tr('stgwnd_sot'))
		self.initsz_lbl.setText(tr('stgwnd_initsz'))
		self.initsz_x.setSuffix(tr('stgwnd_px'))
		self.initsz_x.setSuffix(tr('stgwnd_px'))
		self.initsz_y.setSuffix(tr('stgwnd_px'))
		self.initsz_wd.setText(tr('stgwnd_w'))
		self.initsz_he.setText(tr('stgwnd_h'))

		self.seed_settings.setTitle(tr('stgwnd_seed'))
		self.seed_type_lbl.setText(tr('stgwnd_type'))
		self.seed_btns[0].setText(tr('stgwnd_rand'))
		self.seed_btns[1].setText(tr('stgwnd_cst'))
		self.seed_entry.setText(str(self.cur_seed) if self.seed_type else tr('stgwnd__rand'))
		self.seed_warn.setText(tr('stgwnd_seedwarn'))

		self.autostop_settings.setTitle(tr('stgwnd_ats'))
		self.ats_num_lbl.setText(tr('stgwnd_pp'))
		self.ats_num.setSuffix(tr('stgwnd_ps'))
		self.ats_time_lbl.setText(tr('stgwnd_dl'))
		self.ats_time.setSuffix(tr('stgwnd_ms'))

		self.antirep_settings.setTitle(tr('stgwnd_antirep'))
		self.antirep_chk.setText(tr('stgwnd_enb'))
		self.antirep_lbl.setText(tr('stgwnd_norep'))
		self.antirep_numspn.setSuffix(tr('stgwnd_ps'))
		self.antirep_note.setText(tr('stgwnd_note'))

		self.ie_settings.setTitle(tr('stgwnd_impexp'))
		self.ie_lbl.setText(tr('stgwnd_impexpnote'))
		self.import_btn.setText(tr('stgwnd_impexp').split('/')[0])
		self.export_btn.setText(tr('stgwnd_impexp').split('/')[1])

		self.theme_widget.setTitle(tr('stgwnd_theme'))
		self.theme_lbl.setText(tr('stgwnd_seltheme'))
		self.style_lbl.setText(tr('stgwnd_style'))
		self.theme_cbb.setItemText(0, tr('stgwnd_sysdef'))
		self.theme_cbb.setItemText(1, tr('stgwnd_light'))
		self.theme_cbb.setItemText(2, tr('stgwnd_dark'))
		self.theme_warn.setText(tr('stgwnd_themewarn'))

		self.lang_widget.setTitle(tr('stgwnd_lang'))
		self.lang_lbl.setText(tr('stgwnd_sellang'))

		self.name_warn.setText(tr('stgwnd_namewarn'))
		self.add_btn.setText(tr('stgwnd_add'))
		self.edit_btn.setText(tr('stgwnd_edit'))
		self.del_btn.setText(tr('stgwnd_del'))

		self.addg_btn.setText(tr('stgwnd_addg'))
		self.editg_btn.setText(tr('stgwnd_editg'))
		self.delg_btn.setText(tr('stgwnd_delg'))

	def save_settings(self, ok=False):
		s('lang', int(self.lang_cbb.currentIndex()))
		upd_lang()
		s('wnd_behavior', int(self.wnd_btns[1].isChecked()))
		s('stay_on_top', int(self.sot_chk.isChecked()))

		s('initsz', QSize(int(self.initsz_x.value()), int(self.initsz_y.value())))

		s('seed_type', int(self.seed_btns[1].isChecked()))
		if self.seed_type:
			self.cur_seed = self.seed_entry.text()
		s('rand_seed', int(self.cur_seed))

		s('ats_num', self.ats_num.value())
		s('ats_time', self.ats_time.value())

		s('antirep_enabled', int(self.antirep_enabled))
		s('antirep_num', int(self.antirep_numspn.value() if self.antirep_enabled else self.antirep_num))

		s('data', self.name_table.get_value())

		s('style', self.style_cbb.currentText())
		QApplication.setStyle(QStyleFactory.create(self.style_cbb.currentText()))
		s('theme', int(self.theme_cbb.currentIndex()))
		tmp_idx = self.theme_cbb.currentIndex()
		if tmp_idx == 0:
			QApplication.styleHints().setColorScheme(Qt.ColorScheme.Unknown)
		elif tmp_idx == 1:
			QApplication.styleHints().setColorScheme(Qt.ColorScheme.Light)
		elif tmp_idx == 2:
			QApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark)

		QApplication.removeTranslator(self.parent.translator)
		self.parent.translator.load(p(get_lang(), True))
		QApplication.installTranslator(self.parent.translator)
		self.reload_lang()
		self.name_table.reload_lang()
		self.parent.reload_lang()

		self.reload_settings(True)
		self.parent.reload_settings()
		self.parent.random_engine.reload_settings()
		if not ok:
			if self.on_top != int(l('stay_on_top', 1)):
				self.on_top = int(l('stay_on_top', 1))
				self.setWindowFlag(Qt.WindowStaysOnTopHint, self.on_top)
				self.on_top = int(l('stay_on_top', 1))
				self.close()
				QTimer.singleShot(0, self.parent.upd_wndflags)
				QTimer.singleShot(0, self.parent.on_settings)
	
	def open_help(self):
		QDesktopServices.openUrl(QUrl('https://candyman33.cc/p/RSAP/h/'))

	def ok_callback(self):
		self.save_settings(True)
		self.close()
		QTimer.singleShot(0, self.parent.upd_wndflags)

	def imp_settings(self, data: dict):
		self.antirep_chk.setChecked(data['antirep_enabled'])
		self.antirep_num = int(data['antirep_num'])
		self.antirep_numspn.setRange(1, int(data['data']['tot']))
		self.antirep_changed(0)

		self.ats_num.setValue(int(data['ats_num']))
		self.ats_time.setValue(int(data['ats_time']))

		self.name_table.set_value(data['data'])

		self.seed_type = int(data['seed_type'])
		self.cur_seed = int(data['rand_seed'])
		self.seed_btn_changed(0)

	def import_settings(self):
		dialog = QFileDialog(self, tr('impexp_imp') + ' - RSAP')
		dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
		dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
		dialog.setDirectory(str(l('stg_dir', QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation))))
		dialog.setNameFilters([tr('impexp_rsap'), tr('impexp_csv')])

		dialog.setLabelText(QFileDialog.DialogLabel.LookIn, QFileDialog.tr('Look in:'))
		dialog.setLabelText(QFileDialog.DialogLabel.FileType, QFileDialog.tr('Files of type:'))

		if dialog.exec() == QDialog.Accepted and dialog.selectedFiles():
			filename = dialog.selectedFiles()[0]
			s('stg_dir', str(pathlib.Path(filename).parent))
			filter = dialog.selectedNameFilter()
			if filter == tr('impexp_rsap'):
				self.imp_settings(imp(filename))
			else:
				res = imp_csv(filename)
				if res is None:
					QMessageBox.critical(self, tr('updchk_error'), tr('csv_err'), QMessageBox.StandardButton.Ok)
				else:
					self.name_table.set_value(res)

	def export_settings(self):
		dialog = QFileDialog(self, tr('impexp_exp') + ' - RSAP')
		dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
		dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
		dialog.setDefaultSuffix('.rsap')
		dialog.setDirectory(str(l('stg_dir', QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation))))
		dialog.setNameFilters([tr('impexp_rsap'), tr('impexp_csv')])

		dialog.setLabelText(QFileDialog.DialogLabel.LookIn, QFileDialog.tr('Look in:'))
		dialog.setLabelText(QFileDialog.DialogLabel.FileType, QFileDialog.tr('Files of type:'))

		if dialog.exec() == QDialog.Accepted and dialog.selectedFiles():
			filename = dialog.selectedFiles()[0]
			s('stg_dir', str(pathlib.Path(filename).parent))
			filter = dialog.selectedNameFilter()
			if filter == tr('impexp_rsap'):
				exp(filename)
			else:
				exp_csv(filename)