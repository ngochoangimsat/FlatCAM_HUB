# ##########################################################
# FlatCAM: 2D Post-processing for Manufacturing            #
# File Author: Marius Adrian Stanciu (c)                   #
# Date: 3/10/2019                                          #
# MIT Licence                                              #
# ##########################################################

import os
import sys
import logging
import ast
from pathlib import Path

from PyQt6 import QtWidgets, QtGui
from PyQt6.QtCore import QSettings

import gettext

log = logging.getLogger('base')

# import builtins
#
# if '_' not in builtins.__dict__:
#     _ = gettext.gettext

# ISO639-1 codes from here: https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes
languages_dict = {
    'zh': 'Chinese',
    'de': 'German',
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'it': 'Italian',
    'pt_BR': 'Brazilian Portuguese',
    'ro': 'Romanian',
    'ru': 'Russian',
    'tr': 'Turkish',
    'vi': 'Vietnamese',
}

translations = {}

# Many FlatCAM modules call ``apply_language()`` while they are imported.
# Keep the loaded gettext objects so the catalog is parsed only once per
# language instead of once per module.
_translation_cache = {}
_active_language = None

languages_path_search = ''

# The Vietnamese catalog was initially generated automatically.  Keep the
# most visible UI labels and CAM terms here so that a future catalog refresh
# cannot reintroduce literal or machine-translated wording in the interface.
VI_OVERRIDES = {
    'File': 'Tệp',
    'Edit': 'Chỉnh sửa',
    'Options': 'Tùy chọn',
    'View': 'Xem',
    'Objects': 'Đối tượng',
    'Tool': 'Công cụ',
    'Help': 'Trợ giúp',
    'Language': 'Ngôn ngữ',
    'Open Project': 'Mở dự án',
    'Open Gerber': 'Mở Gerber',
    'Open Excellon': 'Mở Excellon',
    'Save project': 'Lưu dự án',
    'Toggle Units': 'Chuyển đổi đơn vị',
    'New Project': 'Dự án mới',
    'Zoom Fit': 'Vừa khung nhìn',
    'Zoom In': 'Phóng to',
    'Zoom Out': 'Thu nhỏ',
    'Redraw All': 'Vẽ lại tất cả',
    'Script': 'Tập lệnh',
    'Scripting': 'Lập trình bằng tập lệnh',
    'New Script': 'Tập lệnh mới',
    'Script Editor': 'Trình soạn thảo tập lệnh',
    'Document': 'Tài liệu',
    'Document Object': 'Đối tượng tài liệu',
    'Document Editor': 'Trình soạn thảo tài liệu',
    'Preferences': 'Tùy chọn',
    'General': 'Chung',
    'Languages': 'Ngôn ngữ',
    'Apply Language': 'Áp dụng ngôn ngữ',
    'Open ...': 'Mở ...',
    'Opening ...': 'Đang mở ...',
    'Plotting': 'Đang vẽ',
    'Failed to open file': 'Không thể mở tệp',
    'Failed to parse file': 'Không thể phân tích tệp',
    'No geometry found in file': 'Không tìm thấy hình học trong tệp',
    'Gerber processing. Parsing': 'Đang phân tích cú pháp Gerber',
    'CNC-JOB': 'Tác vụ CNC',
    'CNC Job': 'Tác vụ CNC',
    'TOOLS': 'DAO',
    'Tool name.': 'Tên dao.',
    'Tool Name': 'Tên dao',
    'Tool Description': 'Mô tả dao',
    'Tool diameter': 'Đường kính dao',
    'Tool Diameter': 'Đường kính dao',
    'Tool Type': 'Loại dao',
    'Tool Offset': 'Độ lệch dao',
    'Diameter of the cutting tool.': 'Đường kính dao cắt.',
    'Feedrate': 'Tốc độ tiến dao',
    'Spindle Speed': 'Tốc độ trục chính',
    'Paint Parameters': 'Thông số tô đồng',
    'Isolation Parameters': 'Thông số cách ly mạch',
    'Drilling Parameters': 'Thông số khoan',
    'Isolation': 'Cách ly mạch',
    'Drilling': 'Khoan',
    'Drill slots': 'Khoan rãnh',
    'Last drill': 'Lỗ khoan cuối',
    'Drills': 'Lỗ khoan',
    'Copper Thieving': 'Cân bằng đồng',
    'SolderPaste': 'Kem hàn',
    'Paint': 'Tô đồng',
    'Paint Tool': 'Dao tô đồng',
    'Tools': 'Dao',
    'Transform Tool': 'Công cụ biến đổi',
    'Tools Database': 'Cơ sở dữ liệu dao',
    'Create Paint geometry ...': 'Tạo hình học tô đồng ...',
    'Painting with tool diameter = ': 'Tô đồng bằng dao có đường kính = ',
    'Could not do Paint. Overlap value has to be less than 100%%.':
        'Không thể tô đồng. Giá trị chồng lấn phải nhỏ hơn 100%%.',
    'Could not do Paint. Try a different combination of parameters. Or a different method of Paint':
        'Không thể tô đồng. Hãy thử tổ hợp thông số khác hoặc phương pháp tô đồng khác.',
    'Bounding box': 'Hộp bao',
    'Bounding box margin.': 'Lề hộp bao.',
    'Non-Copper Clearing Tool': 'Dao dọn vùng không đồng',
    'Open file': 'Mở tệp',
    'Recent files': 'Tệp gần đây',
    'Open Script': 'Mở tập lệnh',
    'Open Example': 'Mở ví dụ',
    'The selected object is not suitable for copper clearing.':
        'Đối tượng đã chọn không phù hợp để dọn vùng đồng.',
    'There is no copper clearing tool in the selection and at least one is needed.':
        'Danh sách chọn chưa có dao dọn đồng; cần ít nhất một dao.',
    'Add Entry': 'Thêm mục',
    'Remove Entry': 'Xóa mục',
    'Import List': 'Nhập danh sách',
    'The user requested a graceful exit of the current task.':
        'Người dùng yêu cầu kết thúc an toàn tác vụ hiện tại.',
    'Click on next Point or click right mouse button to complete ...':
        'Bấm vào điểm tiếp theo hoặc bấm chuột phải để hoàn tất ...',
    'Exclusion areas added. Checking overlap with the object geometry ...':
        'Đã thêm vùng tránh. Đang kiểm tra vùng tránh có chồng lấn với hình học của đối tượng hay không ...',
    'Generate the CNC Job object.': 'Tạo tác vụ CNC.',
    'With Exclusion areas.': 'Có vùng tránh.',
    'Cancelled. Area exclusion drawing was interrupted.':
        'Đã hủy. Việc vẽ vùng tránh bị gián đoạn.',
    'All exclusion zones deleted.': 'Đã xóa tất cả vùng tránh.',
    'Selected exclusion zones deleted.': 'Đã xóa các vùng tránh được chọn.',
    'Click on the Slot Circular Array Start position':
        'Bấm vào vị trí bắt đầu của mảng lỗ rãnh tròn',
    'Click on the circular array Center position':
        'Bấm vào tâm của mảng tròn',
    'Click on Center point to complete ...':
        'Bấm vào tâm để hoàn tất ...',
    'Click on opposite corner to complete ...':
        'Bấm vào góc đối diện để hoàn tất ...',
    'Click on destination point ...':
        'Bấm vào điểm đích ...',
    'Clear GUI Settings': 'Xóa thiết lập giao diện',
    'Abort current task (gracefully)': 'Hủy tác vụ hiện tại',
    'Error when mouse left click.': 'Lỗi khi bấm chuột trái.',
    'Refresh Plots': 'Làm mới bản vẽ',
    'Alignment Drills': 'Lỗ khoan căn chỉnh',
    'Excellon object with alignment drills created...':
        'Đã tạo đối tượng Excellon với các lỗ khoan căn chỉnh ...',
    'Margin parameter too big. Tool is not used':
        'Thông số lề quá lớn. Dao không được sử dụng.',
    'No value or wrong format in Drill Dia entry. Add it and retry.':
        'Giá trị đường kính khoan bị thiếu hoặc sai định dạng. Hãy nhập lại rồi thử lại.',
    'Failed. The new object geometry is the same as the one in the source object geometry...':
        'Thất bại. Hình học của đối tượng mới trùng với hình học của đối tượng nguồn ...',
    'The object is used by another application.':
        'Đối tượng đang được ứng dụng khác sử dụng.',
    'Tool name.\nThis is not used in the app, it\'s function\nis to serve as a note for the user.':
        'Tên dao.\nThông tin này không được ứng dụng sử dụng;\nnó chỉ là ghi chú cho người dùng.',
    'Custom Offset.\nA value to be used as offset from the current path.':
        'Độ lệch tùy chỉnh.\nGiá trị độ lệch tính từ đường chạy dao hiện tại.',
    'DPP. Depth per Pass.\nThe value used to cut into material on each pass.':
        'DPP. Chiều sâu mỗi lượt.\nChiều sâu cắt vào vật liệu trong mỗi lượt chạy dao.',
    'Dwell.\nCheck this if a delay is needed to allow\nthe spindle motor to reach its set speed.':
        'Dừng trục chính.\nChọn mục này nếu cần chờ động cơ trục chính đạt tốc độ đã đặt.',
    'Dwell Time.\nA delay used to allow the motor spindle reach its set speed.':
        'Thời gian dừng.\nKhoảng thời gian chờ động cơ trục chính đạt tốc độ đã đặt.',
    'The application will restart.': 'Ứng dụng sẽ khởi động lại.',
}


