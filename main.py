#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Creator Pro 6.2 — by ridox
نسخة ملف واحد: PySide6 + 6 ثيمات + RTL + تبويبات + حفظ + مقارنة
"""

import difflib
import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton,
    QSplitter, QTabWidget, QTextEdit, QVBoxLayout, QWidget,
)

# ======================== الهوية ========================
APP_NAME = "File Creator Pro"
APP_VERSION = "6.2"
APP_AUTHOR = "ridox"
APP_TAGLINE = f"by {APP_AUTHOR}"

# ======================== الإعدادات ========================
APP_DIR = Path.home() / ".file_creator_pro"
SETTINGS_FILE = APP_DIR / "settings.json"
BACKUP_DIR = APP_DIR / "backups"
MAX_SIZE_WARN = 15 * 1024 * 1024


def log_action(text):
    try:
        APP_DIR.mkdir(parents=True, exist_ok=True)
        with (APP_DIR / "history.log").open("a", encoding="utf-8") as f:
            from datetime import datetime
            f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {text}\n")
    except OSError:
        pass


def safe_filename(name):
    import re
    cleaned = name.strip()
    if not cleaned or cleaned in {".", ".."}:
        raise ValueError("أدخل اسم ملف صحيحًا.")
    if Path(cleaned).name != cleaned or re.search(r'[<>:"/\\|?*]', cleaned):
        raise ValueError("اكتب اسم الملف فقط، دون مسار.")
    return cleaned


def atomic_write(path, content, encoding="utf-8"):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp")
    try:
        with tmp.open("w", encoding=encoding, newline="") as f:
            f.write(content)
        tmp.replace(path)
    except Exception:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def make_backup(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    import shutil
    from datetime import datetime
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup = BACKUP_DIR / f"{path.name}.{stamp}.backup"
    shutil.copy2(path, backup)
    return backup


def is_large(path):
    try:
        return path.is_file() and path.stat().st_size > MAX_SIZE_WARN
    except OSError:
        return False


# ======================== الثيمات ========================
DARK = {
    "name": "داكن",
    "bg": "#0f1115", "surface": "#171a21", "surface2": "#222733",
    "border": "#2a2f3a", "fg": "#e6e9ef", "fg_dim": "#8b93a1",
    "accent": "#4f8cff", "accent_hover": "#3a75e6", "accent_fg": "#ffffff",
    "success": "#2ecc71", "danger": "#ff5c5c", "warning": "#ffb020",
    "field": "#12151b", "selection": "#2b3a55",
}

LIGHT = {
    "name": "فاتح",
    "bg": "#f5f7fb", "surface": "#ffffff", "surface2": "#eef1f7",
    "border": "#d7dce6", "fg": "#1b1f27", "fg_dim": "#6b7280",
    "accent": "#2f6fed", "accent_hover": "#1f5bd6", "accent_fg": "#ffffff",
    "success": "#16a34a", "danger": "#dc2626", "warning": "#d97706",
    "field": "#ffffff", "selection": "#cfe0ff",
}

MIDNIGHT = {
    "name": "أزرق ليلي",
    "bg": "#0b1220", "surface": "#111a2e", "surface2": "#1a2740",
    "border": "#243352", "fg": "#e3ecff", "fg_dim": "#8195b8",
    "accent": "#5aa9ff", "accent_hover": "#3d8fe6", "accent_fg": "#04101f",
    "success": "#34d399", "danger": "#f87171", "warning": "#fbbf24",
    "field": "#0d1526", "selection": "#23406b",
}

PURPLE = {
    "name": "بنفسجي",
    "bg": "#140f1f", "surface": "#1c142c", "surface2": "#2a1e42",
    "border": "#3a2b57", "fg": "#ece5ff", "fg_dim": "#9d8fbf",
    "accent": "#a26bff", "accent_hover": "#8a52f0", "accent_fg": "#ffffff",
    "success": "#4ade80", "danger": "#fb7185", "warning": "#facc15",
    "field": "#161025", "selection": "#3c2a63",
}

EMERALD = {
    "name": "زمردي",
    "bg": "#0b1613", "surface": "#11201b", "surface2": "#162a23",
    "border": "#234238", "fg": "#e2f5ee", "fg_dim": "#84a99c",
    "accent": "#2dd4a7", "accent_hover": "#1fb890", "accent_fg": "#03140f",
    "success": "#34d399", "danger": "#f87171", "warning": "#fbbf24",
    "field": "#0d1a15", "selection": "#1f4a3c",
}

WARM = {
    "name": "دافئ",
    "bg": "#1a1410", "surface": "#241c15", "surface2": "#30251a",
    "border": "#4a3826", "fg": "#f5e9d8", "fg_dim": "#b09a7e",
    "accent": "#ff9d4d", "accent_hover": "#e8853a", "accent_fg": "#1a0f05",
    "success": "#7bc96f", "danger": "#ff6b6b", "warning": "#ffd166",
    "field": "#1c1510", "selection": "#5c3f24",
}

THEMES = {
    "داكن": DARK, "فاتح": LIGHT, "أزرق ليلي": MIDNIGHT,
    "بنفسجي": PURPLE, "زمردي": EMERALD, "دافئ": WARM,
}


def build_qss(theme):
    return f"""
