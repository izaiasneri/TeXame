import sys
import re
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import Qt, QUrl, QThread, QFileSystemWatcher, QSize, QRectF, Signal, QTimer
from compilador import compile_pdf
from PySide6.QtGui import QDesktopServices, QIcon, QPixmap, QPainter
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame,
    QPushButton, QSpinBox, QCheckBox, QRadioButton, QScrollArea, QMessageBox, QDialog, QGridLayout, QProgressBar,
)
from gerador import ROOT, BANK, OUT, TOPICS, catalog, generate, validate

STYLE = """
QWidget {font:14px 'Segoe UI';color:#162541}
#preview {background:#162541}
#preview QLabel {color:white}
#preview #muted {color:#c2cee3}
#preview #accent {color:#ffac68}
#preview #writtenColumn {background:#233f68;color:#aed4ff}
#preview #objectiveColumn {background:#194940;color:#93f1cd}
#preview #rule {background:#40506b}
#preview QPushButton {color:white;padding:10px 22px;border:1px solid transparent}
#preview QPushButton:focus {border-color:white}
#preview #cancel {background:#bf3543}
#preview #cancel:hover {background:#a32432}
#preview #start {background:#147451}
#preview #start:hover {background:#0c5d40}
#preview QProgressBar {background:#344764;border:none;border-radius:6px}
#preview QProgressBar::chunk {background:#48d49b;border-radius:6px}
#window {background:#eff3f9}
#card,#list,QScrollArea {background:white;border:0;border-radius:16px}
#side {background:#162541;border-radius:16px}
#side QLabel {color:white}
#side #muted {color:#c2cee3}
#side #accent {color:#ffac68}
#heading {font:bold 22px 'Segoe UI'}
#accent {font:bold 12px 'Segoe UI';color:#a64707}
#muted {font-size:13px;color:#586d87}
#bold {font-weight:600}
QPushButton {padding:9px 13px;border:1px solid #dce4ef;border-radius:8px;background:white}
QPushButton {font-weight:600}
QPushButton:hover,QPushButton:focus {border-color:#ee812f;color:#a64707}
QSpinBox {border:0;background:transparent;font-weight:600}
QSpinBox::up-button,QSpinBox::down-button {width:0;height:0;border:none}
QSpinBox:focus {border-bottom:2px solid #ee812f}
#step {padding:0;font-size:18px}
#side QSpinBox {color:white}
#side QPushButton,#side QRadioButton {background:#233554;color:white;border:1px solid #40506b;border-radius:8px}
#side QRadioButton {padding:6px 10px 25px;font-weight:600;spacing:0}
#side #caption {font:12px 'Segoe UI';color:#d6e1f2;background:transparent}
#footer {border-top:1px solid #c7d3e3;padding-top:7px;color:#455b76;font-size:13px}
QRadioButton::indicator {width:0;height:0}
#side QRadioButton:checked {background:#3b3640;border-color:#ee812f;color:#ffad68}
#side QRadioButton:hover,#side QRadioButton:focus,#side QPushButton:hover {border-color:#ffac68}
#side #generate {background:#ff963f;color:black;font:bold 16px 'Segoe UI';padding:13px;border:none}
#side #generate:hover {background:#ffac68}
#side #generate:disabled {background:#ff963f;color:black}
#side #close, #bank, #refresh {color:white;border:none;padding:10px 13px}
#side #clear {background:#ffda55;color:#162541;font-weight:700;border:none;padding:9px 13px}
#side #clear:hover {background:#ffe486}
#side #clear:disabled {background:#c8b87e}
#side #close {background:#bf3543;font-weight:700}
#side #close:hover {background:#a32432}
#bank {background:#147451}
#bank:hover {background:#0c5d40}
#refresh {background:#2066bc}
#refresh:hover {background:#164f98}
#topic:disabled {background:#f9fafc}
#topic QCheckBox:disabled, #topic QLabel:disabled, #topic QSpinBox:disabled,
#topic #step:disabled {color:#a8b2c2}
#topic #step:disabled {background:#f4f6fa;border-color:#e9edf3}
#proofs {background:#edf3fb;color:#365477;padding:8px 12px;border-radius:8px;font-weight:600}
#topic {border-bottom:1px solid #e6ebf3}
#topic:hover {background:#f6f8fc}
#topic[selected="true"] {background:#fff1e3;border:1px solid #f3dfcf;border-radius:8px}
QCheckBox {spacing:10px;font-weight:600}
QCheckBox:checked,#topic[selected="true"] QSpinBox {color:#a64707}
#writtenColumn, #objectiveColumn {border-radius:7px;font-weight:600;min-height:30px}
#writtenColumn {background:#deedff;color:#1556a2}
#objectiveColumn {background:#d5f4e8;color:#096a4c}
#topic #writtenColumn QSpinBox, #topic #writtenColumn #step:enabled {color:#1556a2}
#topic #objectiveColumn QSpinBox, #topic #objectiveColumn #step:enabled {color:#096a4c}
#writtenColumn #step:enabled {background:#c7e0ff;border-color:#b4d2f5}
#objectiveColumn #step:enabled {background:#b6ecd8;border-color:#a2ddc8}
#topic #writtenColumn #step:hover, #topic #objectiveColumn #step:hover {border-color:#59718a}
#writtenColumn:disabled {background:#eef5fd}
#objectiveColumn:disabled {background:#eaf8f2}
#topic #writtenColumn QSpinBox:disabled, #topic #objectiveColumn QSpinBox:disabled {color:#8b9eaf}
#divider {background:#93a6bf}
QCheckBox::indicator {width:18px;height:18px}
QScrollBar:vertical {background:white;width:7px}
QScrollBar::handle:vertical {background:#8596af;border-radius:3px;min-height:28px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
"""