class PoFileTranslations(gettext.NullTranslations):
    """Small gettext PO loader used for the bundled Vietnamese catalog.

    The Windows Python distribution used by this project does not include
    ``msgfmt``.  Loading the text catalog directly keeps the translation
    usable from a source checkout and avoids requiring an external build
    tool just to switch languages.
    """

    def __init__(self, filename):
        super().__init__()
        self._catalog = {}
        self._load_po(filename)

    def _load_po(self, filename):
        msgid = None
        msgstr = None
        active = None

        def finish_entry():
            if msgid is not None and msgid != '' and msgstr:
                self._catalog[msgid] = msgstr

        with open(filename, 'r', encoding='utf-8') as po_file:
            for raw_line in po_file:
                line = raw_line.strip()
                if not line:
                    finish_entry()
                    msgid = None
                    msgstr = None
                    active = None
                    continue
                if line.startswith('#'):
                    continue
                if line.startswith('msgid '):
                    if msgid is not None:
                        finish_entry()
                    msgid = ast.literal_eval(line[6:])
                    msgstr = ''
                    active = 'msgid'
                elif line.startswith('msgstr '):
                    msgstr = ast.literal_eval(line[7:])
                    active = 'msgstr'
                elif line.startswith('"') and active:
                    value = ast.literal_eval(line)
                    if active == 'msgid':
                        msgid += value
                    else:
                        msgstr += value

        finish_entry()

    def gettext(self, message):
        if message in VI_OVERRIDES:
            return VI_OVERRIDES[message]
        return self._catalog.get(message, message)

    def ngettext(self, singular, plural, n):
        message = singular if n == 1 else plural
        if message in VI_OVERRIDES:
            return VI_OVERRIDES[message]
        return self._catalog.get(message, message)


