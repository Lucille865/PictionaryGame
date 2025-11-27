# Inspired by PyQt5 Creating Paint Application In 40 Minutes
#  https://www.youtube.com/watch?v=qEgyGyVA1ZQ

from PyQt6.QtWidgets import (QApplication, QWidget, QMainWindow, QFileDialog,
                             QDockWidget, QPushButton, QVBoxLayout, QHBoxLayout,
                             QLabel, QMessageBox, QSpinBox, QComboBox, QSlider,
                             QStatusBar, QDialog, QColorDialog,
                             QGridLayout, QGroupBox, QLineEdit)
from PyQt6.QtGui import QIcon, QPainter, QPen, QAction, QPixmap, QFont, QColor
from PyQt6.QtCore import Qt, QPoint, QTimer
import sys
import csv
import random

class GameSetupDialog(QDialog):
    def __init__(self, parent=None):
        super(GameSetupDialog, self).__init__(parent)
        self.setWindowTitle("Game Setup")
        self.setModal(True) #user cannot interact with the main window until this closes
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        #Players info
        player_group = QGroupBox("Player Information")
        player_layout = QGridLayout()

        player_layout.addWidget(QLabel("Player 1 :"), 0, 0)
        self.player1_edit = QLineEdit("Player 1")
        player_layout.addWidget(self.player1_edit, 0, 1)

        player_layout.addWidget(QLabel("Player 2 :"), 1, 0)
        self.player2_edit = QLineEdit("Player 2")
        player_layout.addWidget(self.player2_edit, 1, 1)

        player_group.setLayout(player_layout)
        layout.addWidget(player_group)

        #Game settings
        settings_group = QGroupBox("Settings")
        settings_layout = QGridLayout()

        settings_layout.addWidget(QLabel("Difficulty :"), 0, 0)
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["Easy", "Hard"])
        settings_layout.addWidget(self.difficulty_combo, 0, 1)

        settings_layout.addWidget(QLabel("Round Time (in seconds) :"), 1, 0)
        self.time_spinbox = QSpinBox()
        self.time_spinbox.setRange(30, 180)
        self.time_spinbox.setValue(60)
        settings_layout.addWidget(self.time_spinbox, 1, 1)

        settings_layout.addWidget(QLabel("Rounds :"), 2, 0)
        self.rounds_spinbox = QSpinBox()
        self.rounds_spinbox.setRange(1, 10)
        self.rounds_spinbox.setValue(3)
        settings_layout.addWidget(self.rounds_spinbox, 2, 1)

        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        #Action buttons
        button_layout = QHBoxLayout()
        self.start_button = QPushButton("Start")
        self.cancel_button = QPushButton("Cancel")

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

        self.setLayout(layout)

        self.start_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)


class WordDisplayDialog(QDialog):
    def __init__(self, word, player_name, parent=None):
        super(WordDisplayDialog, self).__init__(parent)
        self.setWindowTitle("Secret Word")
        self.setModal(True)
        self.setFixedSize(300, 150)

        layout = QVBoxLayout()

        message_label = QLabel(f"{player_name}, your word to draw is:")
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message_label)

        self.word_label = QLabel(word)
        self.word_label.setStyleSheet("""font-size: 26px; font-weight: bold; margin: 12px 0px;""")
        self.word_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.word_label)

        ok_button = QPushButton("OK - Start Drawing!")
        ok_button.clicked.connect(self.accept)
        layout.addWidget(ok_button)

        self.setLayout(layout)