ICONS = {
    "help": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 5 2.24C12.5 12.4 12 12.7 12 14 M12 17h.01",
    "cancel": "M5 5l14 14 M19 5L5 19",
    "eraser": "M3 14L14 3a2 2 0 0 1 3 0l4 4a2 2 0 0 1 0 3L11 20H7l-4-4a2 2 0 0 1 0-2z M8 9l8 8 M10 20h12",
    "folder": "M2 19V5a1 1 0 0 1 1-1h6l3 3h9a1 1 0 0 1 1 1v3H6L2 20h17l3-9",
    "refresh": "M21 4v6h-6 M21 10a9 9 0 0 0-16-4 M3 20v-6h6 M3 14a9 9 0 0 0 16 4",
    "power": "M12 2v10 M6 5a9 9 0 1 0 12 0",
    "document": "M14 2H5v20h14V7l-5-5v5h5 M8 12h8 M8 16h5",
    "pen": "M4 16L17 3l4 4L8 20l-5 1z M14 6l4 4",
    "list": "M3 5l2 2 3-4 M11 5h10 M3 12l2 2 3-4 M11 12h10 M3 19l2 2 3-4 M11 19h10",
    "mix": "M12 2L2 7l10 5 10-5z M2 12l10 5 10-5 M2 17l10 5 10-5",
}


def set_icon(button, name, color="white"):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
           f'<path d="{ICONS[name]}" fill="none" stroke="{color}" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    pix = QPixmap(54, 36)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(svg.encode()).render(painter, QRectF(0, 0, 36, 36))
    painter.end()
    pix.setDevicePixelRatio(2)
    icon = QIcon(pix)
    icon.addPixmap(pix, QIcon.Disabled)
    button.setIcon(icon)
    button.setIconSize(QSize(27, 18))


class FormatButton(QRadioButton):
    def __init__(self, title, description):
        super().__init__(title)
        self.setAccessibleDescription(description)
        self.caption = QLabel(description, self)
        self.caption.setObjectName("caption")
        self.caption.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setFixedHeight(55)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.caption.setGeometry(42, 27, self.width() - 48, 20)

    def hitButton(self, pos):
        return self.rect().contains(pos)


def divider():
    line = QFrame()
    line.setObjectName("divider")
    line.setFixedWidth(1)
    line.setMinimumHeight(30)
    return line


