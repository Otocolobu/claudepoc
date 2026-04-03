import customtkinter as ctk
from src.ui.match_view import MatchView
from src.ui.memo_editor import MemoEditor

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("LoL 攻略メモ")
        self.geometry("960x640")
        self.minsize(800, 520)
        self._setup_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_ui(self):
        self.sidebar = ctk.CTkFrame(self, width=140, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar, text="LoL\n攻略メモ",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=24)

        self.btn_match = ctk.CTkButton(
            self.sidebar, text="試合中",
            command=self.show_match_view
        )
        self.btn_match.pack(pady=6, padx=12)

        self.btn_editor = ctk.CTkButton(
            self.sidebar, text="メモ編集",
            command=self.show_memo_editor
        )
        self.btn_editor.pack(pady=6, padx=12)

        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.pack(side="left", fill="both", expand=True)

        self.match_view = MatchView(self.content)
        self.memo_editor = MemoEditor(self.content)

        self.show_match_view()

    def show_match_view(self):
        self.memo_editor.pack_forget()
        self.match_view.pack(fill="both", expand=True)

    def show_memo_editor(self):
        self.match_view.pack_forget()
        self.memo_editor.pack(fill="both", expand=True)
        self.memo_editor.on_show()

    def _on_close(self):
        self.match_view.stop()
        self.destroy()
