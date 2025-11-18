import os

from PyQt5 import QtCore, QtWidgets
from PyQt5.QtCore import QUrl
from typing import Any, TYPE_CHECKING, cast

if TYPE_CHECKING:  # pragma: no cover - typing helper
    from PyQt5.QtWebEngineWidgets import QWebEngineSettings as WebSettingsBase
    from PyQt5.QtWebEngineWidgets import QWebEngineView as WebViewBase
else:
    WebSettingsBase = None
    WebViewBase = QtWidgets.QWidget  # type: ignore[assignment]

try:  # pragma: no cover - import guard for optional dependency
    from PyQt5.QtWebEngineWidgets import QWebEngineView as _RuntimeWebView
    from PyQt5.QtWebEngineWidgets import QWebEngineSettings as _RuntimeSettings
    IMPORT_ERROR = None
    WEBENGINE_AVAILABLE = True
    WebViewBase = _RuntimeWebView  # type: ignore[assignment]
    WebSettingsBase = _RuntimeSettings  # type: ignore[assignment]
except ImportError as exc:  # pragma: no cover - triggered when missing WebEngine
    IMPORT_ERROR = exc
    WEBENGINE_AVAILABLE = False

Qt = cast(Any, QtCore.Qt)
QWebEngineView = cast(Any, WebViewBase)
QWebEngineSettings = cast(Any, WebSettingsBase)


class PdfWebEngineView(QWebEngineView):
    """Minimal web view configured for PDF viewing."""

    def __init__(self, parent=None):
        super().__init__(parent)
        if QWebEngineSettings is not None:
            self.settings().setAttribute(QWebEngineSettings.PluginsEnabled, True)
            self.settings().setAttribute(QWebEngineSettings.PdfViewerEnabled, True)
        self.setContextMenuPolicy(Qt.NoContextMenu)


class PdfViewerWidget(QtWidgets.QWidget):
    """Simple PDF host that relies on Qt's built-in viewer controls."""

    def __init__(self, parent=None):
        super().__init__(parent)
        if not WEBENGINE_AVAILABLE:
            raise ImportError("PyQtWebEngine is required for PDF viewing") from IMPORT_ERROR

        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self._file_path = None

        self.view = PdfWebEngineView(self)
        self.title_label = QtWidgets.QLabel(" PDF Viewer")
        self.title_label.setStyleSheet(
            "color: #aee9d1; font-size: 18px; font-weight: 600; padding: 6px 8px;"
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        layout.addWidget(self.title_label)
        layout.addWidget(self.view, 1)

    def load_pdf(self, file_path):
        self._file_path = file_path
        base = os.path.basename(file_path) if file_path else ""
        self.title_label.setText(f" PDF Viewer — {base}")
        if file_path:
            self.view.setUrl(QUrl.fromLocalFile(file_path))
