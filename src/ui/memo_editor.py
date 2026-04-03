import threading
import customtkinter as ctk
from src import memo_store, champion_data
from src.debug_log import log


class MemoEditor(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self._champions: dict = {}
        self._selected_id: str | None = None   # Data Dragon ID (リスト選択用)
        self._selected_key: str | None = None  # メモ保存/検索キー (name_en)
        self._setup_ui()
        self._load_champions_async()

    def _setup_ui(self):
        # 左パネル: チャンピオン一覧
        self.left = ctk.CTkFrame(self, width=220)
        self.left.pack(side="left", fill="y", padx=8, pady=8)
        self.left.pack_propagate(False)

        ctk.CTkLabel(
            self.left, text="チャンピオン",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=8)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self._on_search)
        ctk.CTkEntry(
            self.left, placeholder_text="検索...",
            textvariable=self.search_var
        ).pack(padx=8, pady=4, fill="x")

        self.list_frame = ctk.CTkScrollableFrame(self.left)
        self.list_frame.pack(fill="both", expand=True, padx=4, pady=4)

        self.loading_label = ctk.CTkLabel(
            self.list_frame, text="読み込み中...", text_color="gray"
        )
        self.loading_label.pack(pady=20)

        # 右パネル: メモ編集
        self.right = ctk.CTkFrame(self)
        self.right.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.title_label = ctk.CTkLabel(
            self.right, text="チャンピオンを選択してください",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.title_label.pack(pady=12)

        self.textbox = ctk.CTkTextbox(self.right, wrap="word", state="disabled")
        self.textbox.pack(fill="both", expand=True, padx=12, pady=4)

        btn_row = ctk.CTkFrame(self.right, fg_color="transparent")
        btn_row.pack(pady=8)

        self.save_btn = ctk.CTkButton(
            btn_row, text="保存", state="disabled",
            command=self._save
        )
        self.save_btn.pack(side="left", padx=4)

        self.status_label = ctk.CTkLabel(btn_row, text="", font=ctk.CTkFont(size=11))
        self.status_label.pack(side="left", padx=8)

    def _load_champions_async(self):
        def load():
            champs = champion_data.get_all_champions()
            self.after(0, self._on_champions_loaded, champs)
        threading.Thread(target=load, daemon=True).start()

    def _on_champions_loaded(self, champs: dict):
        self._champions = champs
        if hasattr(self, "loading_label") and self.loading_label.winfo_exists():
            self.loading_label.destroy()

        if not champs:
            ctk.CTkLabel(
                self.list_frame,
                text="読み込み失敗\nネット接続を確認して\n再起動してください",
                wraplength=180, text_color="gray"
            ).pack(pady=20)
            return

        self._render_list(self._sorted_ids())

    def _sorted_ids(self) -> list:
        return sorted(
            self._champions.keys(),
            key=lambda cid: self._champions[cid].get("name_ja", cid)
        )

    def _render_list(self, champ_ids: list):
        for w in self.list_frame.winfo_children():
            w.destroy()

        for cid in champ_ids:
            info = self._champions.get(cid, {})
            name = info.get("name_ja", cid)
            btn = ctk.CTkButton(
                self.list_frame, text=name, anchor="w",
                fg_color="transparent",
                hover_color=("gray70", "gray35"),
                command=lambda c=cid: self._select(c)
            )
            btn.pack(fill="x", pady=1)

    def _on_search(self, *_):
        query = self.search_var.get().lower()
        if not query:
            self._render_list(self._sorted_ids())
            return
        filtered = [
            cid for cid, info in self._champions.items()
            if query in info.get("name_ja", "").lower()
            or query in info.get("name_en", "").lower()
            or query in cid.lower()
        ]
        filtered.sort(key=lambda c: self._champions[c].get("name_ja", c))
        self._render_list(filtered)

    def _select(self, champion_id: str):
        self._selected_id = champion_id
        info = self._champions.get(champion_id, {})
        name_ja = info.get("name_ja", champion_id)
        name_en = info.get("name_en", champion_id)

        # メモキーは英語表示名 (Live Client の championName と一致)
        self._selected_key = name_en

        self.title_label.configure(text=f"{name_ja}  ({name_en})")
        memo = memo_store.get_memo(self._selected_key)

        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.insert("1.0", memo)

        self.save_btn.configure(state="normal")
        self.status_label.configure(text="")

    def _save(self):
        if not self._selected_key:
            return
        memo = self.textbox.get("1.0", "end-1c")
        log(f"memo_editor._save: key={repr(self._selected_key)}")
        memo_store.save_memo(self._selected_key, memo)
        self.status_label.configure(
            text="保存しました ✓",
            text_color=("#2d8a2d", "#4CAF50")
        )
        self.after(2500, lambda: self.status_label.configure(text=""))

    def on_show(self):
        """このビューが表示されたときに呼ばれる。"""
        if not self._champions:
            self._load_champions_async()
        if self._selected_id:
            self._select(self._selected_id)