def load_languages():
    available_translations = []
    languages_path_search = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'locale')

    try:
        available_translations = next(os.walk(languages_path_search))[1]
    except StopIteration:
        if not available_translations:
            languages_path_search = os.path.join(str(Path(__file__).parents[1]), 'locale')
            try:
                available_translations = next(os.walk(languages_path_search))[1]
            except StopIteration:
                pass

    for lang in available_translations:
        try:
            if lang in languages_dict.keys():
                translations[lang] = languages_dict[lang]
        except KeyError as e:
            log.debug("FlatCAMTranslations.load_languages() --> %s" % str(e))
    return translations


def languages_dir():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'locale')


def languages_dir_cx_freeze():
    return os.path.join(Path(__file__).parents[1], 'locale')


def on_language_apply_click(app, restart=False):
    """
    Using instructions from here:
    https://inventwithpython.com/blog/2014/12/20/translate-your-python-3-program-with-the-gettext-module/

    :return:
    """
    name = app.ui.general_defaults_form.general_app_group.language_cb.currentText()

    theme_settings = QSettings("Open Source", "FlatCAM")
    if theme_settings.contains("theme"):
        theme = theme_settings.value('theme', type=str)
    else:
        theme = 'white'

    if theme == 'white':
        resource_loc = 'assets/resources'
    else:
        resource_loc = 'assets/resources'

    # do nothing if trying to apply the language that is the current language (already applied).
    settings = QSettings("Open Source", "FlatCAM")
    if settings.contains("language"):
        current_language = settings.value('language', type=str)
        if current_language == name:
            return

    if restart:
        msgbox = QtWidgets.QMessageBox()
        msgbox.setText(_("The application will restart."))
        msgbox.setInformativeText('%s %s?' %
                                  (_("Are you sure do you want to change the current language to"), name.capitalize()))
        msgbox.setWindowTitle('%s ...' % _("Apply Language"))
        msgbox.setWindowIcon(QtGui.QIcon(resource_loc + '/language32.png'))
        msgbox.setIcon(QtWidgets.QMessageBox.Question)

        bt_yes = msgbox.addButton(_("Yes"), QtWidgets.QMessageBox.YesRole)
        bt_no = msgbox.addButton(_("No"), QtWidgets.QMessageBox.NoRole)

        msgbox.setDefaultButton(bt_yes)
        msgbox.exec()
        response = msgbox.clickedButton()

        if response == bt_no:
            return
        else:
            settings = QSettings("Open Source", "FlatCAM")
            saved_language = name
            settings.setValue('language', saved_language)
            # This will write the setting to the platform specific storage.
            del settings

            restart_program(app=app)


