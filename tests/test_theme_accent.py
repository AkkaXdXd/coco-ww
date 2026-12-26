"""主色固定是金色, 上面的字和勾按对比度挑深色, 深浅两种主题都看得清。"""
import os
import unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from ok.ui.qt.kit.theme import DEFAULT_ACCENT, Theme, ThemeManager, contrast_ratio, text_on
from src.gui.HomeTab import ACCENT


class AccentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_same_gold_as_home(self):
        self.assertEqual(DEFAULT_ACCENT, ACCENT)

    def test_text_on_accent_is_readable(self):
        for mode in (Theme.DARK, Theme.LIGHT):
            manager = ThemeManager()
            manager.set_theme(mode)
            self.assertGreaterEqual(contrast_ratio(manager.accent(), manager.color('on_accent')), 4.5, mode)
            self.assertIn(f"color: {manager.color('on_accent').name()}; font-weight: 600", manager.stylesheet())

    def test_lines_stand_out_on_a_white_page(self):
        manager = ThemeManager()
        manager.set_theme(Theme.LIGHT)
        self.assertGreaterEqual(contrast_ratio(manager.accent(), QColor('#FFFFFF')), 3.0)

    def test_dark_fill_gets_white_text(self):
        self.assertEqual(text_on(QColor('#0F3D6B')).name().upper(), '#FFFFFF')
