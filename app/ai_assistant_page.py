from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QFrame,
    QMessageBox,
)

from backend.ai_assistant import ParkVisionAssistant


class AIAssistantPage(QWidget):

    def __init__(self):
        super().__init__()

        self.assistant = ParkVisionAssistant()

        self.setStyleSheet("""
            QWidget {
                background-color: #f5f7fb;
                color: #1e293b;
                font-family: Segoe UI;
                font-size: 14px;
            }

            QLabel#pageTitle {
                font-size: 25px;
                font-weight: 700;
                color: #14213d;
            }

            QLabel#subtitle {
                color: #64748b;
                font-size: 13px;
            }

            QFrame#chatCard {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
            }

            QTextEdit#chatDisplay {
                background-color: white;
                border: none;
                padding: 12px;
                color: #1e293b;
                font-size: 14px;
            }

            QLineEdit#questionInput {
                background-color: white;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                color: #1e293b;
            }

            QLineEdit#questionInput:focus {
                border: 1px solid #2563eb;
            }

            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 11px 20px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #1d4ed8;
            }

            QPushButton#clearButton {
                background-color: #e2e8f0;
                color: #334155;
            }

            QPushButton#clearButton:hover {
                background-color: #cbd5e1;
            }

            QPushButton#suggestionButton {
                background-color: white;
                color: #334155;
                border: 1px solid #cbd5e1;
                padding: 9px 12px;
                font-weight: 500;
            }

            QPushButton#suggestionButton:hover {
                background-color: #eff6ff;
                border: 1px solid #2563eb;
            }
        """)

        self.setup_ui()
        self.add_welcome_message()

    # ==================================================
    # USER INTERFACE
    # ==================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 22, 25, 22)
        main_layout.setSpacing(15)

        # Header

        header_layout = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("AI Assistant")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Ask questions about parking, traffic, road damage "
            "and repair operations."
        )
        subtitle.setObjectName("subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        clear_button = QPushButton("Clear Chat")
        clear_button.setObjectName("clearButton")
        clear_button.clicked.connect(self.clear_chat)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        header_layout.addWidget(clear_button)

        main_layout.addLayout(header_layout)

        # Chat container

        chat_card = QFrame()
        chat_card.setObjectName("chatCard")

        chat_layout = QVBoxLayout(chat_card)
        chat_layout.setContentsMargins(12, 12, 12, 12)

        self.chat_display = QTextEdit()
        self.chat_display.setObjectName("chatDisplay")
        self.chat_display.setReadOnly(True)

        chat_layout.addWidget(self.chat_display)

        main_layout.addWidget(chat_card, 1)

        # Suggested questions

        suggestion_title = QLabel("Suggested Questions")
        suggestion_title.setStyleSheet(
            "font-weight: 600; color: #334155;"
        )

        main_layout.addWidget(suggestion_title)

        suggestions_layout = QHBoxLayout()
        suggestions_layout.setSpacing(8)

        suggestions = [
            "Show parking information",
            "How many vehicles were detected?",
            "Show road damage summary",
            "Show road repair status",
        ]

        for question in suggestions:

            button = QPushButton(question)
            button.setObjectName("suggestionButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, q=question: self.ask_question(q)
            )

            suggestions_layout.addWidget(button)

        main_layout.addLayout(suggestions_layout)

        # Input section

        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        self.question_input = QLineEdit()
        self.question_input.setObjectName("questionInput")
        self.question_input.setPlaceholderText(
            "Type your question here..."
        )

        self.question_input.returnPressed.connect(self.send_message)

        send_button = QPushButton("Send")
        send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        send_button.clicked.connect(self.send_message)

        input_layout.addWidget(self.question_input, 1)
        input_layout.addWidget(send_button)

        main_layout.addLayout(input_layout)

        # Footer

        footer = QLabel(
            "ParkVision-AI | Data-aware local assistant"
        )

        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet(
            "color: #94a3b8; font-size: 11px;"
        )

        main_layout.addWidget(footer)

    # ==================================================
    # WELCOME MESSAGE
    # ==================================================

    def add_welcome_message(self):

        self.add_message(
            "ParkVision-AI Assistant",
            "Hello! Welcome to ParkVision-AI.\n\n"
            "I can help you retrieve information about:\n"
            "• Smart parking availability\n"
            "• Traffic vehicle counts and congestion\n"
            "• Road pothole and crack detection\n"
            "• Road repair assignments and verification\n"
            "• Overall project statistics\n\n"
            "What would you like to know?",
            "assistant"
        )

    # ==================================================
    # DISPLAY MESSAGES
    # ==================================================

    def add_message(self, sender, message, message_type):

        if message_type == "user":

            color = "#dbeafe"
            alignment = "right"
            sender_color = "#1d4ed8"

        else:

            color = "#f1f5f9"
            alignment = "left"
            sender_color = "#0f172a"

        formatted_message = (
            f'<div align="{alignment}" style="margin: 12px 5px;">'
            f'<div style="color:{sender_color}; '
            f'font-weight:700; margin-bottom:5px;">'
            f'{sender}</div>'
            f'<div style="background-color:{color}; '
            f'padding:12px; border-radius:10px; '
            f'white-space:pre-wrap; display:inline-block;">'
            f'{message.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(chr(10), "<br>")}'
            f'</div></div>'
        )

        self.chat_display.append(formatted_message)

        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    # ==================================================
    # SEND MESSAGE
    # ==================================================

    def send_message(self):

        question = self.question_input.text().strip()

        if not question:
            return

        self.ask_question(question)

    # ==================================================
    # ASK ASSISTANT
    # ==================================================

    def ask_question(self, question):

        question = question.strip()

        if not question:
            return

        self.add_message(
            "You",
            question,
            "user"
        )

        self.question_input.clear()

        try:

            response = self.assistant.answer(question)

            self.add_message(
                "ParkVision-AI Assistant",
                response,
                "assistant"
            )

        except Exception as error:

            self.add_message(
                "ParkVision-AI Assistant",
                f"Unable to process your question: {error}",
                "assistant"
            )

    # ==================================================
    # CLEAR CHAT
    # ==================================================

    def clear_chat(self):

        self.chat_display.clear()
        self.add_welcome_message()