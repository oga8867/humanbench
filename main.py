import tkinter as tk
from tkinter import ttk
import time
import random
import csv
import os
from datetime import datetime

RECORDS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "records.csv"
)


class ReactionTestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("반응속도 테스트")
        self.root.geometry("440x400")
        self.root.resizable(False, False)

        self.state = "idle"          # idle | waiting | ready | done
        self.start_time = None
        self.after_id = None

        self.label = tk.Label(root, text="시작하려면 버튼을 누르세요",
                              font=("Arial", 16), wraplength=400)
        self.label.pack(pady=(35, 20))

        self.button = tk.Button(root, text="시작", font=("Arial", 14),
                                width=22, height=2, command=self.start_test)
        self.button.pack()

        self.stats_label = tk.Label(root, text="", font=("Arial", 10),
                                    fg="gray30", justify="center")
        self.stats_label.pack(pady=(28, 12))

        self.history_button = tk.Button(root, text="기록 보기",
                                        font=("Arial", 11),
                                        command=self.show_history)
        self.history_button.pack()

        self.update_stats()

    def start_test(self):
        self.state = "waiting"
        self.label.config(text="초록색이 되면 클릭하세요!", fg="black")
        self.button.config(text="대기 중...", bg="lightgray",
                           command=self.false_start)
        delay = random.randint(2000, 5000)
        self.after_id = self.root.after(delay, self.show_click_prompt)

    def show_click_prompt(self):
        self.after_id = None
        self.state = "ready"
        self.start_time = time.time()
        self.label.config(text="지금 클릭!", fg="green")
        self.button.config(text="클릭!", bg="lightgreen",
                           command=self.record_reaction)

    def record_reaction(self):
        if self.state != "ready":
            return
        reaction_ms = int((time.time() - self.start_time) * 1000)
        self.state = "done"
        self.label.config(text=f"반응속도: {reaction_ms}ms", fg="blue")
        self.button.config(text="다시 시작", bg="SystemButtonFace",
                           command=self.start_test)
        self.save_record(reaction_ms)
        self.update_stats()

    def false_start(self):
        if self.state != "waiting":
            return
        # 초록색 신호 전이라 예약된 콜백을 취소한다
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.state = "done"
        self.label.config(text="너무 빨리 클릭했어요! 부정출발", fg="red")
        self.button.config(text="다시 시작", bg="SystemButtonFace",
                           command=self.start_test)

    def save_record(self, reaction_ms):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        write_header = (not os.path.exists(RECORDS_FILE)
                        or os.path.getsize(RECORDS_FILE) == 0)
        with open(RECORDS_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(["timestamp", "reaction_ms"])
            writer.writerow([timestamp, reaction_ms])

    def load_records(self):
        records = []
        if not os.path.exists(RECORDS_FILE):
            return records
        with open(RECORDS_FILE, "r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    records.append({
                        "timestamp": row["timestamp"],
                        "reaction_ms": int(row["reaction_ms"]),
                    })
                except (KeyError, ValueError, TypeError):
                    continue
        return records

    def update_stats(self):
        records = self.load_records()
        if not records:
            self.stats_label.config(text="아직 저장된 기록이 없습니다")
            return
        times = [r["reaction_ms"] for r in records]
        avg = sum(times) // len(times)
        self.stats_label.config(
            text=f"시도 {len(times)}회      평균 {avg}ms\n"
                 f"최고 {min(times)}ms      최저 {max(times)}ms"
        )

    def show_history(self):
        records = self.load_records()
        win = tk.Toplevel(self.root)
        win.title("기록 히스토리")
        win.geometry("380x420")

        if not records:
            tk.Label(win, text="저장된 기록이 없습니다",
                     font=("Arial", 12)).pack(pady=40)
            return

        tk.Label(win, text=f"전체 기록 ({len(records)}회)",
                 font=("Arial", 13, "bold")).pack(pady=12)

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 12))

        columns = ("no", "timestamp", "reaction")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        tree.heading("no", text="#")
        tree.heading("timestamp", text="일시")
        tree.heading("reaction", text="반응속도(ms)")
        tree.column("no", width=45, anchor="center")
        tree.column("timestamp", width=175, anchor="center")
        tree.column("reaction", width=110, anchor="center")
        tree.tag_configure("best", background="#d9f2d9")

        best = min(r["reaction_ms"] for r in records)
        for no, r in reversed(list(enumerate(records, start=1))):
            tag = "best" if r["reaction_ms"] == best else ""
            tree.insert("", "end",
                        values=(no, r["timestamp"], r["reaction_ms"]),
                        tags=(tag,))

        scrollbar = ttk.Scrollbar(frame, orient="vertical",
                                  command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")


if __name__ == "__main__":
    root = tk.Tk()
    app = ReactionTestApp(root)
    root.mainloop()
