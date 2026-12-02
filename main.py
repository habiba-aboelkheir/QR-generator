from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

from qr_logic import create_qr_image, save_qr_image


TRANSLATIONS = {
    "en": {
        "window_title": "SnapQR — Cosmos UI",
        "brand_sub": "COSMOS DARK STUDIO",
        "input_label": "Enter Link or Text",
        "placeholder": "https://github.com",
        "color_label": "QR Color Style",
        "presets": {
            "sky": "Sky Glow",
            "cobalt": "Deep Cobalt",
            "ice": "Ice Cyan",
            "slate": "Midnight Slate",
        },
        "generate_btn": "Generate QR",
        "save_btn": "Save PNG",
        "preview_title": "Live Preview",
        "preview_empty": "Your QR code will appear here",
        "status_ready": "Ready to generate your QR code",
        "status_generated": "QR code generated successfully",
        "status_empty": "Please enter a link or text first",
        "status_no_qr": "Generate a QR code before saving",
        "status_saved": "Saved as {filename}",
        "status_error": "Could not generate QR code",
    },
    "ar": {
        "window_title": "SnapQR — واجهة كوزموس",
        "brand_sub": "تصميم نيلي وسماوي داكن",
        "input_label": "أدخل الرابط أو النص",
        "placeholder": "https://github.com",
        "color_label": "نمط لون الكود",
        "presets": {
            "sky": "سماوي متوهج",
            "cobalt": "نيلي عميق",
            "ice": "أزرق جليدي",
            "slate": "رمادي داكن",
        },
        "generate_btn": "توليد الكود",
        "save_btn": "حفظ PNG",
        "preview_title": "معاينة فورية",
        "preview_empty": "سيظهر رمز QR هنا",
        "status_ready": "جاهز لتوليد رمز QR الخاص بك",
        "status_generated": "تم توليد رمز QR بنجاح",
        "status_empty": "يرجى إدخال رابط أو نص أولًا",
        "status_no_qr": "قم بتوليد رمز QR قبل الحفظ",
        "status_saved": "تم الحفظ باسم {filename}",
        "status_error": "تعذر توليد رمز QR",
    },
}


COLOR_PRESETS = [
    {"key": "sky", "qr_fg": "#38BDF8", "qr_bg": "#0A192F", "swatch": "#38BDF8"},
    {"key": "cobalt", "qr_fg": "#60A5FA", "qr_bg": "#081426", "swatch": "#2563EB"},
    {"key": "ice", "qr_fg": "#A5F3FC", "qr_bg": "#091A2E", "swatch": "#67E8F9"},
    {"key": "slate", "qr_fg": "#CBD5E1", "qr_bg": "#0B1524", "swatch": "#475569"},
]


class CosmosQRApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.geometry("820x470")
        self.root.minsize(760, 440)

        # Cosmos palette: deep navy, sky cyan, cobalt blue
        self.bg_main = "#060D1A"
        self.bg_card = "#0B162B"
        self.bg_surface = "#0F203D"
        self.bg_input = "#071224"
        self.border_subtle = "#19335E"
        self.border_glow = "#38BDF8"
        self.accent_primary = "#2563EB"
        self.accent_hover = "#3B82F6"
        self.accent_cyan = "#38BDF8"
        self.text_primary = "#F1F5F9"
        self.text_secondary = "#94A3B8"
        self.text_muted = "#64748B"
        self.success_color = "#38BDF8"
        self.error_color = "#F87171"

        self.root.configure(bg=self.bg_main)

        self.lang = "en"
        self.selected_preset_idx = 0
        self.current_pil_img: Image.Image | None = None
        self.preview_photo: ImageTk.PhotoImage | None = None
        self._has_placeholder = False

        self._build_ui()
        self._apply_language()
        self._highlight_preset(self.selected_preset_idx)
        self._generate_initial_sample()

    def _t(self, key: str) -> str:
        return TRANSLATIONS[self.lang][key]

    def _preset_label(self, key: str) -> str:
        return TRANSLATIONS[self.lang]["presets"][key]

    def _build_ui(self) -> None:
        self.outer = tk.Frame(self.root, bg=self.bg_main, padx=24, pady=20)
        self.outer.pack(fill=tk.BOTH, expand=True)

        # Top bar: Brand + EN / AR toggle pill
        self.top_bar = tk.Frame(self.outer, bg=self.bg_main)
        self.top_bar.pack(fill=tk.X, pady=(0, 14))

        self.brand_left = tk.Frame(self.top_bar, bg=self.bg_main)
        self.brand_left.pack(side=tk.LEFT)

        self.brand_title = tk.Label(
            self.brand_left,
            text="SnapQR",
            font=("Segoe UI", 20, "bold"),
            fg=self.text_primary,
            bg=self.bg_main,
        )
        self.brand_title.pack(anchor="w")

        self.brand_sub = tk.Label(
            self.brand_left,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=self.accent_cyan,
            bg=self.bg_main,
        )
        self.brand_sub.pack(anchor="w")

        # Language toggle pill (EN | AR)
        self.lang_container = tk.Frame(
            self.top_bar,
            bg=self.bg_card,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            padx=3,
            pady=3,
        )
        self.lang_container.pack(side=tk.RIGHT, anchor="center")

        self.btn_en = tk.Button(
            self.lang_container,
            text="EN",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2",
            command=lambda: self.set_language("en"),
        )
        self.btn_en.pack(side=tk.LEFT)

        self.btn_ar = tk.Button(
            self.lang_container,
            text="AR",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2",
            command=lambda: self.set_language("ar"),
        )
        self.btn_ar.pack(side=tk.LEFT)

        # Main workspace container
        self.main_card = tk.Frame(
            self.outer,
            bg=self.bg_card,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            padx=22,
            pady=20,
        )
        self.main_card.pack(fill=tk.BOTH, expand=True)

        # Left column (Controls) & Right column (Preview)
        self.left_pane = tk.Frame(self.main_card, bg=self.bg_card)
        self.left_pane.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 18))

        self.right_pane = tk.Frame(
            self.main_card,
            bg=self.bg_surface,
            highlightbackground=self.border_subtle,
            highlightthickness=1,
            width=255,
            padx=18,
            pady=16,
        )
        self.right_pane.pack(side=tk.RIGHT, fill=tk.Y)
        self.right_pane.pack_propagate(False)

        # Input field section
        self.input_label = tk.Label(
            self.left_pane,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=self.text_primary,
            bg=self.bg_card,
        )
        self.input_label.pack(anchor="w", pady=(0, 8))

        self.entry_box = tk.Frame(
            self.left_pane,
            bg=self.bg_input,
            highlightbackground=self.border_glow,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        self.entry_box.pack(fill=tk.X, pady=(0, 18))

        self.url_entry = tk.Entry(
            self.entry_box,
            font=("Segoe UI", 11),
            bg=self.bg_input,
            fg=self.text_primary,
            insertbackground=self.accent_cyan,
            relief=tk.FLAT,
            bd=0,
        )
        self.url_entry.pack(fill=tk.X)
        self.url_entry.bind("<FocusIn>", self._on_entry_focus_in)
        self.url_entry.bind("<FocusOut>", self._on_entry_focus_out)
        self.url_entry.bind("<Return>", lambda _e: self.generate_qr())

        # Color preset swatches
        self.color_label = tk.Label(
            self.left_pane,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=self.text_primary,
            bg=self.bg_card,
        )
        self.color_label.pack(anchor="w", pady=(0, 10))

        self.swatches_row = tk.Frame(self.left_pane, bg=self.bg_card)
        self.swatches_row.pack(fill=tk.X, pady=(0, 22))

        self.swatch_items: list[dict] = []
        for idx, preset in enumerate(COLOR_PRESETS):
            item_frame = tk.Frame(self.swatches_row, bg=self.bg_card)
            item_frame.pack(side=tk.LEFT, padx=(0, 14))

            ring = tk.Frame(
                item_frame,
                bg=self.bg_card,
                highlightbackground=self.border_subtle,
                highlightthickness=2,
                padx=3,
                pady=3,
            )
            ring.pack()

            dot = tk.Canvas(
                ring,
                width=28,
                height=28,
                bg=self.bg_card,
                highlightthickness=0,
                bd=0,
                cursor="hand2",
            )
            dot.pack()
            dot.create_oval(2, 2, 26, 26, fill=preset["swatch"], outline="")
            dot.bind("<Button-1>", lambda _e, i=idx: self.select_preset(i))

            cap = tk.Label(
                item_frame,
                text="",
                font=("Segoe UI", 8),
                fg=self.text_muted,
                bg=self.bg_card,
            )
            cap.pack(pady=(4, 0))
            cap.bind("<Button-1>", lambda _e, i=idx: self.select_preset(i))

            self.swatch_items.append({"ring": ring, "dot": dot, "cap": cap})

        # Action buttons row
        self.buttons_row = tk.Frame(self.left_pane, bg=self.bg_card)
        self.buttons_row.pack(fill=tk.X, pady=(4, 12))

        self.btn_generate = tk.Button(
            self.buttons_row,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg=self.accent_primary,
            fg="#FFFFFF",
            activebackground=self.accent_hover,
            activeforeground="#FFFFFF",
            relief=tk.FLAT,
            bd=0,
            padx=18,
            pady=10,
            cursor="hand2",
            command=self.generate_qr,
        )
        self.btn_generate.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        self.btn_save = tk.Button(
            self.buttons_row,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_surface,
            fg=self.accent_cyan,
            activebackground=self.border_subtle,
            activeforeground="#FFFFFF",
            highlightbackground=self.accent_cyan,
            highlightthickness=1,
            relief=tk.FLAT,
            bd=0,
            padx=18,
            pady=10,
            cursor="hand2",
            command=self.save_qr,
        )
        self.btn_save.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Status line
        self.status_label = tk.Label(
            self.left_pane,
            text="",
            font=("Segoe UI", 9),
            fg=self.text_secondary,
            bg=self.bg_card,
        )
        self.status_label.pack(anchor="w")

        # Right panel: QR preview
        self.preview_title = tk.Label(
            self.right_pane,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=self.text_primary,
            bg=self.bg_surface,
        )
        self.preview_title.pack(pady=(0, 12))

        self.preview_frame = tk.Frame(
            self.right_pane,
            bg="#0A192F",
            highlightbackground=self.border_glow,
            highlightthickness=1,
            width=210,
            height=210,
        )
        self.preview_frame.pack(expand=True)
        self.preview_frame.pack_propagate(False)

        self.preview_canvas = tk.Label(
            self.preview_frame,
            text="",
            font=("Segoe UI", 9),
            fg=self.text_muted,
            bg="#0A192F",
            wraplength=180,
            justify=tk.CENTER,
        )
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)

    def _set_placeholder_if_empty(self) -> None:
        if not self.url_entry.get().strip():
            self._has_placeholder = True
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, self._t("placeholder"))
            self.url_entry.config(fg=self.text_muted)

    def _on_entry_focus_in(self, _event: tk.Event) -> None:
        self.entry_box.config(highlightbackground=self.accent_cyan)
        if self._has_placeholder:
            self.url_entry.delete(0, tk.END)
            self.url_entry.config(fg=self.text_primary)
            self._has_placeholder = False

    def _on_entry_focus_out(self, _event: tk.Event) -> None:
        self.entry_box.config(highlightbackground=self.border_subtle)
        self._set_placeholder_if_empty()

    def _get_input_value(self) -> str:
        if self._has_placeholder:
            return ""
        return self.url_entry.get().strip()

    def set_language(self, lang: str) -> None:
        if lang not in TRANSLATIONS:
            return
        old_placeholder = self._t("placeholder")
        self.lang = lang
        self._apply_language(previous_placeholder=old_placeholder)
        if self.current_pil_img is None:
            self.preview_canvas.config(text=self._t("preview_empty"))
        self.status_label.config(text=self._t("status_ready"), fg=self.text_secondary)

    def _apply_language(self, previous_placeholder: str | None = None) -> None:
        is_ar = self.lang == "ar"
        justify = tk.RIGHT if is_ar else tk.LEFT
        anchor = "e" if is_ar else "w"

        self.root.title(self._t("window_title"))
        self.brand_sub.config(text=self._t("brand_sub"))

        # Style EN / AR active state
        if not is_ar:
            self.btn_en.config(bg=self.accent_cyan, fg="#060D1A")
            self.btn_ar.config(bg=self.bg_card, fg=self.text_secondary)
        else:
            self.btn_ar.config(bg=self.accent_cyan, fg="#060D1A")
            self.btn_en.config(bg=self.bg_card, fg=self.text_secondary)

        self.input_label.config(text=self._t("input_label"), anchor=anchor)
        self.color_label.config(text=self._t("color_label"), anchor=anchor)
        self.btn_generate.config(text=self._t("generate_btn"))
        self.btn_save.config(text=self._t("save_btn"))
        self.preview_title.config(text=self._t("preview_title"))
        self.status_label.config(anchor=anchor)

        # Update entry alignment & placeholder
        current_text = self.url_entry.get()
        if self._has_placeholder or (previous_placeholder and current_text == previous_placeholder):
            self._has_placeholder = True
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, self._t("placeholder"))
            self.url_entry.config(fg=self.text_muted, justify=justify)
        else:
            self.url_entry.config(justify=justify)

        # Update color preset labels
        for idx, preset in enumerate(COLOR_PRESETS):
            self.swatch_items[idx]["cap"].config(text=self._preset_label(preset["key"]))

    def select_preset(self, idx: int) -> None:
        self.selected_preset_idx = idx
        self._highlight_preset(idx)
        preset = COLOR_PRESETS[idx]
        self.preview_frame.config(bg=preset["qr_bg"])
        if not self.current_pil_img:
            self.preview_canvas.config(bg=preset["qr_bg"])
        if self._get_input_value():
            self.generate_qr()

    def _highlight_preset(self, selected_idx: int) -> None:
        for idx, item in enumerate(self.swatch_items):
            is_sel = idx == selected_idx
            item["ring"].config(
                highlightbackground=self.accent_cyan if is_sel else self.border_subtle
            )
            item["cap"].config(
                fg=self.accent_cyan if is_sel else self.text_muted,
                font=("Segoe UI", 8, "bold" if is_sel else "normal"),
            )

    def _generate_initial_sample(self) -> None:
        sample = self._t("placeholder")
        self._has_placeholder = False
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, sample)
        self.url_entry.config(fg=self.text_primary)
        self.generate_qr(silent_status=True)

    def generate_qr(self, silent_status: bool = False) -> None:
        raw_value = self._get_input_value()
        if not raw_value:
            self.status_label.config(text=self._t("status_empty"), fg=self.error_color)
            return

        preset = COLOR_PRESETS[self.selected_preset_idx]
        try:
            pil_img = create_qr_image(
                data=raw_value,
                fill_color=preset["qr_fg"],
                back_color=preset["qr_bg"],
                box_size=8,
                border=2,
            )
        except Exception:
            self.status_label.config(text=self._t("status_error"), fg=self.error_color)
            return

        self.current_pil_img = pil_img
        resized = pil_img.resize((190, 190), Image.Resampling.NEAREST)
        self.preview_photo = ImageTk.PhotoImage(resized)
        self.preview_frame.config(bg=preset["qr_bg"])
        self.preview_canvas.config(
            image=self.preview_photo,
            text="",
            bg=preset["qr_bg"],
        )

        if not silent_status:
            self.status_label.config(
                text=self._t("status_generated"),
                fg=self.success_color,
            )
        else:
            self.status_label.config(
                text=self._t("status_ready"),
                fg=self.text_secondary,
            )

    def save_qr(self) -> None:
        if self.current_pil_img is None:
            self.status_label.config(text=self._t("status_no_qr"), fg=self.error_color)
            return

        default_name = f"qr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        file_path = filedialog.asksaveasfilename(
            initialfile=default_name,
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
        )
        if not file_path:
            return

        saved_path = save_qr_image(self.current_pil_img, file_path)
        msg = self._t("status_saved").format(filename=Path(saved_path).name)
        self.status_label.config(text=msg, fg=self.success_color)


if __name__ == "__main__":
    root = tk.Tk()
    CosmosQRApp(root)
    root.mainloop()