import threading
import time
import customtkinter as ctk
from src import live_client, memo_store, champion_data
from src.debug_log import log


class MatchView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self._running = True
        self._current_champ_ids: list = []
        self._setup_ui()
        self._start_polling()

    def _setup_ui(self):
        self.status_label = ctk.CTkLabel(
            self, text="ゲーム待機中... (3秒ごとに確認)",
            font=ctk.CTkFont(size=13)
        )
        self.status_label.pack(pady=14)

        opponent_section = ctk.CTkFrame(self)
        opponent_section.pack(fill="x", padx=20, pady=4)

        ctk.CTkLabel(
            opponent_section, text="相手チーム",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=8)

        self.champ_row = ctk.CTkFrame(opponent_section, fg_color="transparent")
        self.champ_row.pack(pady=8)

        # 初期プレースホルダー
        ctk.CTkLabel(
            self.champ_row,
            text="ゲームが開始されると相手チームが表示されます",
            text_color="gray"
        ).pack()

        memo_section = ctk.CTkFrame(self)
        memo_section.pack(fill="both", expand=True, padx=20, pady=10)

        self.memo_title = ctk.CTkLabel(
            memo_section, text="チャンピオンを選択してください",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.memo_title.pack(pady=8)

        self.memo_text = ctk.CTkTextbox(memo_section, state="disabled", wrap="word")
        self.memo_text.pack(fill="both", expand=True, padx=8, pady=8)

    def _start_polling(self):
        threading.Thread(target=self._poll_loop, daemon=True).start()

    def _poll_loop(self):
        while self._running:
            opponents = live_client.get_opponents()
            if opponents:
                for p in opponents:
                    name = p.get("championName", "")
                    if name:
                        cid = champion_data.get_champion_id_from_name(name)
                        champion_data.download_champion_icon(cid)
            try:
                self.after(0, self._update_ui, opponents)
            except Exception:
                pass
            time.sleep(3)

    def _update_ui(self, opponents):
        if opponents is None:
            self.status_label.configure(text="ゲーム待機中... (3秒ごとに確認)")
            new_ids = []
        else:
            self.status_label.configure(
                text=f"試合中 — 相手チーム {len(opponents)} 人"
            )
            new_ids = [
                champion_data.get_champion_id_from_name(p.get("championName", ""))
                for p in opponents
            ]

        if new_ids != self._current_champ_ids:
            self._current_champ_ids = new_ids
            self._render_champions(opponents or [])

    def _render_champions(self, opponents: list):
        for w in self.champ_row.winfo_children():
            w.destroy()

        if not opponents:
            ctk.CTkLabel(
                self.champ_row,
                text="ゲームが開始されると相手チームが表示されます",
                text_color="gray"
            ).pack()
            return

        for p in opponents:
            name = p.get("championName", "Unknown")
            summoner = p.get("summonerName", "")
            # 英語・日本語どちらのクライアント言語でも name_en に正規化
            name_en = champion_data.get_name_en(name)
            cid = champion_data.get_champion_id_from_name(name)
            memo_key = name_en  # memo_editor は name_en で保存しているため一致する

            frame = ctk.CTkFrame(self.champ_row, fg_color="transparent")
            frame.pack(side="left", padx=8)

            icon_img = champion_data.load_champion_icon(cid, size=64)
            if icon_img:
                ctk_img = ctk.CTkImage(
                    light_image=icon_img, dark_image=icon_img, size=(64, 64)
                )
                btn = ctk.CTkButton(
                    frame, image=ctk_img, text=name,
                    compound="top", width=96, height=104,
                    font=ctk.CTkFont(size=11),
                    command=lambda k=memo_key, n=name: self._select(k, n)
                )
            else:
                btn = ctk.CTkButton(
                    frame, text=name, width=96, height=64,
                    font=ctk.CTkFont(size=11),
                    command=lambda k=memo_key, n=name: self._select(k, n)
                )
            btn.pack()

            ctk.CTkLabel(
                frame, text=summoner,
                font=ctk.CTkFont(size=9), wraplength=96,
                text_color="gray"
            ).pack(pady=2)

    def _select(self, memo_key: str, display_name: str):
        log(f"match_view._select: memo_key={repr(memo_key)}")
        memo = memo_store.get_memo(memo_key)
        self.memo_title.configure(text=f"{display_name} のメモ")
        self.memo_text.configure(state="normal")
        self.memo_text.delete("1.0", "end")
        self.memo_text.insert(
            "1.0",
            memo if memo else "メモがありません。「メモ編集」タブから追加できます。"
        )
        self.memo_text.configure(state="disabled")

    def stop(self):
        self._running = False