QMainWindow, QWidget {{
    background: {theme["bg"]};
    color: {theme["fg"]};
    font-family: "IBM Plex Sans Arabic", "Segoe UI", sans-serif;
    font-size: 12pt;
}}
QPushButton {{
    background: {theme["surface2"]};
    color: {theme["fg"]};
    border: 1px solid {theme["border"]};
    border-radius: 6px;
    padding: 6px 12px;
}}
QPushButton:hover {{ background: {theme["border"]}; }}
QPushButton:pressed {{ background: {theme["accent"]}; color: {theme["accent_fg"]}; }}
QLineEdit, QPlainTextEdit, QTextEdit {{
    background: {theme["field"]};
    color: {theme["fg"]};
    border: 1px solid {theme["border"]};
    border-radius: 6px;
    padding: 6px;
    selection-background-color: {theme["selection"]};
    selection-color: {theme["fg"]};
}}
QTabWidget::pane {{ border: 1px solid {theme["border"]}; border-radius: 6px; }}
QTabBar::tab {{
    background: {theme["surface2"]};
    color: {theme["fg"]};
    padding: 6px 12px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}}
QTabBar::tab:selected {{ background: {theme["accent"]}; color: {theme["accent_fg"]}; }}
QTabBar::tab:hover {{ background: {theme["border"]}; }}
QComboBox {{
    background: {theme["field"]};
    color: {theme["fg"]};
    border: 1px solid {theme["border"]};
    border-radius: 6px;
    padding: 4px 8px;
}}
QComboBox QAbstractItemView {{
    background: {theme["surface"]};
    color: {theme["fg"]};
    selection-background-color: {theme["accent"]};
    selection-color: {theme["accent_fg"]};
    border: 1px solid {theme["border"]};
}}
QStatusBar {{ background: {theme["surface"]}; color: {theme["fg_dim"]}; }}
QMenuBar {{ background: {theme["surface"]}; color: {theme["fg"]}; }}
QMenuBar::item:selected {{ background: {theme["surface2"]}; }}
QMenu {{
    background: {theme["surface"]};
    color: {theme["fg"]};
    border: 1px solid {theme["border"]};
}}
QMenu::item:selected {{ background: {theme["accent"]}; color: {theme["accent_fg"]}; }}
QSplitter::handle {{ background: {theme["border"]}; }}
QScrollBar:vertical {{
    background: {theme["field"]}; width: 12px; margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {theme["border"]}; border-radius: 6px; min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{ background: {theme["accent"]}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background: {theme["field"]}; height: 12px; margin: 0;
}}
QScrollBar::handle:horizontal {{
    background: {theme["border"]}; border-radius: 6px; min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{ background: {theme["accent"]}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
"""


# ======================== تظليل نحوي ========================
DARK_COLORS = {
    "kw": "#c678dd", "str": "#98c379", "cmt": "#5c6370",
    "num": "#d19a66", "fn": "#61afef", "tag": "#e06c75",
    "attr": "#d19a66", "op": "#56b6c2", "var": "#e06c75",
}

LIGHT_COLORS = {
    "kw": "#a626a4", "str": "#50a14f", "cmt": "#a0a1a7",
    "num": "#986801", "fn": "#4078f2", "tag": "#e45649",
    "attr": "#986801", "op": "#0184bc", "var": "#e45649",
}

EXT_TO_LANG = {
    ".py": "python", ".js": "javascript", ".ts": "typescript",
    ".html": "html", ".htm": "html", ".css": "css",
    ".json": "json", ".md": "markdown", ".sql": "sql",
}


class SimpleHighlighter(QSyntaxHighlighter):
    def __init__(self, document, path_getter, dark=True):
        super().__init__(document)
        self.path_getter = path_getter
        self.dark = dark
        self._formats = {}

    def set_dark(self, dark):
        self.dark = dark
        self._formats.clear()
        self.rehighlight()

    def _format(self, tag):
        if tag in self._formats:
            return self._formats[tag]
        colors = DARK_COLORS if self.dark else LIGHT_COLORS
        color = colors.get(tag)
        fmt = QTextCharFormat()
        if color:
            fmt.setForeground(QColor(color))
        if tag == "cmt":
            fmt.setFontItalic(True)
        self._formats[tag] = fmt
        return fmt

    def highlightBlock(self, text):
        import re
        path = Path(self.path_getter() or "untitled.txt")
        lang = EXT_TO_LANG.get(path.suffix.lower())
        if not lang:
            return
        rules = {
            "python": [
                (r"\b(def|class|return|if|elif|else|for|while|in|not|and|or|"
                 r"import|from|as|with|try|except|finally|raise|pass|break|"
                 r"continue|lambda|yield|global|nonlocal|assert|del|is|None|"
                 r"True|False|async|await|match|case)\b", "kw"),
                (r"#[^\n]*", "cmt"),
                (r'"""(?:.|\n)*?"""|\'\'\'(?:.|\n)*?\'\'\'|'
                 r'"[^"\n]*"|\'[^\'\n]*\'', "str"),
                (r"\b\d+(?:\.\d+)?\b", "num"),
            ],
            "javascript": [
                (r"\b(function|const|let|var|if|else|for|while|do|switch|"
                 r"case|return|class|extends|new|this|import|export|from|"
                 r"default|async|await|try|catch|finally|throw|true|false|"
                 r"null|undefined)\b", "kw"),
                (r"//[^\n]*|/\*(?:.|\n)*?\*/", "cmt"),
                (r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`', "str"),
                (r"\b\d+(?:\.\d+)?\b", "num"),
            ],
            "json": [
                (r'"[^"\n]*"(?=\s*:)', "kw"),
                (r'"[^"\n]*"', "str"),
                (r"\b-?\d+(?:\.\d+)?\b", "num"),
                (r"\b(?:true|false|null)\b", "cmt"),
            ],
            "html": [
                (r"<!--(?:.|\n)*?-->", "cmt"),
                (r"</?[a-zA-Z][^>]*>", "tag"),
                (r'"[^"]*"|\'[^\']*\'', "str"),
            ],
            "css": [
                (r"/\*(?:.|\n)*?\*/", "cmt"),
                (r"[.#]?[a-zA-Z-]+\s*(?=\{)", "tag"),
                (r"[a-zA-Z-]+(?=\s*:)", "attr"),
                (r"#[0-9a-fA-F]{3,8}\b", "num"),
            ],
            "sql": [
                (r"\b(SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|"
                 r"CREATE|TABLE|DROP|ALTER|INDEX|JOIN|LEFT|RIGHT|INNER|"
                 r"OUTER|ON|AS|AND|OR|NOT|NULL|IS|IN|LIKE|ORDER|BY|GROUP|"
                 r"HAVING|LIMIT|OFFSET|DISTINCT|UNION|ALL|PRIMARY|KEY|FOREIGN|"
                 r"REFERENCES|DEFAULT)\b", "kw"),
                (r"--[^\n]*", "cmt"),
                (r'"[^"]*"|\'[^\']*\'', "str"),
            ],
            "markdown": [
                (r"^#{1,6}\s.*$", "kw"),
                (r"\*\*[^*]+\*\*|__[^_]+__", "str"),
                (r"`[^`]+`", "num"),
            ],
        }.get(lang, [])
        for pattern, tag in rules:
            flags = re.IGNORECASE if lang == "sql" else 0
            for m in re.finditer(pattern, text, flags):
                self.setFormat(m.start(), m.end() - m.start(), self._format(tag))


class CodeEditor(QPlainTextEdit):
    def __init__(self, path_getter=lambda: ""):
        super().__init__()
        font = QFont("Consolas", 11)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        self.setTabStopDistance(4 * self.fontMetrics().horizontalAdvance(" "))
        self.highlighter = SimpleHighlighter(self.document(), path_getter)
        self._timer = QTimer(self)
        self._timer.setInterval(300)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.highlighter.rehighlight)
        self.textChanged.connect(self._timer.start)

    def set_dark(self, dark):
        self.highlighter.set_dark(dark)


# ======================== النافذة الرئيسية ========================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setLayoutDirection(Qt.RightToLeft)
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION} — {APP_TAGLINE}")
        self.resize(1320, 820)

        self.workspace_root = Path.home()
        self._theme_name = "داكن"
        self.dark = True

        self._build_ui()
        self._load_settings()
        self._apply_theme()
        self._setup_autosave()
        self._new_tab("ملف_جديد.py", "")
        self.statusBar().showMessage(f"{APP_NAME} {APP_VERSION} — {APP_TAGLINE}  |  جاهز")

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)

        # ===== الترويسة: الاسم + by ridox =====
        header = QHBoxLayout()
        self.title_lbl = QLabel(f"◆ {APP_NAME}")
        self.title_lbl.setStyleSheet("font-size: 16pt; font-weight: bold;")
        header.addWidget(self.title_lbl)

        self.version_lbl = QLabel(f"v{APP_VERSION}")
        self.version_lbl.setStyleSheet("font-size: 10pt;")
        header.addWidget(self.version_lbl)

        header.addStretch()

        self.author_lbl = QLabel(f"by {APP_AUTHOR} ✨")
        self.author_lbl.setStyleSheet("font-size: 12pt; font-weight: bold;")
        header.addWidget(self.author_lbl)

        layout.addLayout(header)

        # ===== شريط علوي =====
        top = QHBoxLayout()
        top.addWidget(QLabel("مجلد العمل:"))
        self.dir_edit = QLineEdit(str(self.workspace_root))
        self.dir_edit.setLayoutDirection(Qt.LeftToRight)
        top.addWidget(self.dir_edit, 1)

        for text, handler in [
            ("اختيار مجلد", self._choose_dir),
            ("ملف جديد", lambda: self._new_tab("ملف_جديد.txt", "")),
            ("فتح", self._open_file),
            ("حفظ", self._save_current),
            ("حفظ باسم", self._save_as),
            ("مقارنة", self._show_diff),
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            top.addWidget(btn)

        top.addWidget(QLabel("الثيم:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(THEMES))
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        top.addWidget(self.theme_combo)

        layout.addLayout(top)

        # ===== المحرر + اللوحة الجانبية =====
        splitter = QSplitter(Qt.Horizontal)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self._close_tab)
        splitter.addWidget(self.tabs)

        side = QWidget()
        side_layout = QVBoxLayout(side)
        side_layout.addWidget(QLabel("مقارنة / أدوات"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["مقارنة Diff", "عرض المحتوى"])
        side_layout.addWidget(self.mode_combo)
        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("اكتب سؤالاً...")
        side_layout.addWidget(self.prompt_input)
        btn_run = QPushButton("تنفيذ")
        btn_run.clicked.connect(self._run_side_action)
        side_layout.addWidget(btn_run)
        self.side_output = QTextEdit()
        self.side_output.setReadOnly(True)
        side_layout.addWidget(self.side_output, 1)

        splitter.addWidget(side)
        splitter.setSizes([920, 380])
        layout.addWidget(splitter, 1)

        # شريط الحالة
        self.statusBar().showMessage("جاهز")

    # ---------- التبويبات ----------
    def _new_tab(self, name, content, path=None):
        editor = CodeEditor(path_getter=lambda: self._current_path_str())
        editor.setPlainText(content)
        editor.document().setModified(False)
        editor.setProperty("file_path", str(path) if path else "")
        idx = self.tabs.addTab(editor, name)
        self.tabs.setCurrentIndex(idx)

    def _current_editor(self):
        idx = self.tabs.currentIndex()
        w = self.tabs.widget(idx)
        return idx, w if isinstance(w, CodeEditor) else None

    def _current_path_str(self):
        _, editor = self._current_editor()
        if not editor:
            return ""
        return editor.property("file_path") or ""

    def _close_tab(self, idx):
        w = self.tabs.widget(idx)
        if isinstance(w, CodeEditor) and w.document().isModified():
            res = QMessageBox.question(
                self, "تعديلات غير محفوظة",
                "هل تريد إغلاق التبويب دون حفظ؟"
            )
            if res != QMessageBox.Yes:
                return
        if self.tabs.count() > 1:
            self.tabs.removeTab(idx)

    # ---------- الملفات ----------
    def _choose_dir(self):
        folder = QFileDialog.getExistingDirectory(
            self, "اختر مجلد العمل", self.dir_edit.text()
        )
        if folder:
            self.workspace_root = Path(folder)
            self.dir_edit.setText(folder)
            self._save_settings()

    def _open_file(self):
        path_str, _ = QFileDialog.getOpenFileName(
            self, "فتح ملف", self.dir_edit.text()
        )
        if not path_str:
            return
        path = Path(path_str)
        if is_large(path):
            ans = QMessageBox.warning(
                self, "ملف كبير",
                "حجم الملف يتجاوز 15 ميجابايت. هل تريد المتابعة؟",
                QMessageBox.Yes | QMessageBox.No,
            )
            if ans != QMessageBox.Yes:
                return
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            QMessageBox.critical(self, "خطأ", str(e))
            return
        self._new_tab(path.name, content, path)
        self.statusBar().showMessage(f"تم الفتح: {path}  |  {APP_TAGLINE}")

    def _save_current(self):
        idx, editor = self._current_editor()
        if not editor:
            return
        raw_name = self.tabs.tabText(idx).rstrip(" *")
        try:
            fname = safe_filename(raw_name)
        except ValueError as e:
            QMessageBox.critical(self, "اسم غير صالح", str(e))
            return
        root = Path(self.dir_edit.text().strip() or Path.home())
        target = Path(editor.property("file_path") or (root / fname))
        content = editor.toPlainText()
        backup = make_backup(target) if target.exists() else None
        try:
            atomic_write(target, content)
        except OSError as e:
            QMessageBox.critical(self, "تعذّر الحفظ", str(e))
            return
        editor.document().setModified(False)
        editor.setProperty("file_path", str(target))
        self.tabs.setTabText(idx, target.name)
        log_action(f"حفظ: {target}" + (f" | نسخة: {backup}" if backup else ""))
        editor.highlighter.rehighlight()
        self.statusBar().showMessage(f"تم الحفظ: {target}  |  {APP_TAGLINE}")

    def _save_as(self):
        _, editor = self._current_editor()
        if not editor:
            return
        path_str, _ = QFileDialog.getSaveFileName(
            self, "حفظ باسم", self.dir_edit.text(), "كل الملفات (*.*)"
        )
        if not path_str:
            return
        target = Path(path_str)
        editor.setProperty("file_path", str(target))
        idx = self.tabs.currentIndex()
        self.tabs.setTabText(idx, target.name)
        self._save_current()

    # ---------- المقارنة ----------
    def _show_diff(self):
        _, editor = self._current_editor()
        if not editor:
            return
        p = Path(editor.property("file_path") or "")
        old = p.read_text(encoding="utf-8", errors="replace").splitlines() if p.exists() else []
        new = editor.toPlainText().splitlines()
        diff = "\n".join(difflib.unified_diff(old, new, fromfile="القرص", tofile="المحرر", lineterm=""))
        self.mode_combo.setCurrentText("مقارنة Diff")
        self.side_output.setPlainText(diff or "لا توجد فروقات.")

    def _run_side_action(self):
        mode = self.mode_combo.currentText()
        if mode == "مقارنة Diff":
            self._show_diff()
        else:
            self.side_output.setPlainText(self.prompt_input.text())

    # ---------- الحفظ التلقائي ----------
    def _setup_autosave(self):
        self._autosave_timer = QTimer(self)
        self._autosave_timer.setInterval(60_000)
        self._autosave_timer.timeout.connect(self._autosave_modified)
        self._autosave_timer.start()

    def _autosave_modified(self):
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, CodeEditor) and w.document().isModified():
                p_str = w.property("file_path")
                if p_str:
                    try:
                        atomic_write(Path(p_str), w.toPlainText())
                        w.document().setModified(False)
                        self.statusBar().showMessage(f"حفظ تلقائي: {p_str}  |  {APP_TAGLINE}")
                    except OSError:
                        pass

    # ---------- الثيم ----------
    def _apply_theme(self):
        theme = THEMES.get(self._theme_name, THEMES["داكن"])
        self.dark = self._theme_name != "فاتح"
        app = QApplication.instance()
        if app:
            app.setStyleSheet(build_qss(theme))
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, CodeEditor):
                w.set_dark(self.dark)

    def _on_theme_changed(self, name):
        self._theme_name = name
        self._apply_theme()
        self._save_settings()

    # ---------- الإعدادات ----------
    def _load_settings(self):
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if folder := data.get("workspace_root"):
                self.workspace_root = Path(folder)
                self.dir_edit.setText(folder)
            if theme := data.get("theme"):
                self._theme_name = theme
                self.theme_combo.setCurrentText(theme)
        except (OSError, json.JSONDecodeError):
            pass

    def _save_settings(self):
        try:
            APP_DIR.mkdir(parents=True, exist_ok=True)
            SETTINGS_FILE.write_text(
                json.dumps(
                    {
                        "app": APP_NAME,
                        "version": APP_VERSION,
                        "author": APP_AUTHOR,
                        "workspace_root": self.dir_edit.text(),
                        "theme": self._theme_name,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass

    # ---------- الإغلاق ----------
    def closeEvent(self, event):
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, CodeEditor) and w.document().isModified():
                res = QMessageBox.question(
                    self, "خروج",
                    "توجد تعديلات غير محفوظة. هل تريد الخروج؟"
                )
                if res != QMessageBox.Yes:
                    event.ignore()
                    return
        self._save_settings()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
