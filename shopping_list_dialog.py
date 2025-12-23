from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton, QHBoxLayout, QFileDialog, QMessageBox, QApplication
from PyQt6.QtCore import Qt

class ShoppingListDialog(QDialog):
    """
    Dialog to display the generated shopping list.
    """
    def __init__(self, data: dict, unit_system: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Shopping List ({unit_system})")
        self.resize(500, 600)
        
        layout = QVBoxLayout(self)
        
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        layout.addWidget(self.text_area)
        
        # Format Text
        aggregated = data.get('aggregated', {})
        others = data.get('others', [])
        
        html = "<h2>Shopping List</h2>"
        self.plain_text = "SHOPPING LIST\n=============\n\n"
        
        if aggregated:
            html += "<h3>Ingredients</h3><ul>"
            self.plain_text += "INGREDIENTS:\n"
            # Sort by name
            for name in sorted(aggregated.keys()):
                # Format: Name: 500 g, 2 cups (if mixed units)
                units_dict = aggregated[name]
                qty_strs = []
                for unit, qty in units_dict.items():
                    qty_strs.append(f"{qty:.2f} {unit}".strip())
                
                line_str = f"{name.title()}: {', '.join(qty_strs)}"
                line = f"<li><b>{name.title()}</b>: {', '.join(qty_strs)}</li>"
                html += line
                self.plain_text += f"- {line_str}\n"
            html += "</ul>"
            self.plain_text += "\n"
            
        if others:
            html += "<h3>Other Items (Unparseable)</h3><ul>"
            self.plain_text += "OTHER ITEMS:\n"
            for item in others:
                html += f"<li>{item}</li>"
                self.plain_text += f"- {item}\n"
            html += "</ul>"
            
        self.text_area.setHtml(html)
        
        # Export Buttons
        btn_layout = QHBoxLayout()
        
        btn_copy = QPushButton("Copy to Clipboard")
        btn_copy.clicked.connect(self.copy_to_clipboard)
        btn_layout.addWidget(btn_copy)
        
        btn_save = QPushButton("Save to Text File")
        btn_save.clicked.connect(self.save_to_file)
        btn_layout.addWidget(btn_save)
        
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)
        
        layout.addLayout(btn_layout)

    def copy_to_clipboard(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.plain_text)
        QMessageBox.information(self, "Copied", "Shopping list copied to clipboard!")

    def save_to_file(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Save Shopping List", "shopping_list.txt", "Text Files (*.txt)")
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(self.plain_text)
                QMessageBox.information(self, "Saved", f"Shopping list saved to {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not save file: {e}")