class PictionaryGame(QMainWindow):  # documentation https://doc.qt.io/qt-6/qwidget.html
    '''
    Painting Application class
    '''
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Pictionary Game")
        self.setGeometry(400, 400, 1000, 700)
        self.move(QApplication.primaryScreen().availableGeometry().center() - self.rect().center()) #center the application

        try:
            with open('style.qss', 'r') as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            print("CSS file not found, using default styling")

        self.game_active = False
        self.current_player = 1
        self.scores = {1: 0, 2: 0}
        self.guesser_score = 1
        self.drawer_score = 2
        self.current_round = 1
        self.total_rounds = 3
        self.round_time = 60
        self.time_remaining = self.round_time
        self.difficulty = "Easy"
        self.player_names = {1: "Player 1", 2: "Player 2"}

        self.setup_drawing_settings()
        self.setup_menus()
        self.setup_dock()
        self.setup_status_bar()
        self.setup_timer_box()

        self.line_style = Qt.PenStyle.SolidLine
        self.cap_style = Qt.PenCapStyle.RoundCap
        self.is_eraser = False
        self.original_brush_color = Qt.GlobalColor.black

        self.getList(self.difficulty)
        self.currentWord = "Click 'Start Round' to begin"

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)

    def setup_drawing_settings(self):
        """Initialize drawing-related settings"""
        self.image = QPixmap("./icons/canvas.png")  # documentation: https://doc.qt.io/qt-6/qpixmap.html
        self.image.fill(Qt.GlobalColor.white)  # documentation: https://doc.qt.io/qt-6/qpixmap.html#fill
        # draw settings (default)
        self.drawing = False
        self.brushSize = 3
        self.brushColor = Qt.GlobalColor.black  # documentation: https://doc.qt.io/qt-6/qt.html#GlobalColor-enum
        self.lastPoint = QPoint()

        self.undo_stack = []
        self.redo_stack = []

    def toggle_game_info(self):
        """Show/Hide the side dock"""
        self.dockInfo.setVisible(not self.dockInfo.isVisible())

    def setup_menus(self):
        mainMenu = self.menuBar()
        mainMenu.setNativeMenuBar(False)
        fileMenu = mainMenu.addMenu(" File")

        newGameAction = QAction(QIcon("./icons/new.png"), " New Game", self)
        newGameAction.setShortcut("Ctrl+N")
        newGameAction.triggered.connect(self.new_game)
        fileMenu.addAction(newGameAction)

        openAction = QAction(QIcon("./icons/open.png"), " Open Drawing", self)
        openAction.setShortcut("Ctrl+O")
        openAction.triggered.connect(self.open)
        fileMenu.addAction(openAction)

        saveAction = QAction(QIcon("./icons/save.png"), " Save Drawing", self)
        saveAction.setShortcut("Ctrl+S")
        saveAction.triggered.connect(self.save)
        fileMenu.addAction(saveAction)

        exitAction = QAction(QIcon("./icons/exit.png"), " Exit", self)
        exitAction.setShortcut("Ctrl+Q")
        exitAction.triggered.connect(self.close)
        fileMenu.addAction(exitAction)

        fileMenu.addSeparator()

        clearAction = QAction(QIcon("./icons/clear.png"), " Clear", self)
        clearAction.setShortcut("Ctrl+C")
        fileMenu.addAction(clearAction)
        clearAction.triggered.connect(self.clear)

        undoAction = QAction(QIcon("./icons/undo.png"), " Undo", self)
        undoAction.setShortcut("Ctrl+Z")
        undoAction.triggered.connect(self.undo)
        fileMenu.addAction(undoAction)

        redoAction = QAction(QIcon("./icons/redo.png"), " Redo", self)
        redoAction.setShortcut("Ctrl+Y")
        redoAction.triggered.connect(self.redo)
        fileMenu.addAction(redoAction)

        brushMenu = mainMenu.addMenu(" Brush")

        brushSizeMenu = brushMenu.addMenu(" Brush Size")  #sub-menu for brush sizes
        sizes = [
            (1, "Ctrl+1"),
            (3, "Ctrl+3"),
            (5, "Ctrl+5"),
            (7, "Ctrl+7"),
            (9, "Ctrl+9"),
            (12, "Ctrl+2"),
            (15, "Ctrl+0")
]
        for size, shortcut in sizes:
            action = QAction(f"{size}px", self)
            action.setShortcut(shortcut)
            #use lambda to pass the specific size to the slot
            action.triggered.connect(lambda checked, s=size: self.set_brush_size(s))
            brushSizeMenu.addAction(action)

        brushColorMenu = brushMenu.addMenu(" Brush Color")  #sub-menu for brush colors
        colors = [
            ("Black", Qt.GlobalColor.black, "Shift+B", "black.png"),
            ("Red", Qt.GlobalColor.red, "Shift+R", "red.png"),
            ("Green", Qt.GlobalColor.green, "Shift+G", "green.png"),
            ("Blue", Qt.GlobalColor.blue, "Shift+L", "blue.png"),
            ("Yellow", Qt.GlobalColor.yellow, "Shift+Y", "yellow.png"),
            ("Magenta", Qt.GlobalColor.magenta, "Ctrl+M", "magenta.png"),
            ("Cyan", Qt.GlobalColor.cyan, "Shift+C", "cyan.png"),
            ("White", Qt.GlobalColor.white, "Shift+W", "white.png"),
            ("Custom", QColorDialog,"Shift+P","palette.png")
        ]
        for name, color, shortcut, icon_file in colors:
            try:
                action = QAction(QIcon(f"./icons/{icon_file}"), name, self)
            except:
                action = QAction(name, self)
            action.setShortcut(shortcut)
            action.triggered.connect(lambda checked, c=color: self.set_brush_color(c))
            brushColorMenu.addAction(action)

        #brush tools menu
        brushToolsMenu = mainMenu.addMenu(" Brush Tools")

        lineStyleMenu = brushToolsMenu.addMenu(" Line Style")

        solidLineAction = QAction("Solid Line", self)
        solidLineAction.triggered.connect(lambda: self.set_line_style(Qt.PenStyle.SolidLine))
        lineStyleMenu.addAction(solidLineAction)

        dashLineAction = QAction("Dashed Line", self)
        dashLineAction.triggered.connect(lambda: self.set_line_style(Qt.PenStyle.DashLine))
        lineStyleMenu.addAction(dashLineAction)

        dotLineAction = QAction("Dotted Line", self)
        dotLineAction.triggered.connect(lambda: self.set_line_style(Qt.PenStyle.DotLine))
        lineStyleMenu.addAction(dotLineAction)

        dashDotLineAction = QAction("Dash-Dot Line", self)
        dashDotLineAction.triggered.connect(lambda: self.set_line_style(Qt.PenStyle.DashDotLine))
        lineStyleMenu.addAction(dashDotLineAction)

        brushToolsMenu.addSeparator()

        capStyleMenu = brushToolsMenu.addMenu(" Cap Style")

        flatCapAction = QAction("Flat Cap", self)
        flatCapAction.triggered.connect(lambda: self.set_cap_style(Qt.PenCapStyle.FlatCap))
        capStyleMenu.addAction(flatCapAction)

        roundCapAction = QAction("Round Cap", self)
        roundCapAction.triggered.connect(lambda: self.set_cap_style(Qt.PenCapStyle.RoundCap))
        capStyleMenu.addAction(roundCapAction)

        squareCapAction = QAction("Square Cap", self)
        squareCapAction.triggered.connect(lambda: self.set_cap_style(Qt.PenCapStyle.SquareCap))
        capStyleMenu.addAction(squareCapAction)

        brushToolsMenu.addSeparator()

        eraserAction = QAction(QIcon("./icons/eraser.png"), " Eraser", self)
        eraserAction.setShortcut("Ctrl+E")
        eraserAction.triggered.connect(self.toggle_eraser)
        brushToolsMenu.addAction(eraserAction)

        brushAction = QAction(QIcon("./icons/paint-brush.png"), " Brush Mode", self)
        brushAction.setShortcut("Ctrl+B")
        brushAction.triggered.connect(self.toggle_brush_mode)
        brushToolsMenu.addAction(brushAction)

        #Game menu
        gameMenu= mainMenu.addMenu(" Game")

        toggleDockAction = QAction(QIcon("./icons/info.png"), " Game Info", self)
        toggleDockAction.setShortcut("Ctrl+I")
        toggleDockAction.triggered.connect(self.toggle_game_info)
        gameMenu.addAction(toggleDockAction)

        gameMenu.addSeparator()

        skipAction = QAction(QIcon("./icons/skip.png"), " Skip Word", self)
        skipAction.setShortcut("Ctrl+K")
        skipAction.triggered.connect(self.skip_word)
        gameMenu.addAction(skipAction)

        correctAction = QAction(QIcon("./icons/correct.png"), " Correct Guess", self)
        correctAction.setShortcut("Ctrl+G")
        correctAction.triggered.connect(self.correct_guess)
        gameMenu.addAction(correctAction)

        showWordAction = QAction(QIcon("./icons/eye.png"), "Show Word Again", self)
        showWordAction.setShortcut("Ctrl+W")
        showWordAction.triggered.connect(self.show_word_again)
        gameMenu.addAction(showWordAction)

        #help menu
        helpMenu = mainMenu.addMenu(" Help")

        rulesAction = QAction(QIcon("./icons/question.png"), " Rules", self)
        rulesAction.setShortcut("F1")
        rulesAction.triggered.connect(self.show_rules)
        helpMenu.addAction(rulesAction)

        aboutAction = QAction(QIcon("./icons/search.png"), " About", self)
        aboutAction.setShortcut("F2")
        aboutAction.triggered.connect(self.about)
        helpMenu.addAction(aboutAction)

    def set_line_style(self, style):
        self.line_style = style
        style_names = {
            Qt.PenStyle.SolidLine: "Solid",
            Qt.PenStyle.DashLine: "Dashed",
            Qt.PenStyle.DotLine: "Dotted",
            Qt.PenStyle.DashDotLine: "Dash-Dot"
        }
        self.status_bar.showMessage(f"Line style: {style_names.get(style, 'Solid')}")

    def set_cap_style(self, cap_style):
        self.cap_style = cap_style
        cap_names = {
            Qt.PenCapStyle.FlatCap: "Flat",
            Qt.PenCapStyle.RoundCap: "Round",
            Qt.PenCapStyle.SquareCap: "Square"
        }
        self.status_bar.showMessage(f"Cap style: {cap_names.get(cap_style, 'Round')}")

    def toggle_eraser(self):
        if not self.is_eraser:
            self.is_eraser = True
            self.original_brush_color = self.brushColor
            self.brushColor = Qt.GlobalColor.white #eraser is a white brush
            self.status_bar.showMessage("Eraser activated - Use white to erase")
        else:
            self.toggle_brush_mode()

    def toggle_brush_mode(self):
        self.is_eraser = False
        self.brushColor = self.original_brush_color
        self.status_bar.showMessage("Brush mode activated")

    def update_brush_status(self):
        mode = "Eraser" if self.is_eraser else "Brush"
        style_names = {
            Qt.PenStyle.SolidLine: "Solid",
            Qt.PenStyle.DashLine: "Dashed",
            Qt.PenStyle.DotLine: "Dotted",
            Qt.PenStyle.DashDotLine: "Dash-Dot"
        }
        style = style_names.get(self.line_style, "Solid")

        status_text = f"{mode} | Size: {self.brushSize}px | Style: {style}"
        self.brush_status.setText(status_text)

    #game logic methods
    def correct_guess(self):
        """Point attribution and round management"""
        if not self.game_active:
            QMessageBox.information(self, "No Active Game", "Please start a new game first!")
            return

        guesser = 3 - self.current_player
        drawer = self.current_player

        self.scores[guesser] += self.guesser_score
        self.scores[drawer] += self.drawer_score
        self.timer.stop()

        self.current_player = 3 - self.current_player  #switch players

        #if we are back to player 1, a full round is complete
        if self.current_player == 1:
            self.current_round += 1

        if self.current_round > self.total_rounds:
            self.end_game()
        else:
            self.status_bar.showMessage(f"Correct ! {self.player_names[3 - self.current_player]} gets a point.")
            self.update_display()

            QTimer.singleShot(2000, self.start_round)  #auto start next round after a delay

    def skip_word(self):
        """Skips current word with point penalty"""
        if not self.game_active:
            QMessageBox.information(self, "No Active Game", "Please start a new game first!")
            return

        #apply penalty (min 0)
        self.scores[self.current_player] = max(0, self.scores[self.current_player] - 1)

        self.currentWord = self.getWord()
        word_dialog = WordDisplayDialog(self.currentWord, self.player_names[self.current_player], self)
        word_dialog.exec()
        self.update_display()
        self.status_bar.showMessage(
            f"Word {self.currentWord} skipped. -1 point for {self.player_names[self.current_player]}")

    def show_word_again(self):
        if not self.game_active:
            QMessageBox.information(self, "No Active Game", "Please start a new game first!")
            return

        word_dialog = WordDisplayDialog(
            self.currentWord,
            self.player_names[self.current_player],
            self
        )
        word_dialog.exec()

        self.status_bar.showMessage(f"Word shown again to {self.player_names[self.current_player]}")

    def show_rules(self):
        rules_text = """
        🎨 PICTIONARY GAME RULES 🎨

        HOW TO PLAY:
        1. Click 'New Game' to start
        2. One player draws, the other guesses
        3. The drawer gets a secret word to draw
        4. The guesser tries to guess the word

        SCORING:
        • Guesser: 1 point for correct guess
        • Drawer: 2 points for successful drawing
        • No points if time runs out
        • -1 point if the word is skip

        CONTROLS:
        • Draw: Click and drag with mouse
        • Brush Size: Use slider or menu
        • Colors: Choose from pre-selected colors or custom
        • Eraser: Ctrl+E
        • Clear: Ctrl+C to clear canvas
        • Undo/Redo: Ctrl+Z / Ctrl+Y

        GAME FLOW:
        • Each round has a time limit
        • Players alternate drawing/guessing
        • Skip word if too difficult
        • Game ends after all rounds are completed

        TIPS:
        • Draw simple, recognizable shapes
        • Use different colors for clarity  
        • Communicate through drawings only!
        """

        QMessageBox.information(self, "Game Rules", rules_text)

    def about(self):
        QMessageBox.about(self, "About Pictionary Game",
                          "Pictionary Game\n\n"
                          "A drawing and guessing game for two players.\n\n"
                          "Features:\n"
                          "- Real-time drawing canvas\n"
                          "- Turn-based gameplay\n"
                          "- Multiple brush sizes and colors\n"
                          "- Score tracking\n"
                          "- Timer-based rounds\n\n"
                          "Created by Lucille BON with PyQt6")

    def setup_dock(self):
        """QDockWidget on the left"""
        self.dockInfo = QDockWidget("Game Info")
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockInfo)

        self.dockInfo.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable |
                                  QDockWidget.DockWidgetFeature.DockWidgetMovable)

        gameInfo = QWidget()
        self.vbdock = QVBoxLayout()
        gameInfo.setObjectName("dockContainer")
        gameInfo.setLayout(self.vbdock)

        #Game Status
        status_group = QGroupBox("Game Status")
        status_layout = QVBoxLayout()

        self.turn_label = QLabel("Current Turn : -")
        status_layout.addWidget(self.turn_label)

        self.round_label = QLabel("Round : -")
        status_layout.addWidget(self.round_label)

        status_group.setLayout(status_layout)
        self.vbdock.addWidget(status_group)

        #Scores
        score_group = QGroupBox("Scores")
        score_layout = QVBoxLayout()

        self.score1_label = QLabel("Player 1 : 0")
        score_layout.addWidget(self.score1_label)

        self.score2_label = QLabel("Player 2 : 0")
        score_layout.addWidget(self.score2_label)

        score_group.setLayout(score_layout)
        self.vbdock.addWidget(score_group)

        #Controls
        control_group = QGroupBox("Controls")
        control_layout = QVBoxLayout()

        self.correct_button = QPushButton("Correct Guess")
        self.correct_button.setObjectName("correctButton")
        self.correct_button.clicked.connect(self.correct_guess)
        control_layout.addWidget(self.correct_button)

        self.skip_button = QPushButton("Skip Word")
        self.skip_button.setObjectName("skipButton")
        self.skip_button.clicked.connect(self.skip_word)
        control_layout.addWidget(self.skip_button)

        self.show_word_button = QPushButton("Show Word Again")
        self.show_word_button.setObjectName("showWordButton")
        self.show_word_button.clicked.connect(self.show_word_again)
        control_layout.addWidget(self.show_word_button)

        control_group.setLayout(control_layout)
        self.vbdock.addWidget(control_group)

        #Brush settings
        brush_group = QGroupBox("Brush Settings")
        brush_layout = QVBoxLayout()

        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Size :"))
        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setRange(1, 20)
        self.size_slider.setValue(self.brushSize)
        self.size_slider.valueChanged.connect(self.set_brush_size)
        size_layout.addWidget(self.size_slider)
        self.size_label = QLabel(f"{self.brushSize}px")
        size_layout.addWidget(self.size_label)
        brush_layout.addLayout(size_layout)

        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Color :"))
        self.color_combo = QComboBox()
        self.color_combo.addItems(["Black", "Red", "Green", "Blue", "Yellow", "Magenta", "Cyan", "White", "Custom"])
        self.color_combo.currentTextChanged.connect(self.set_brush_color_from_combo)
        color_layout.addWidget(self.color_combo)

        self.color_picker_button = QPushButton("Palette")
        self.color_picker_button.setToolTip("Open color palette")
        self.color_picker_button.clicked.connect(self.open_color_picker)
        self.color_picker_button.setFixedSize(60,30)
        self.color_picker_button.setStyleSheet("""
               padding: 1px 3px;
               margin: 1px;
           """)
        color_layout.addWidget(self.color_picker_button)

        brush_layout.addLayout(color_layout)
        brush_group.setLayout(brush_layout)
        self.vbdock.addWidget(brush_group)

        self.vbdock.addStretch() #push all elements to top (more compact layout)
        self.dockInfo.setWidget(gameInfo)
        self.dockInfo.setMaximumWidth(250)

    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready - Start a new game to begin !")

    def setup_timer_box(self):
        """
        Creates a floating timer widget over the canvas.
        Positioned strategically to be visible without blocking drawings.
        """
        self.timer_label = QLabel("Time: -", self)
        self.timer_label.setStyleSheet("""
                QLabel {
                    background-color: white;
                    border: 2px solid #8d6e63;
                    border-radius: 8px;
                    padding: 8px;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
        self.timer_label.setFixedSize(100, 40)
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        #Calculate position to be centered relative to canvas space
        dock_width = 250
        available_width = self.width() - dock_width
        x_position = dock_width + (available_width - self.timer_label.width()) // 2
        y_position = 50  # 50 pixels from top

        self.timer_label.move(x_position, y_position)
        self.timer_label.show()

    # event handlers
    def mousePressEvent(self, event):  # when the mouse is pressed, documentation: https://doc.qt.io/qt-6/qwidget.html#mousePressEvent
        if event.button() == Qt.MouseButton.LeftButton:  # if the pressed button is the left button
            self.drawing = True  # enter drawing mode
            self.lastPoint = event.pos()
            self.save_undo_state()
            print(self.lastPoint)  # print the lastPoint for debugging purposes

    def mouseMoveEvent(self, event):  # when the mouse is moved, documenation: documentation: https://doc.qt.io/qt-6/qwidget.html#mouseMoveEvent
        if self.drawing:
            painter = QPainter(self.image)  # object which allows drawing to take place on an image
            # allows the selection of brush colour, brish size, line type, cap type, join type. Images available here http://doc.qt.io/qt-6/qpen.html
            painter.setPen(QPen(self.brushColor, self.brushSize, self.line_style, self.cap_style, Qt.PenJoinStyle.RoundJoin))
            painter.drawLine(self.lastPoint, event.pos())  # draw a line from the point of the orginal press to the point to where the mouse was dragged to
            self.lastPoint = event.pos()  # set the last point to refer to the point we have just moved to, this helps when drawing the next line segment
            self.update()  # call the update method of the widget which calls the paintEvent of this class

    def mouseReleaseEvent(self, event):  # when the mouse is released, documentation: https://doc.qt.io/qt-6/qwidget.html#mouseReleaseEvent
        if event.button() == Qt.MouseButton.LeftButton:  # if the released button is the left button, documentation: https://doc.qt.io/qt-6/qt.html#MouseButton-enum ,
            self.drawing = False  # exit drawing mode

    # paint events
    def paintEvent(self, event):
        # you should only create and use the QPainter object in this method, it should be a local variable
        canvasPainter = QPainter(self)  # create a new QPainter object, documentation: https://doc.qt.io/qt-6/qpainter.html
        canvasPainter.drawPixmap(QPoint(), self.image)  # draw the image , documentation: https://doc.qt.io/qt-6/qpainter.html#drawImage-1

    # resize event - this function is called
    def resizeEvent(self, event):
        self.image = self.image.scaled(self.width(), self.height())

    #game management methods
    def new_game(self):
        dialog = GameSetupDialog(self)
        if dialog.exec():
            self.player_names[1] = dialog.player1_edit.text()
            self.player_names[2] = dialog.player2_edit.text()
            self.difficulty = dialog.difficulty_combo.currentText().lower()
            self.round_time = dialog.time_spinbox.value()
            self.total_rounds = dialog.rounds_spinbox.value()

            self.start_new_game()

    def start_new_game(self):
        """Reset scores and start the first round"""
        self.scores = {1: 0, 2: 0}
        self.current_round = 1
        self.game_active = True
        self.current_player = 1

        self.getList(self.difficulty)
        self.currentWord = "Starting..."

        self.clear()
        self.update_display()
        self.status_bar.showMessage(f"New game started ! {self.player_names[1]} goes first.")

        self.start_round()

    def start_round(self):
        """New round : clear canvas, show word, start timer"""
        if not self.game_active:
            self.start_new_game()
            return

        self.clear()
        self.currentWord = self.getWord()
        self.time_remaining = self.round_time
        self.timer_label.setText(f"Time: {self.time_remaining}s")

        word_dialog = WordDisplayDialog(self.currentWord, self.player_names[self.current_player], self)
        word_dialog.exec()

        self.update_display()
        self.timer.start(1000) #update every second

        self.status_bar.showMessage(f"Round {self.current_round} started. {self.player_names[self.current_player]} is drawing.")

    def end_game(self):
        """End game : stop timer and declare winner"""
        self.game_active = False
        self.timer.stop()

        winner = 0
        if self.scores[1] > self.scores[2]:
            winner = 1
        elif self.scores[2] > self.scores[1]:
            winner = 2

        if winner == 0:
            message = "It's a tie"
        else:
            message = f"{self.player_names[winner]} wins !"

        QMessageBox.information(self, "Game Over",
                                f"{self.player_names[1]}: {self.scores[1]}\n"
                                f"{self.player_names[2]}: {self.scores[2]}\n\n"
                                f"{message}")

        self.status_bar.showMessage("Game Over, start a new game to play again.")

    def update_timer(self):
        """Called every second to decrease timer and check timeout"""
        self.time_remaining -= 1
        self.timer_label.setText(f"Time: {self.time_remaining}s")

        #Visual Feedback : red text for last 10 seconds
        if self.time_remaining <= 10:
            self.timer_label.setText(f"Time: <font color='#d32f2f'>{self.time_remaining}s</font>")

        if self.time_remaining <= 0:
            self.timer.stop()
            self.timer_label.setText("0")
            self.status_bar.showMessage("Time is up, no points awarded.")

            self.current_player = 3 - self.current_player
            if self.current_player == 1:
                self.current_round += 1

            if self.current_round > self.total_rounds:
                self.end_game()
            else: QTimer.singleShot(2000, self.start_round)

    def update_display(self):
        if self.game_active:
            self.turn_label.setText(f"Drawing : {self.player_names[self.current_player]}")
        else:
            self.turn_label.setText("Current Turn : -")

        self.score1_label.setText(f"{self.player_names[1]}: {self.scores[1]}")
        self.score2_label.setText(f"{self.player_names[2]}: {self.scores[2]}")

        self.round_label.setText(f"Round : {self.current_round}/{self.total_rounds}")

        self.size_label.setText(f"{self.brushSize}px")
        self.size_slider.setValue(self.brushSize)

    def set_brush_size(self, size):
        self.brushSize = size
        if hasattr(self, 'brush_status'):
            self.brush_status.setText(f"Brush: {self.brushSize}px")
        if hasattr(self, 'size_label'):
            self.size_label.setText(f"{self.brushSize}px")

    def set_brush_color(self, color):
        if color == QColorDialog:
            self.open_color_picker()
            return

        self.brushColor = color
        #Associate colors with names for combo box synchronization
        color_names = {
            Qt.GlobalColor.black: "black",
            Qt.GlobalColor.red: "red",
            Qt.GlobalColor.green: "green",
            Qt.GlobalColor.blue: "blue",
            Qt.GlobalColor.yellow: "yellow",
            Qt.GlobalColor.magenta: "magenta",
            Qt.GlobalColor.cyan: "cyan",
            Qt.GlobalColor.white: "white",
        }
        self.color_combo.setCurrentText(color_names.get(color, "black"))

    def set_brush_color_from_combo(self, color_name):
        if color_name == "Custom":
            self.open_color_picker()
            return

        color_map = {
            "black": Qt.GlobalColor.black,
            "red": Qt.GlobalColor.red,
            "green": Qt.GlobalColor.green,
            "blue": Qt.GlobalColor.blue,
            "yellow": Qt.GlobalColor.yellow,
            "magenta": Qt.GlobalColor.magenta,
            "cyan": Qt.GlobalColor.cyan,
            "white": Qt.GlobalColor.white,
        }
        self.brushColor = color_map.get(color_name.lower(), Qt.GlobalColor.black)

    def open_color_picker(self):
        color = QColorDialog.getColor(self.brushColor, None, "Choose Color")

        if color.isValid():
            self.brushColor = color
            self.status_bar.showMessage("Custom color selected")
            self.update_color_button_preview(color)

    def update_color_button_preview(self, color):
        style = f"""
                QPushButton {{
                    background-color: {color.name()};
                }}              
                """
        self.color_picker_button.setStyleSheet(style)

    def save_undo_state(self):
        if len(self.undo_stack) > 20: #19 states maximum
            self.undo_stack.pop(0)
        self.undo_stack.append(self.image.copy())
        self.redo_stack.clear() #clear redo stack when new action is performed

    def undo(self):
        if self.undo_stack:
            self.redo_stack.append(self.image.copy())
            self.image = self.undo_stack.pop()
            self.update()

    def redo(self):
        if self.redo_stack:
            self.undo_stack.append(self.image.copy())
            self.image = self.redo_stack.pop()
            self.update()

    # slots
    def save(self):
        filePath, _ = QFileDialog.getSaveFileName(self, "Save Image", "",
                                                  "PNG(*.png);;JPG(*.jpg *.jpeg);;All Files (*.*)")
        if filePath == "":
            return
        self.image.save(filePath)

    def clear(self):
        self.image.fill(
            Qt.GlobalColor.white)  # fill the image with white, documentation: https://doc.qt.io/qt-6/qimage.html#fill-2
        self.update()  # call the update method of the widget which calls the paintEvent of this class

    #Get a random word from the list read from file
    def getWord(self):
        randomWord = random.choice(self.wordList)
        print(randomWord)
        return randomWord

    #read word list from file
    def getList(self, mode):
        with open(mode + 'mode.txt') as csv_file:
            csv_reader = csv.reader(csv_file, delimiter=',')
            line_count = 0
            for row in csv_reader:
                #print(row)
                self.wordList = row
                line_count += 1
            print(f'Processed {line_count} lines.')

    # open a file
    def open(self):
        filePath, _ = QFileDialog.getOpenFileName(self, "Open Image", "",
                                                  "PNG(*.png);;JPG(*.jpg *.jpeg);;All Files (*.*)")
        if filePath == "":  # if not file is selected exit
            return
        with open(filePath, 'rb') as f:  # open the file in binary mode for reading
            content = f.read()  # read the file
        self.image.loadFromData(content)  # load the data into the file
        width = self.width()  # get the width of the current QImage in your application
        height = self.height()  # get the height of the current QImage in your application
        self.image = self.image.scaled(width, height)  # scale the image from file and put it in your QImage
        self.update()  # call the update method of the widget which calls the paintEvent of this class


# this code will be executed if it is the main module but not if the module is imported
#  https://stackoverflow.com/questions/419163/what-does-if-name-main-do

if __name__ == '__main__':
    app = QApplication(sys.argv)

    # mac only - the OS sets icons to 'hidden' by default otherwise:
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = PictionaryGame()
    window.show()
    sys.exit(app.exec())