def step(spin, name):
    control = QFrame()
    line = QHBoxLayout(control)
    line.setContentsMargins(0, 0, 0, 0)
    line.setSpacing(0)
    spin.setButtonSymbols(QSpinBox.NoButtons)
    spin.setAlignment(Qt.AlignCenter)
    spin.setFixedSize(36, 30)
    spin.lineEdit().setFixedWidth(36)
    spin.setAccessibleName(name)
    spin.setKeyboardTracking(False)
    for symbol, action, verb in (("−", spin.stepDown, "Diminuir"), ("+", spin.stepUp, "Aumentar")):
        button = QPushButton(symbol)
        button.setAccessibleName(f"{verb} {name}")
        button.setFixedSize(30, 30)
        button.setObjectName("step")
        button.clicked.connect(action)
        line.addWidget(button)
    spin.plus_button = button
    line.insertWidget(1, spin)
    control.setFixedWidth(96)
    return control


def column(text, width):
    w = label(text)
    w.setFixedWidth(width)
    w.setAlignment(Qt.AlignCenter)
    return w


def label(text, style="muted"):
    w = QLabel(text)
    w.setObjectName(style)
    return w


def row(layout, *items):
    line = QHBoxLayout()
    for item in items:
        if item is None:
            line.addStretch()
        else:
            line.addWidget(item)
    layout.addLayout(line)
    return line


def card(layout, stretch=0):
    frame = QFrame()
    frame.setObjectName("card")
    layout.addWidget(frame, stretch)
    box = QVBoxLayout(frame)
    box.setContentsMargins(22, 20, 22, 20)
    box.setSpacing(11)
    return box


class Compilation(QThread):
    progress = Signal(int, str)

    def __init__(self, tex, parent):
        super().__init__(parent)
        self.tex = tex
        self.error = None

    def run(self):
        try:
            self.pdf = compile_pdf(self.tex, self.progress.emit)
        except (OSError, RuntimeError) as exc:
            self.error = str(exc)


def color_column(control, name):
    if control.objectName() == name:
        return
    control.setObjectName(name)
    for widget in [control, *control.findChildren(QWidget)]:
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()


