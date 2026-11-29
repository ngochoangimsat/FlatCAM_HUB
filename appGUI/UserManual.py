"""Readable, searchable viewer for the bundled Markdown manual."""

from pathlib import Path

from PyQt6 import QtCore, QtGui, QtWidgets


class ManualBrowser(QtWidgets.QTextBrowser):
    def __init__(self, manual_path, parent=None):
        super().__init__(parent)
        self.manual_dir = Path(manual_path).parent
        self.setOpenExternalLinks(True)
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setSearchPaths([str(self.manual_dir)])
        self.document().setBaseUrl(QtCore.QUrl.fromLocalFile(str(self.manual_dir) + '/'))
        self.document().setDocumentMargin(32)
        font = QtGui.QFont('Segoe UI', 13)
        self.document().setDefaultFont(font)
        self.document().setDefaultStyleSheet(
            'p { margin-top: 8px; margin-bottom: 12px; }'
            'h1 { font-size: 22pt; margin-bottom: 24px; }'
            'h2 { font-size: 18pt; margin-top: 28px; margin-bottom: 14px; }'
            'h3 { font-size: 15pt; margin-top: 20px; margin-bottom: 10px; }'
            'h4 { font-size: 14pt; margin-top: 18px; }'
            'li { margin-bottom: 6px; }'
            'pre { font-family: Consolas; font-size: 11pt; }'
            'td, th { padding: 8px; }'
        )
        self._image_sizes = {}
        self._resize_timer = QtCore.QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.timeout.connect(self.fit_images)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._resize_timer.start(40)

    def fit_images(self):
        # QTextDocument does not implement CSS max-width for Markdown images.
        # Set both dimensions explicitly so screenshots retain their aspect ratio.
        available = max(80, min(960, self.viewport().width() - 72))
        block = self.document().begin()
        while block.isValid():
            iterator = block.begin()
            while not iterator.atEnd():
                fragment = iterator.fragment()
                if fragment.isValid() and fragment.charFormat().isImageFormat():
                    fmt = fragment.charFormat().toImageFormat()
                    name = fmt.name()
                    if name not in self._image_sizes:
                        image = QtGui.QImage(str(self.manual_dir / name))
                        self._image_sizes[name] = image.size()
                    size = self._image_sizes[name]
                    if size.width() > 0:
                        # Also cap tall screenshots to keep surrounding text in view.
                        ratio = min(1.0, available / size.width(), 520 / size.height())
                        width, height = size.width() * ratio, size.height() * ratio
                        if abs(fmt.width() - width) > 1 or abs(fmt.height() - height) > 1:
                            fmt.setWidth(width)
                            fmt.setHeight(height)
                            cursor = QtGui.QTextCursor(self.document())
                            cursor.setPosition(fragment.position())
                            cursor.setPosition(fragment.position() + fragment.length(),
                                               QtGui.QTextCursor.MoveMode.KeepAnchor)
                            cursor.setCharFormat(fmt)
                iterator += 1
            block = block.next()


