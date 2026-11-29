"""Small PyQt5-style enum compatibility layer for the Qt6 port.

Qt6 moved most values from Qt's flat namespace into scoped enum classes.
FlatCAM uses the Qt5 spelling extensively, so this adapter resolves a value
from the Qt6 enum that owns it without changing application logic.
"""

from PyQt6 import QtGui as _QtGui
from PyQt6 import QtWidgets as _QtWidgets
from PyQt6 import QtCore as _QtCore
from PyQt6.QtCore import Qt as _Qt


class _QtCompat:
    def __getattr__(self, name):
        value = getattr(_Qt, name, None)
        if value is not None:
            return value

        for enum_name in dir(_Qt):
            enum_type = getattr(_Qt, enum_name, None)
            if not isinstance(enum_type, type):
                continue
            value = getattr(enum_type, name, None)
            if value is not None:
                return value

        raise AttributeError("Qt6 enum value not found: {}".format(name))


Qt = _QtCompat()
# Make both ``from QtCore import Qt`` and ``QtCore.Qt.X`` use the same adapter.
_QtCore.Qt = Qt


def _flatten_enum(owner, enum_name):
    """Expose Qt5-style enum members on a Qt6 class."""
    enum_type = getattr(owner, enum_name, None)
    if enum_type is None:
        return
    for name in dir(enum_type):
        if name.startswith('_') or hasattr(owner, name):
            continue
        try:
            setattr(owner, name, getattr(enum_type, name))
        except (AttributeError, TypeError):
            # Some Qt helper types expose instance-only attributes and are
            # not enums despite being nested in a Qt class.
            continue


# Qt6 moved these classes/enums while FlatCAM still uses the Qt5 spelling.
_QtWidgets.QAction = _QtGui.QAction
_QtWidgets.QActionGroup = _QtGui.QActionGroup
for _owner, _enum in (
        (_QtWidgets.QHeaderView, 'ResizeMode'),
        (_QtWidgets.QAbstractItemView, 'SelectionMode'),
        (_QtWidgets.QAbstractItemView, 'SelectionBehavior'),
        (_QtWidgets.QAbstractItemView, 'DragDropMode'),
        (_QtWidgets.QAbstractItemView, 'DropIndicatorPosition'),
        (_QtWidgets.QDialog, 'DialogCode'),
        (_QtWidgets.QMessageBox, 'ButtonRole')):
    _flatten_enum(_owner, _enum)

for _owner in (_QtWidgets.QTreeView, _QtWidgets.QTableView,
               _QtWidgets.QListView):
    _flatten_enum(_owner, 'EditTrigger')
    _owner.NoEditTriggers = _QtWidgets.QAbstractItemView.EditTrigger(0)

# Cover the remaining Qt5-style class members used by the older UI code.
for _module in (_QtCore, _QtWidgets, _QtGui):
    for _class_name in dir(_module):
        _owner = getattr(_module, _class_name, None)
        if not isinstance(_owner, type):
            continue
        for _enum_name in dir(_owner):
            _enum_type = getattr(_owner, _enum_name, None)
            if isinstance(_enum_type, type):
                _flatten_enum(_owner, _enum_name)

for _name in ('LowestPriority', 'LowPriority', 'NormalPriority', 'HighPriority'):
    setattr(_QtCore.QThread, _name, getattr(_QtCore.QThread.Priority, _name))

# QPalette renamed several Qt5 roles in Qt6 instead of merely moving them
# into a scoped enum.  Keep the old names available for the remaining
# dialogs that still use the Qt5 spelling.
if hasattr(_QtGui, 'QPalette'):
    for _role in _QtGui.QPalette.ColorRole:
        setattr(_QtGui.QPalette, _role.name, _role)
    for _group in _QtGui.QPalette.ColorGroup:
        setattr(_QtGui.QPalette, _group.name, _group)
    _QtGui.QPalette.Background = _QtGui.QPalette.ColorRole.Window
    _QtGui.QPalette.Foreground = _QtGui.QPalette.ColorRole.WindowText


class _QAppProxy:
    def __getattr__(self, name):
        inst = _QtWidgets.QApplication.instance()
        if inst is None:
            raise AttributeError("No QApplication instance found (attribute: %s)" % name)
        return getattr(inst, name)

    def __bool__(self):
        return _QtWidgets.QApplication.instance() is not None


_QtWidgets.qApp = _QAppProxy()
_QtCore.qApp = _QtWidgets.qApp