class ExamPreview(QDialog):
    def __init__(self, parent, mode, distribution):
        super().__init__(parent)
        self.setWindowTitle("Prévia da prova")
        self.setObjectName("preview")
        self.setMinimumWidth(540)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)
        layout.addWidget(label("CÁLCULO NUMÉRICO", "accent"))
        written = sum(d for d, o in distribution.values())
        objective = sum(o for d, o in distribution.values())
        layout.addWidget(label(f"Prova {mode.lower()}  •  {written + objective} questões", "heading"))
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        grid.setColumnStretch(0, 1)
        grid.addWidget(label("Assunto", "bold"), 0, 0)
        for col, title, style in ((1, "Dissertativas", "writtenColumn"),
                                  (2, "Objetivas", "objectiveColumn")):
            header = column(title, 106)
            header.setObjectName(style)
            grid.addWidget(header, 0, col)
        for index, (name, (d, o)) in enumerate(distribution.items(), 1):
            topic = QLabel(parent.rows[name][0].text())
            topic.setTextFormat(Qt.PlainText)
            topic.setWordWrap(True)
            grid.addWidget(topic, index, 0)
            grid.addWidget(column(str(d or "—"), 106), index, 1)
            grid.addWidget(column(str(o or "—"), 106), index, 2)
        end = len(distribution) + 1
        rule = QFrame()
        rule.setObjectName("rule")
        rule.setFixedHeight(1)
        grid.addWidget(rule, end, 0, 1, 3)
        grid.addWidget(label("Total", "bold"), end + 1, 0)
        for col, count in enumerate((written, objective), 1):
            grid.addWidget(column(f"<b>{count}</b>", 106), end + 1, col)
        layout.addLayout(grid)
        self.busy = False
        self.message = label("Ao iniciar, o TeXame sorteará as questões e abrirá o PDF da prova.")
        layout.addWidget(self.message)
        self.progress = QProgressBar()
        self.progress.setRange(0, 10000)
        self.progress.setValue(0)
        self.progress_target = 0
        self.animation = QTimer(self)
        self.animation.setTimerType(Qt.PreciseTimer)
        self.animation.setInterval(16)
        self.animation.timeout.connect(self.advance_progress)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(12)
        self.percent = label("0%", "bold")
        self.percent.setFixedWidth(48)
        self.percent.setAlignment(Qt.AlignCenter)
        self.progress.hide()
        self.percent.hide()
        row(layout, self.progress, self.percent)
        self.cancel = QPushButton("Cancelar")
        self.cancel.setObjectName("cancel")
        set_icon(self.cancel, "cancel")
        self.cancel.clicked.connect(self.reject)
        self.start = QPushButton("Iniciar")
        self.start.setObjectName("start")
        set_icon(self.start, "document")
        row(layout, None, self.cancel, self.start)
        self.cancel.setDefault(True)

    def show_progress(self, value, message):
        self.busy = True
        self.cancel.hide()
        self.start.hide()
        self.message.setText(message)
        # O pdfLaTeX informa etapas, não uma porcentagem contínua.
        targets = {0: 900, 10: 5400, 55: 9400, 95: 9900, 100: 10000}
        self.progress_target = max(self.progress_target, targets[value])
        if not self.animation.isActive():
            self.animation.start()
        self.progress.show()
        self.percent.show()

    def advance_progress(self):
        current = self.progress.value()
        remaining = self.progress_target - current
        # Desacelera ao se aproximar da próxima etapa. Nunca pula um inteiro.
        if self.progress_target == 10000:
            step = min(100, max(18, remaining // 12))
        else:
            step = max(1, remaining // 180)
        value = current + min(step, remaining)
        self.progress.setValue(value)
        self.percent.setText(f"{value // 100}%")
        if value == self.progress_target:
            self.animation.stop()
            if value == 10000:
                self.message.setText("PDF salvo com sucesso.")
                QTimer.singleShot(450, self.accept)

    def reject(self):
        if not self.busy:
            super().reject()

    def finish(self):
        self.show_progress(100, "Finalizando a prova…")


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("window")
        self.setWindowTitle("TeXame • Cálculo Numérico")
        self.setWindowIcon(QIcon(str(ROOT / "img/Icone.png")))
        self.resize(1080, min(798, self.screen().availableGeometry().height()-55))
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 8, 24, 9)
        root.setSpacing(9)
        logo = QLabel()
        logo.setPixmap(QPixmap(str(ROOT / "img/principal-transparente.png")).scaledToWidth(155, Qt.SmoothTransformation))
        self.stats = label("")
        folder = QPushButton("Banco de questões")
        folder.setObjectName("bank")
        set_icon(folder, "folder")
        folder.setToolTip("Abrir a pasta de questões")
        folder.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(BANK))))
        refresh = QPushButton("Atualizar")
        refresh.setObjectName("refresh")
        set_icon(refresh, "refresh")
        refresh.clicked.connect(self.reload)
        manual = QPushButton("Manual de instruções")
        set_icon(manual, "help", "#162541")
        manual.setToolTip("Abrir o manual em PDF no leitor padrão")
        manual.clicked.connect(self.open_manual)
        header = QFrame()
        header.setStyleSheet("QFrame#header {background:white;border-radius:14px}")
        header.setObjectName("header")
        top = QVBoxLayout(header)
        top.setContentsMargins(0, 0, 18, 0)
        root.addWidget(header)
        row(top, logo, label("│"), label("Cálculo Numérico", "bold"), None, folder, refresh, manual)
        main = QHBoxLayout()
        root.addLayout(main, 1)
        main.setSpacing(18)
        footer = label("Programa elaborado por <b>Prof. Izaias Neri</b>", "footer")
        footer.setAlignment(Qt.AlignCenter)
        root.addWidget(footer)
        left = card(main)
        left.setSpacing(5)
        left.setContentsMargins(20, 14, 20, 14)
        left.parentWidget().setObjectName("side")
        left.parentWidget().setFixedWidth(306)
        left.addWidget(label("NOVA AVALIAÇÃO", "accent"))
        left.addWidget(label("Formato da prova", "heading"))
        self.total = QSpinBox()
        self.total.setRange(5, 10)
        row(left, label("Total de questões", "bold"), None, step(self.total,"total de questões"))
        left.addWidget(label("Tipo de prova"))
        self.modes = [
            FormatButton("Dissertativa", "O aluno desenvolve as respostas."),
            FormatButton("Objetiva", "O aluno marca uma alternativa."),
            FormatButton("Híbrida", "Combina os dois tipos de questão."),
        ]
        self.modes[0].setChecked(True)
        for mode, icon in zip(self.modes, ("pen", "list", "mix")):
            set_icon(mode, icon)
            left.addWidget(mode)
            mode.toggled.connect(self.configure)
        self.mix = QWidget()
        mix = QVBoxLayout(self.mix)
        mix.setContentsMargins(0, 0, 0, 0)
        self.d, self.o = QSpinBox(), QSpinBox()
        self.d.setValue(2)
        row(mix, QLabel("Dissertativas"), None, step(self.d, "dissertativas"))
        row(mix, QLabel("Objetivas"), None, step(self.o, "objetivas"))
        self.d.valueChanged.connect(self.configure)
        self.o.valueChanged.connect(lambda n: self.d.setValue(self.total.value()-n))
        self.total.valueChanged.connect(self.configure)
        left.addWidget(self.mix)
        left.addStretch()
        self.counter = label("", "bold")
        self.detail = label("")
        row(left, self.counter, None, self.detail)
        self.segments = [QFrame() for _ in range(10)]
        row(left, *self.segments).setSpacing(4)
        for segment in self.segments:
            segment.setFixedHeight(7)
        self.status = label("")
        self.status.setWordWrap(True)
        left.addWidget(self.status)
        right = card(main, 1)
        self.selected = label("", "accent")
        row(right, self.selected, None, self.stats)
        self.proofs = label("", "proofs")
        self.proofs.setToolTip("Cada número de prova conta uma vez, mesmo com .tex e .pdf.")
        self.watcher = QFileSystemWatcher(self)
        self.watcher.directoryChanged.connect(self.count_proofs)
        row(right, label("Assuntos da prova", "heading"), None, self.proofs)
        self.d_header = column("Dissertativas", 96)
        self.o_header = column("Objetivas", 96)
        self.d_header.setObjectName("writtenColumn")
        self.o_header.setObjectName("objectiveColumn")
        self.header_divider = divider()
        legend = row(right, None, column("Disp. D / O", 88),
                     self.d_header, self.header_divider, self.o_header)
        legend.setContentsMargins(0, 0, 20, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setMinimumWidth(535)
        right.addWidget(self.scroll, 1)
        self.generate_button = QPushButton("Gerar prova")
        self.generate_button.setObjectName("generate")
        set_icon(self.generate_button, "document", "black")
        self.generate_button.clicked.connect(self.create)
        left.addWidget(self.generate_button)
        self.clear_button = QPushButton("Limpar")
        self.clear_button.setObjectName("clear")
        set_icon(self.clear_button, "eraser", "#162541")
        self.clear_button.setToolTip("Restaurar a seleção inicial sem apagar provas salvas")
        self.clear_button.clicked.connect(self.reset_selection)
        left.addWidget(self.clear_button)
        close = QPushButton("Fechar programa")
        close.setObjectName("close")
        set_icon(close, "power")
        close.clicked.connect(self.close)
        left.addWidget(close)
        self.job = None
        self.bank = {}
        self.rows = {}
        self.reload()
        self.configure()

    def open_manual(self):
        path = ROOT / "Manual_TeXame.pdf"
        if not path.is_file():
            path = ROOT / "docs" / "Manual_TeXame.pdf"
        if not path.is_file():
            QMessageBox.warning(self, "Manual de instruções", f"Manual não encontrado em\n{path}")
        elif not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            QMessageBox.warning(self, "Manual de instruções",
                                f"Não foi possível abrir o manual. Verifique o leitor de PDF padrão.\n{path}")

    def reset_selection(self):
        # Inclui as colunas ocultas dos outros formatos.
        for _, *spins in self.rows.values():
            for spin in spins:
                spin.blockSignals(True)
                spin.setValue(0)
                spin.blockSignals(False)
        self.total.setValue(self.total.minimum())
        self.d.setValue(2)
        self.modes[0].setChecked(True)
        self.configure()
        self.scroll.verticalScrollBar().setValue(0)

    def reload(self):
        old = {name: [q.value() for q in spins]
               for name, (_, *spins) in self.rows.items()}
        try:
            bank = catalog()
        except OSError as e:
            QMessageBox.warning(self, "Banco indisponível", str(e))
            return
        self.rows = {}
        self.bank = bank
        content = QWidget()
        content.setObjectName("list")
        listing = QVBoxLayout(content)
        listing.setContentsMargins(0, 0, 5, 0)
        listing.setSpacing(4)
        self.dividers = [self.header_divider]
        for name, files in bank.items():
            frame = QFrame()
            frame.setObjectName("topic")
            line = QHBoxLayout(frame)
            line.setContentsMargins(10, 7, 10, 7)
            check = QCheckBox(TOPICS.get(name, name.replace("-", " ").capitalize()))
            line.addWidget(check, 1)
            available = column(f"{len(files['d'])}   /   {len(files['o'])}", 88)
            available.setToolTip("Dissertativas / Objetivas disponíveis")
            line.addWidget(available)
            spins = []
            for title, value in zip(("Quantidade", "Dissertativas", "Objetivas"),
                                    old.get(name, (0, 0, 0))):
                qty = QSpinBox()
                qty.setRange(0, 10)
                qty.setValue(value)
                qty.valueChanged.connect(self.update_count)
                control = step(qty, f"{title} — {check.text()}")
                if title == "Dissertativas":
                    control.setObjectName("writtenColumn")
                elif title == "Objetivas":
                    separator = divider()
                    self.dividers.append(separator)
                    line.addWidget(separator)
                    control.setObjectName("objectiveColumn")
                line.addWidget(control)
                spins.append(qty)
            self.rows[name] = check, *spins
            check.toggled.connect(lambda checked, topic=name: self.toggle_topic(topic, checked))
            listing.addWidget(frame)
        listing.addStretch()
        self.scroll.setWidget(content)
        d, o = (sum(len(v[k]) for v in bank.values()) for k in "do")
        self.stats.setText(f"{d} dissertativas  •  {o} objetivas")
        self.count_proofs()
        self.update_count()

    def count_proofs(self):
        try:
            if not OUT.is_dir():
                self.proofs.setText("0 provas na pasta")
                return
            if str(OUT) not in self.watcher.directories():
                self.watcher.addPath(str(OUT))
            numbers = {int(match[1]) for path in OUT.iterdir()
                       if path.is_file() and
                       (match := re.fullmatch(r"prova(\d+)\.(tex|pdf)", path.name, re.I))}
            n = len(numbers)
            self.proofs.setText("1 prova na pasta" if n == 1 else f"{n} provas na pasta")
        except OSError:
            self.proofs.setText("Contagem indisponível")

    def distribution(self):
        if not self.modes[2].isChecked():
            return None
        return {name: (d.value(), o.value()) for name, (_, _, d, o) in self.rows.items()
                if d.value() or o.value()}

    def counts(self):
        split = self.distribution()
        if split is not None:
            return {name: sum(pair) for name, pair in split.items()}
        return {name: q.value() for name, (_, q, _, _) in self.rows.items() if q.value()}

    def toggle_topic(self, name, checked):
        _, qty, d, o = self.rows[name]
        if not self.modes[2].isChecked():
            qty.setValue(int(checked))
        elif not checked:
            d.setValue(0)
            o.setValue(0)
        else:
            for spin in (d, o):
                if spin.isEnabled():
                    spin.setValue(1)
                    break

    def configure(self):
        n = self.total.value()
        self.mix.setVisible(self.modes[2].isChecked())
        self.o.blockSignals(True)
        self.d.setRange(1, n-1)
        self.o.setRange(1, n-1)
        self.o.setValue(n-self.d.value())
        self.o.blockSignals(False)
        self.update_count()

    def written(self):
        if self.modes[2].isChecked():
            return self.d.value()
        return self.total.value() if self.modes[0].isChecked() else 0

    def update_count(self):
        split = self.distribution()
        hybrid = split is not None
        counts = self.counts()
        n = self.total.value()
        used = sum(counts.values())
        used_d = sum(d for d, o in split.values()) if hybrid else 0
        used_o = used - used_d
        written_mode = self.modes[0].isChecked()
        for separator in self.dividers:
            separator.setVisible(hybrid)
        self.d_header.setVisible(hybrid or written_mode)
        self.o_header.setVisible(hybrid or not written_mode)
        for name, (check, qty, d, o) in self.rows.items():
            on = name in counts
            check.blockSignals(True)
            check.setChecked(on)
            check.blockSignals(False)
            frame = check.parentWidget()
            if not hybrid:
                color_column(qty.parentWidget(), "writtenColumn" if written_mode else "objectiveColumn")
            qty.parentWidget().setVisible(not hybrid)
            qty.plus_button.setEnabled(used < n)
            can_add = False
            for spin, kind, remaining in ((d, "d", self.d.value()-used_d),
                                          (o, "o", self.o.value()-used_o)):
                control = spin.parentWidget()
                control.setVisible(hybrid)
                if hybrid:
                    current = spin.value()
                    capacity = len(self.bank[name][kind])
                    limit = min(capacity, current + remaining, current + n - used)
                    spin.setMaximum(max(current, limit))
                    control.setEnabled(current > 0 or limit > 0)
                    spin.plus_button.setEnabled(current < limit)
                    can_add |= current < limit
            frame.setEnabled(on or (can_add if hybrid else used < n))
            if frame.property("selected") != on:
                frame.setProperty("selected", on)
                for widget in (frame, qty, d, o):
                    widget.style().unpolish(widget)
                    widget.style().polish(widget)
                    widget.update()
        self.selected.setText(f"{len(counts)} DE {len(self.rows)} SELECIONADOS")
        self.counter.setText(f"{used} de {n} questões")
        detail = "Pronta para gerar"
        error = ""
        if hybrid and (used_d > self.d.value() or used_o > self.o.value()):
            detail = "Ajuste a seleção"
            error = ("Reduza as dissertativas selecionadas." if used_d > self.d.value()
                     else "Reduza as objetivas selecionadas.")
        elif used != n:
            detail = f"Reduza em {used-n}" if used > n else f"Restam {n-used}"
        else:
            try:
                validate(self.bank, counts, n, self.written(), split)
            except ValueError as exc:
                detail = "Ajuste a seleção"
                error = str(exc)
        self.detail.setText(detail)
        self.detail.setStyleSheet("color:#ffb197" if error or used > n else "")
        progress = (f"Dissertativas {used_d}/{self.d.value()}   •   Objetivas {used_o}/{self.o.value()}"
                    if hybrid else "")
        self.status.setText(error or progress)
        self.status.setVisible(bool(error or progress))
        for i, segment in enumerate(self.segments):
            segment.setVisible(i < n)
            color = "#ff963f" if i < used else "#40506b"
            segment.setStyleSheet(f"background:{color};border-radius:3px")
        self.generate_button.setEnabled(used == n and not error and self.job is None)

    def create(self):
        n = self.total.value()
        d = self.written()
        counts = self.counts()
        split = self.distribution()
        if split is None:
            split = {name: (qty, 0) if d else (0, qty) for name, qty in counts.items()}
        mode = next(button.text() for button in self.modes if button.isChecked())
        preview = ExamPreview(self, mode, split)
        def begin():
            preview.show_progress(0, "Sorteando as questões…")
            try:
                path = generate(counts, n, d, distribution=split)
            except (ValueError, OSError) as exc:
                preview.busy = False
                preview.reject()
                QMessageBox.warning(self, "Não foi possível gerar a prova", str(exc))
                return
            self.job = Compilation(path, self)
            self.job.progress.connect(preview.show_progress)
            self.job.finished.connect(complete)
            self.job.start()

        def complete():
            if self.job.error is None:
                preview.finish()
            else:
                preview.busy = False
                preview.reject()

        preview.start.clicked.connect(begin)
        preview.exec()
        preview.deleteLater()
        if self.job is None:
            return
        job = self.job
        self.job = None
        job.deleteLater()
        self.count_proofs()
        self.update_count()
        if job.error is not None:
            QMessageBox.warning(self, "Falha na compilação",
                                f"O arquivo foi preservado em {job.tex}\n\n{job.error}")
            return
        if not self.status.text():
            self.status.setText(f"Salva em Provas • {job.pdf.name}")
            self.status.show()
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(job.pdf))):
            QMessageBox.information(self, "PDF gerado",
                                    f"Não foi possível abrir automaticamente. Abra o arquivo em\n{job.pdf}")

    def closeEvent(self, event):
        if self.job is not None:
            event.ignore()
            self.generate_button.setText("Aguarde a compilação…")
        else:
            super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = Window()
    window.show()
    sys.exit(app.exec())




