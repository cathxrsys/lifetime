#!/usr/bin/env python3
"""
Life Clock — Часы Жизни
Показывает текущее положение в жизни как время на циферблате:
  00:00 = рождение, 23:59:59 = конец жизни
"""

import tkinter as tk
from tkinter import messagebox
import datetime
import math


# ──────────────────────────────────────────────
#  Цветовая палитра (ultra-dark)
# ──────────────────────────────────────────────
BG        = "#06060d"   # почти чёрный фон
PANEL     = "#0c0c18"   # панель чуть светлее
ACCENT    = "#e94560"   # красный акцент
TEXT      = "#e0e0f0"   # основной текст
SUBTEXT   = "#50506a"   # приглушённый текст
CLOCK_BG  = "#040409"   # лицо циферблата
TICK_MAIN = "#9090b0"   # основные деления
TICK_SUB  = "#1e1e2e"   # вспомогательные деления
GLOW1     = "#2a0a18"   # внешнее свечение (дальнее)
GLOW2     = "#1a0510"   # внешнее свечение (ближнее)


class LifeClock:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Часы Жизни")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.birth_date: datetime.date | None = None
        self.max_age: int = 70
        self._clock_job: str | None = None  # after() handle

        self._show_input()
        self.root.mainloop()

    # ──────────────────────────────────────────
    #  Экран ввода данных
    # ──────────────────────────────────────────
    def _show_input(self) -> None:
        self._cancel_clock()
        self._clear()
        self.root.geometry("420x380")

        frame = tk.Frame(self.root, bg=BG, padx=35, pady=25)
        frame.pack(expand=True, fill="both")

        tk.Label(frame, text="⏳  Часы Жизни",
                 font=("Helvetica", 24, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(0, 6))

        tk.Label(frame,
                 text="Узнайте, сколько «времени» показывают\nваши часы жизни прямо сейчас",
                 font=("Helvetica", 10), bg=BG, fg=SUBTEXT,
                 justify="center").pack(pady=(0, 22))

        # ── Дата рождения ──
        tk.Label(frame, text="Дата рождения",
                 font=("Helvetica", 11), bg=BG, fg=TEXT,
                 anchor="w").pack(fill="x")

        row = tk.Frame(frame, bg=BG)
        row.pack(fill="x", pady=(4, 14))

        entry_kw = dict(font=("Helvetica", 13), bg=PANEL, fg=TEXT,
                        insertbackground=TEXT, relief="flat",
                        highlightthickness=1, highlightbackground="#2a2a4e",
                        highlightcolor=ACCENT, bd=4)

        self._day   = tk.StringVar(value="01")
        self._month = tk.StringVar(value="01")
        self._year  = tk.StringVar(value="1990")

        tk.Entry(row, textvariable=self._day,   width=4,  **entry_kw).pack(side="left")
        tk.Label(row, text=".", bg=BG, fg=SUBTEXT,
                 font=("Helvetica", 16)).pack(side="left", padx=2)
        tk.Entry(row, textvariable=self._month, width=4,  **entry_kw).pack(side="left")
        tk.Label(row, text=".", bg=BG, fg=SUBTEXT,
                 font=("Helvetica", 16)).pack(side="left", padx=2)
        tk.Entry(row, textvariable=self._year,  width=6,  **entry_kw).pack(side="left")
        tk.Label(row, text="  дд · мм · гггг", bg=BG, fg=TICK_SUB,
                 font=("Helvetica", 9)).pack(side="left")

        # ── Максимальный возраст ──
        tk.Label(frame, text="До скольки лет планируете прожить",
                 font=("Helvetica", 11), bg=BG, fg=TEXT,
                 anchor="w").pack(fill="x")

        age_row = tk.Frame(frame, bg=BG)
        age_row.pack(fill="x", pady=(4, 20))

        self._max_age_var = tk.StringVar(value="70")
        tk.Entry(age_row, textvariable=self._max_age_var, width=6, **entry_kw).pack(side="left")
        tk.Label(age_row, text="  лет", bg=BG, fg=SUBTEXT,
                 font=("Helvetica", 10)).pack(side="left")

        # ── Кнопка ──
        btn = tk.Button(frame, text="Запустить часы  →",
                        font=("Helvetica", 13, "bold"),
                        bg=ACCENT, fg=TEXT, activebackground="#c73050",
                        activeforeground=TEXT, relief="flat", bd=0,
                        padx=20, pady=10, cursor="hand2",
                        command=self._on_start)
        btn.pack()

    # ──────────────────────────────────────────
    #  Экран с циферблатом
    # ──────────────────────────────────────────
    def _show_clock(self) -> None:
        self._clear()
        self.root.geometry("500x780")

        main = tk.Frame(self.root, bg=BG, padx=15, pady=10)
        main.pack(expand=True, fill="both")

        tk.Label(main, text="⏳  Часы Жизни",
                 font=("Helvetica", 17, "bold"),
                 bg=BG, fg=ACCENT).pack()

        # Подзаголовок: имя «дожить до»
        tk.Label(main,
                 text=f"Рождение: {self.birth_date.strftime('%d.%m.%Y')}  ·  "
                      f"Цель: {self.max_age} лет",
                 font=("Helvetica", 9), bg=BG, fg=SUBTEXT).pack(pady=(2, 6))

        # Циферблат
        self._canvas = tk.Canvas(main, width=400, height=400,
                                 bg=BG, highlightthickness=0)
        self._canvas.pack()

        # Цифровые часы
        self._digital = tk.Label(main, text="00:00:00",
                                 font=("Courier", 30, "bold"),
                                 bg=BG, fg=ACCENT)
        self._digital.pack(pady=(6, 0))

        # Панель статистики
        panel = tk.Frame(main, bg=PANEL, bd=0)
        panel.pack(fill="x", padx=10, pady=8, ipady=6)

        lbl_kw = dict(bg=PANEL, fg=SUBTEXT, font=("Helvetica", 10))
        self._lbl_age  = tk.Label(panel, **lbl_kw); self._lbl_age.pack(pady=2)
        self._lbl_pct  = tk.Label(panel, **lbl_kw); self._lbl_pct.pack(pady=1)
        self._lbl_left = tk.Label(panel, **lbl_kw); self._lbl_left.pack(pady=(1, 4))

        # ── Разделитель ──
        tk.Label(panel, text="─" * 52,
                 bg=PANEL, fg="#181828", font=("Courier", 8)).pack(pady=(2, 0))
        tk.Label(panel, text="стоимость единицы времени жизни",
                 bg=PANEL, fg="#303048", font=("Helvetica", 8)).pack(pady=(1, 3))

        # Рассчитываем один раз — зависит только от max_age
        birth_dt  = datetime.datetime(
            self.birth_date.year, self.birth_date.month, self.birth_date.day)
        death_dt  = datetime.datetime(
            self.birth_date.year + self.max_age,
            self.birth_date.month, self.birth_date.day)
        total_sec = (death_dt - birth_dt).total_seconds()

        cost_kw = dict(bg=PANEL, fg="#5a7a9a", font=("Courier", 10))
        tk.Label(panel,
                 text=f"1 сек  жизни  ≡  {self._fmt_duration(total_sec / 86_400)}",
                 **cost_kw).pack(pady=1)
        tk.Label(panel,
                 text=f"1 мин  жизни  ≡  {self._fmt_duration(total_sec / 1_440)}",
                 **cost_kw).pack(pady=1)
        tk.Label(panel,
                 text=f"1 час  жизни  ≡  {self._fmt_duration(total_sec / 24)}",
                 **cost_kw).pack(pady=(1, 6))

        # Кнопка «назад»
        tk.Button(main, text="← Изменить данные",
                  font=("Helvetica", 9), bg=PANEL, fg=SUBTEXT,
                  activebackground="#1e2e4e", activeforeground=TEXT,
                  relief="flat", bd=0, padx=12, pady=5,
                  cursor="hand2", command=self._show_input).pack()

        self._tick()

    # ──────────────────────────────────────────
    #  Форматирование длительности
    # ──────────────────────────────────────────
    @staticmethod
    def _fmt_duration(sec: float) -> str:
        """Переводит секунды в читаемую строку (лет / дн. / ч. / мин. / сек.)."""
        sec = int(round(sec))
        years,   sec = divmod(sec, int(365.25 * 86_400))
        days,    sec = divmod(sec, 86_400)
        hours,   sec = divmod(sec, 3_600)
        minutes, sec = divmod(sec, 60)

        parts: list[str] = []
        if years:                               parts.append(f"{years} л.")
        if days:                                parts.append(f"{days} дн.")
        if hours:                               parts.append(f"{hours} ч.")
        if minutes and not years:               parts.append(f"{minutes} мин.")
        if sec     and not years and not days:  parts.append(f"{sec} сек.")
        return "  ".join(parts[:3]) if parts else "< 1 сек."

    # ──────────────────────────────────────────
    #  Расчёт «жизненного времени»
    # ──────────────────────────────────────────
    def _calc(self) -> tuple[int, int, int, float, float, float]:
        """
        Возвращает (hours, minutes, seconds, fraction, age_years, remaining_years).
        fraction ∈ [0, 1] — доля прожитой жизни.
        """
        now = datetime.datetime.now()
        birth_dt = datetime.datetime(
            self.birth_date.year,
            self.birth_date.month,
            self.birth_date.day,
        )
        # Дата «смерти» — тот же день и месяц, но через max_age лет
        death_dt = datetime.datetime(
            self.birth_date.year + self.max_age,
            self.birth_date.month,
            self.birth_date.day,
        )

        total_sec   = (death_dt - birth_dt).total_seconds()
        elapsed_sec = (now - birth_dt).total_seconds()
        elapsed_sec = max(0.0, min(elapsed_sec, total_sec))

        fraction    = elapsed_sec / total_sec
        day_sec     = fraction * 86_400          # 24 ч × 3600 с

        hours   = int(day_sec // 3600) % 24
        minutes = int((day_sec % 3600) // 60)
        seconds = int(day_sec % 60)

        age_years       = elapsed_sec / (365.25 * 86_400)
        remaining_years = self.max_age - age_years

        return hours, minutes, seconds, fraction, age_years, remaining_years

    # ──────────────────────────────────────────
    #  Рисование циферблата
    # ──────────────────────────────────────────
    def _draw_clock(self, h: int, m: int, s: int, fraction: float) -> None:
        cv = self._canvas
        cv.delete("all")

        cx = cy = 200
        R = 185

        # ── Внешнее свечение (имитация glow через концентрические кольца) ──
        glow_steps = [(18, GLOW1), (12, GLOW1), (7, GLOW2), (3, GLOW2)]
        for dr, color in glow_steps:
            cv.create_oval(cx - R - dr, cy - R - dr, cx + R + dr, cy + R + dr,
                           fill="", outline=color, width=2)

        # ── Фон циферблата ──
        cv.create_oval(cx - R, cy - R, cx + R, cy + R,
                       fill=CLOCK_BG, outline="#200010", width=2)

        # ── Тонкое внутреннее обрамление (имитация глубины) ──
        cv.create_oval(cx - R + 6, cy - R + 6, cx + R - 6, cy + R - 6,
                       fill="", outline="#120008", width=1)

        # ── Дуга прогресса (фон-трек) ──
        rp = R - 18
        cv.create_arc(cx - rp, cy - rp, cx + rp, cy + rp,
                      start=90, extent=-360,
                      style="arc", outline="#0e0e1e", width=12)

        # ── Дуга прогресса (цвет: зелёный → жёлтый → красный) ──
        if fraction > 0.001:
            ext = -fraction * 360
            t = fraction
            if t < 0.5:
                red   = int(220 * t * 2)
                green = 190
            else:
                red   = 220
                green = int(190 * (1 - (t - 0.5) * 2))
            blue  = 20
            arc_color = f"#{red:02x}{green:02x}{blue:02x}"
            cv.create_arc(cx - rp, cy - rp, cx + rp, cy + rp,
                          start=90, extent=ext,
                          style="arc", outline=arc_color, width=12)

        # ── Деления ──
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            if i % 5 == 0:
                r_out, r_in = R - 10, R - 28
                color, w = TICK_MAIN, 2
            else:
                r_out, r_in = R - 12, R - 20
                color, w = TICK_SUB, 1
            cv.create_line(
                cx + r_out * math.cos(angle), cy + r_out * math.sin(angle),
                cx + r_in  * math.cos(angle), cy + r_in  * math.sin(angle),
                fill=color, width=w,
            )

        # ── Цифры (12-часовые) ──
        for i in range(1, 13):
            angle = math.radians(i * 30 - 90)
            r_t = R - 46
            cv.create_text(
                cx + r_t * math.cos(angle),
                cy + r_t * math.sin(angle),
                text=str(i),
                font=("Helvetica", 11, "bold"),
                fill="#3a3a55",
            )

        # ── Метки рождение / смерть ──
        cv.create_text(cx, cy - R + 12, text="рождение",
                       font=("Helvetica", 7), fill="#1e4a38")
        cv.create_text(cx, cy - R + 24, text="смерть",
                       font=("Helvetica", 7), fill="#4a1e2a")

        # ── Часовая стрелка ──
        ha = math.radians((h % 12 + m / 60) * 30 - 90)
        cv.create_line(cx, cy,
                       cx + 100 * math.cos(ha),
                       cy + 100 * math.sin(ha),
                       fill="#b0b0c8", width=7, capstyle="round")

        # ── Минутная стрелка ──
        ma = math.radians((m + s / 60) * 6 - 90)
        cv.create_line(cx, cy,
                       cx + 138 * math.cos(ma),
                       cy + 138 * math.sin(ma),
                       fill="#606080", width=4, capstyle="round")

        # ── Секундная стрелка ──
        sa = math.radians(s * 6 - 90)
        cv.create_line(cx, cy,
                       cx + 155 * math.cos(sa),
                       cy + 155 * math.sin(sa),
                       fill=ACCENT, width=2, capstyle="round")

        # ── Центральная точка ──
        cv.create_oval(cx - 7, cy - 7, cx + 7, cy + 7,
                       fill="#200010", outline=ACCENT, width=2)
        cv.create_oval(cx - 2, cy - 2, cx + 2, cy + 2,
                       fill=ACCENT, outline="")

    # ──────────────────────────────────────────
    #  Периодическое обновление
    # ──────────────────────────────────────────
    def _tick(self) -> None:
        try:
            h, m, s, frac, age_y, rem_y = self._calc()
        except Exception:
            return

        self._draw_clock(h, m, s, frac)
        self._digital.config(text=f"{h:02d}:{m:02d}:{s:02d}")

        age_full  = int(age_y)
        age_mon   = int((age_y - age_full) * 12)
        self._lbl_age.config(
            text=f"Ваш возраст: {age_full} лет {age_mon} мес."
        )
        self._lbl_pct.config(
            text=f"Прожито: {frac * 100:.3f}%  жизни"
        )

        if rem_y > 0:
            rem_full = int(rem_y)
            rem_mon  = int((rem_y - rem_full) * 12)
            rem_days = int((rem_y * 365.25) % 365)
            self._lbl_left.config(
                text=f"Осталось: ~{rem_full} лет {rem_mon} мес.  ({rem_days} дней)"
            )
        else:
            self._lbl_left.config(text="⏰ Время истекло")

        self._clock_job = self.root.after(1000, self._tick)

    # ──────────────────────────────────────────
    #  Вспомогательные методы
    # ──────────────────────────────────────────
    def _on_start(self) -> None:
        try:
            day     = int(self._day.get())
            month   = int(self._month.get())
            year    = int(self._year.get())
            max_age = int(self._max_age_var.get())

            birth = datetime.date(year, month, day)

            if birth > datetime.date.today():
                raise ValueError("Дата рождения не может быть в будущем")
            if not (1 <= max_age <= 150):
                raise ValueError("Возраст должен быть от 1 до 150 лет")

            self.birth_date = birth
            self.max_age    = max_age
            self._show_clock()

        except ValueError as exc:
            messagebox.showerror("Ошибка ввода", str(exc), parent=self.root)

    def _cancel_clock(self) -> None:
        if self._clock_job is not None:
            self.root.after_cancel(self._clock_job)
            self._clock_job = None

    def _clear(self) -> None:
        for w in self.root.winfo_children():
            w.destroy()


if __name__ == "__main__":
    LifeClock()
