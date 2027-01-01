from PyQt6.QtGui import (
    QSyntaxHighlighter,
    QTextCharFormat,
    QColor,
    QFont
)


class LogHighlighter(QSyntaxHighlighter):

    def __init__(self, document):

        super().__init__(document)

    def highlightBlock(self, text):

        message = text.lower()

        color = "#CBD5E1"
        bold = False

        # Critical events
        if any(word in message for word in [
            "crash detected",
            "restart limit reached",
            "error",
            "restart failed"
        ]):

            color = "#EF4444"
            bold = True

        # Simulation events
        elif any(word in message for word in [
            "simulation",
            "simulating"
        ]):

            color = "#C084FC"

        # Resource warnings
        elif any(word in message for word in [
            "high cpu",
            "high ram",
            "exceeded memory"
        ]):

            color = "#FACC15"
            bold = True

        # Pending recovery
        elif any(word in message for word in [
            "restart scheduled",
            "restart attempts",
            "disabled"
        ]):

            color = "#FB923C"

        # Successful recovery
        elif any(word in message for word in [
            "restarted",
            "cpu recovery",
            "successfully",
            "enabled",
            "priority reduced"
        ]):

            color = "#4ADE80"
            bold = True

        # Monitoring information
        elif any(word in message for word in [
            "monitoring",
            "initialized",
            "threshold",
            "restart delay"
        ]):

            color = "#38BDF8"

        formatting = QTextCharFormat()

        formatting.setForeground(QColor(color))

        if bold:

            formatting.setFontWeight(
                QFont.Weight.Bold
            )

        self.setFormat(
            0,
            len(text),
            formatting
        )