class UserManualDialog(QtWidgets.QDialog):
    def __init__(self, manual_path, manual_text, translate, parent=None):
        super().__init__(parent)
        self.setWindowTitle(translate('User Manual'))
        self.resize(1240, 860)
        self.setMinimumSize(720, 480)
        self.setWindowFlag(QtCore.Qt.WindowType.WindowMaximizeButtonHint, True)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 12)
        layout.setSpacing(14)

        header = QtWidgets.QHBoxLayout()
        title = QtWidgets.QLabel('FlatCAM · ' + translate('User Manual'))
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header.addWidget(title)
        header.addStretch()
        for label, tooltip, step in [('A−', 'Zoom Out', -1), ('A+', 'Zoom In', 1)]:
            button = QtWidgets.QPushButton(label)
            button.setAutoDefault(False)
            button.setToolTip(translate(tooltip))
            button.setFixedWidth(48)
            button.clicked.connect(lambda checked=False, delta=step: self.change_font(delta))
            header.addWidget(button)
        layout.addLayout(header)

        splitter = QtWidgets.QSplitter()
        self.contents = QtWidgets.QTreeWidget()
        self.contents.setHeaderLabel(translate('Table of contents'))
        self.contents.setMinimumWidth(210)
        self.contents.setWordWrap(True)
        self.contents.setIndentation(12)
        self.contents.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.contents.setStyleSheet('QTreeWidget::item { padding: 7px 4px; }')
        self.contents.setFont(QtGui.QFont('Segoe UI', 11))
        splitter.addWidget(self.contents)

        reader = QtWidgets.QWidget()
        reader_layout = QtWidgets.QVBoxLayout(reader)
        reader_layout.setContentsMargins(0, 0, 0, 0)
        search_row = QtWidgets.QHBoxLayout()
        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText(translate('Search'))
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumHeight(34)
        search_row.addWidget(self.search)
        for label, backwards in [('↑', True), ('↓', False)]:
            button = QtWidgets.QPushButton(label)
            button.setAutoDefault(False)
            button.setFixedWidth(40)
            button.setAccessibleName(translate('Previous match' if backwards else 'Next match'))
            button.clicked.connect(lambda checked=False, back=backwards: self.find_text(back))
            search_row.addWidget(button)
        reader_layout.addLayout(search_row)
        self.browser = ManualBrowser(manual_path)
        self.browser.setMarkdown(manual_text)
        reader_layout.addWidget(self.browser)
        splitter.addWidget(reader)
        splitter.setSizes([280, 900])
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter, 1)

        footer = QtWidgets.QHBoxLayout()
        self.status = QtWidgets.QLabel()
        footer.addWidget(self.status)
        footer.addStretch()
        close = QtWidgets.QPushButton(translate('Close'))
        close.setAutoDefault(False)
        close.clicked.connect(self.close)
        footer.addWidget(close)
        layout.addLayout(footer)
        self.translate = translate
        self.font_size = 13
        self.search.returnPressed.connect(self.find_text)
        self.search.textChanged.connect(lambda: self.status.clear())
        self.contents.currentItemChanged.connect(self.go_to_heading)
        shortcut = QtGui.QShortcut(QtGui.QKeySequence.StandardKey.Find, self)
        shortcut.activated.connect(self.focus_search)
        self._find_shortcut = shortcut
        self.build_contents()
        QtCore.QTimer.singleShot(0, self.browser.fit_images)

    def build_contents(self):
        block = self.browser.document().begin()
        chapter = None
        while block.isValid():
            level = block.blockFormat().headingLevel()
            if level in (2, 3):
                item = QtWidgets.QTreeWidgetItem([block.text()])
                item.setToolTip(0, block.text())
                item.setData(0, QtCore.Qt.ItemDataRole.UserRole, block.position())
                if level == 3 and chapter is not None:
                    chapter.addChild(item)
                else:
                    self.contents.addTopLevelItem(item)
                    chapter = item
            block = block.next()

    def go_to_heading(self, item, previous=None):
        if item is None:
            return
        cursor = self.browser.textCursor()
        cursor.setPosition(item.data(0, QtCore.Qt.ItemDataRole.UserRole))
        self.browser.setTextCursor(cursor)
        self.browser.ensureCursorVisible()

    def change_font(self, delta):
        target = max(11, min(22, self.font_size + delta))
        self.browser.zoomIn(target - self.font_size)
        self.font_size = target
        self.browser.fit_images()

    def focus_search(self):
        self.search.setFocus()
        self.search.selectAll()

    def find_text(self, backwards=False):
        query = self.search.text().strip()
        if not query:
            return
        flags = QtGui.QTextDocument.FindFlag.FindBackward if backwards else QtGui.QTextDocument.FindFlag(0)
        found = self.browser.find(query, flags)
        if not found:
            cursor = self.browser.textCursor()
            cursor.movePosition(QtGui.QTextCursor.MoveOperation.End if backwards
                                else QtGui.QTextCursor.MoveOperation.Start)
            self.browser.setTextCursor(cursor)
            found = self.browser.find(query, flags)
        self.status.setText('' if found else self.translate('No matches found.'))