def apply_language(domain, lang=None):
    global _active_language
    lang_code = ''

    if lang is None:
        settings = QSettings("Open Source", "FlatCAM")
        if settings.contains("language"):
            name = settings.value('language')
        else:
            name = 'English'
            # in case the 'language' parameter is not in QSettings add it to QSettings and it's value is
            # the default language, English
            settings.setValue('language', 'English')

            # This will write the setting to the platform specific storage.
            del settings
    else:
        name = str(lang)

    for lang_code, lang_usable in load_languages().items():
        if lang_usable == name:
            # break and then use the current key as language
            break

    if lang_code == '':
        return "no language"
    else:
        cached_language = _translation_cache.get((domain, lang_code))
        if cached_language is not None:
            if _active_language != (domain, lang_code):
                cached_language.install()
                _active_language = (domain, lang_code)
            return name

        try:
            if lang_code == 'vi':
                po_file = os.path.join(languages_dir(), 'vi', 'LC_MESSAGES', '%s.po' % domain)
                current_lang = PoFileTranslations(po_file)
            else:
                current_lang = gettext.translation(str(domain), localedir=languages_dir(), languages=[lang_code])
            _translation_cache[(domain, lang_code)] = current_lang
            current_lang.install()
            _active_language = (domain, lang_code)
        except Exception as e:
            log.debug("FlatCAMTranslation.apply_language() --> %s. Perhaps is Cx_freeze-ed?" % str(e))
            try:
                if lang_code == 'vi':
                    po_file = os.path.join(languages_dir_cx_freeze(), 'vi', 'LC_MESSAGES', '%s.po' % domain)
                    current_lang = PoFileTranslations(po_file)
                else:
                    current_lang = gettext.translation(str(domain),
                                                       localedir=languages_dir_cx_freeze(),
                                                       languages=[lang_code])
                _translation_cache[(domain, lang_code)] = current_lang
                current_lang.install()
                _active_language = (domain, lang_code)
            except Exception as e:
                log.debug("FlatCAMTranslation.apply_language() --> %s" % str(e))

        return name


def restart_program(app, ask=None):
    """Restarts the current program.
    Note: this function does not return. Any cleanup action (like
    saving data) must be done before calling this function.
    """
    log.debug("FlatCAMTranslation.restart_program()")

    theme_settings = QSettings("Open Source", "FlatCAM")
    if theme_settings.contains("theme"):
        theme = theme_settings.value('theme', type=str)
    else:
        theme = 'white'

    if theme == 'white':
        resource_loc = 'assets/resources'
    else:
        resource_loc = 'assets/resources'

    # try to quit the Socket opened by ArgsThread class
    try:
        app.new_launch.stop.emit()
        # app.new_launch.thread_exit = True
        # app.new_launch.listener.close()
    except Exception as err:
        log.debug("FlatCAMTranslation.restart_program() --> %s" % str(err))

    # try to quit the QThread that run ArgsThread class
    try:
        app.listen_th.quit()
    except Exception as err:
        log.debug("FlatCAMTranslation.restart_program() --> %s" % str(err))

    if app.should_we_save and app.collection.get_list() or ask is True:
        msgbox = QtWidgets.QMessageBox()
        msgbox.setText(_("There are files/objects modified in FlatCAM. "
                         "\n"
                         "Do you want to Save the project?"))
        msgbox.setWindowTitle(_("Save changes"))
        msgbox.setWindowIcon(QtGui.QIcon(resource_loc + '/save_as.png'))
        msgbox.setIcon(QtWidgets.QMessageBox.Question)

        bt_yes = msgbox.addButton(_('Yes'), QtWidgets.QMessageBox.YesRole)
        bt_no = msgbox.addButton(_('No'), QtWidgets.QMessageBox.NoRole)

        msgbox.setDefaultButton(bt_yes)
        msgbox.exec()
        response = msgbox.clickedButton()

        if response == bt_yes:
            app.f_handlers.on_file_saveprojectas(use_thread=True, quit_action=True)

    app.preferencesUiManager.save_defaults()
    python = sys.executable
    os.execl(python, python, *sys.argv)
