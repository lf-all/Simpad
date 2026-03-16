"""
Simpad - Editor de texto leve e simples
Python + wxPython | Baixíssimo uso de RAM
"""

import wx
import os
import sys
import base64

APP_NAME  = "Simpad"
UNTITLED  = "Sem título"

# Ícone embutido (papel + lápis, estilo Bloco de Notas) — sem arquivo externo
_ICON_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAABEUlEQVR4nO2XMQ6CMBiF"
    "X5VTOLiwMHMSZo2xswOExIEjdDAxLs4QozPXYGF2cfEiOCCBCLVQoF36ljZN+/fr/wpt"
    "Ac0iAOD7fjEmyOUcdQdfrohorCUKIlIQMgQhkx6/kBr1I8/zEIRMH8AYCEvcZThE0447"
    "And/UQYyKQAPYr++tvol7wOAiTKQpmmrra8dowF4u18ZQB9V6XZs4PkSAGx3R+mJ7rdT"
    "Z/t+U5ZZVteTBweAF2QuTfYfkJUSCwYBGAuMBaplLDAWaLdAzXH8Pfkcu65zAfpa0DdT"
    "lIHEEQrXLS8urgvkOQNl5ZtEuwVKvgLKQPK8vKI1V68M4J+UAVRZaK4eaOwB2afVUIjZ"
    "JxmqD/FPXyNQBs4dAAAAAElFTkSuQmCC"
)

def _make_icon():
    """Cria wx.Icon a partir do PNG embutido em base64."""
    try:
        raw    = base64.b64decode(_ICON_B64)
        stream = wx.MemoryInputStream(raw)
        img    = wx.Image(stream, wx.BITMAP_TYPE_PNG)
        bmp    = wx.Bitmap(img)
        icon   = wx.Icon()
        icon.CopyFromBitmap(bmp)
        return icon
    except Exception:
        return wx.NullIcon


def _pdf_available():
    try:
        import reportlab  # noqa
        return True
    except ImportError:
        return False


def _save_as_pdf(text, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.pdfgen import canvas as rl_canvas

    W, H   = A4
    margin = 2 * cm
    c      = rl_canvas.Canvas(path, pagesize=A4)
    c.setFont("Courier", 10)
    line_h = 14
    y      = H - margin

    for raw_line in text.splitlines():
        chunks = [raw_line[i:i+100] for i in range(0, len(raw_line), 100)] or [" "]
        for chunk in chunks:
            if y < margin:
                c.showPage()
                c.setFont("Courier", 10)
                y = H - margin
            c.drawString(margin, y, chunk)
            y -= line_h
    c.save()


class _Printout(wx.Printout):
    def __init__(self, text, title):
        super().__init__(title)
        self._lines = text.splitlines()
        self._pages = []

    def OnPreparePrinting(self):
        self._layout(self.GetDC())

    def GetPageInfo(self):
        n = max(1, len(self._pages))
        return 1, n, 1, n

    def HasPage(self, page):
        return 1 <= page <= len(self._pages)

    def OnPrintPage(self, page):
        dc = self.GetDC()
        dc.SetFont(wx.Font(10, wx.FONTFAMILY_TELETYPE,
                           wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        pw, ph  = self.GetPageSizePixels()
        margin  = int(min(pw, ph) * 0.07)
        lh      = dc.GetTextExtent("Ag")[1] + 2
        start, end = self._pages[page - 1]
        y = margin
        for ln in self._lines[start:end]:
            dc.DrawText(ln, margin, y)
            y += lh
        return True

    def _layout(self, dc):
        dc.SetFont(wx.Font(10, wx.FONTFAMILY_TELETYPE,
                           wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        pw, ph  = self.GetPageSizePixels()
        margin  = int(min(pw, ph) * 0.07)
        lh      = dc.GetTextExtent("Ag")[1] + 2
        lpp     = max(1, (ph - 2 * margin) // lh)
        total   = len(self._lines)
        self._pages = [(i, min(i + lpp, total))
                       for i in range(0, max(1, total), lpp)]


class SimpadFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title=APP_NAME, size=(760, 540),
                         style=wx.DEFAULT_FRAME_STYLE)
        self.current_file = None
        self.modified     = False
        self._font_size   = 10
        self._wrap        = False
        self._print_data  = wx.PrintData()
        self._print_data.SetPaperId(wx.PAPER_A4)

        self._build_ui()
        self._build_menu()
        self._bind_events()

        self.SetMinSize((320, 220))
        self.Centre()
        self.SetIcon(_make_icon())
        self.Show()
        self._update_title()

    def _build_ui(self):
        self.text = wx.TextCtrl(
            self,
            style=wx.TE_MULTILINE | wx.TE_NOHIDESEL | wx.TE_PROCESS_TAB | wx.HSCROLL,
        )
        self.text.SetFont(wx.Font(
            self._font_size, wx.FONTFAMILY_MODERN,
            wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL,
            faceName="Consolas"
        ))
        self.status = self.CreateStatusBar(3)
        self.status.SetStatusWidths([-1, 150, 90])
        self._update_status()

    def _build_menu(self):
        mb = wx.MenuBar()

        fm = wx.Menu()
        fm.Append(wx.ID_NEW,    "&Novo\tCtrl+N")
        fm.Append(wx.ID_OPEN,   "&Abrir...\tCtrl+O")
        fm.Append(wx.ID_SAVE,   "&Salvar\tCtrl+S")
        fm.Append(wx.ID_SAVEAS, "Salvar &como...\tCtrl+Shift+S")
        fm.AppendSeparator()
        self.id_savepdf = wx.NewIdRef()
        fm.Append(self.id_savepdf, "Salvar como &PDF...\tCtrl+Shift+P")
        fm.AppendSeparator()
        fm.Append(wx.ID_PRINT,   "&Imprimir...\tCtrl+P")
        fm.Append(wx.ID_PREVIEW, "Pré-visualizar impressão")
        fm.AppendSeparator()
        fm.Append(wx.ID_EXIT,    "Sai&r\tAlt+F4")
        mb.Append(fm, "&Arquivo")

        em = wx.Menu()
        em.Append(wx.ID_UNDO,      "&Desfazer\tCtrl+Z")
        em.AppendSeparator()
        em.Append(wx.ID_CUT,       "Rec&ortar\tCtrl+X")
        em.Append(wx.ID_COPY,      "&Copiar\tCtrl+C")
        em.Append(wx.ID_PASTE,     "C&olar\tCtrl+V")
        em.Append(wx.ID_DELETE,    "E&xcluir\tDel")
        em.AppendSeparator()
        self.id_find    = wx.NewIdRef()
        self.id_replace = wx.NewIdRef()
        self.id_goto    = wx.NewIdRef()
        em.Append(self.id_find,    "&Localizar...\tCtrl+F")
        em.Append(self.id_replace, "Sub&stituir...\tCtrl+H")
        em.Append(self.id_goto,    "&Ir para...\tCtrl+G")
        em.AppendSeparator()
        em.Append(wx.ID_SELECTALL, "Selecionar &tudo\tCtrl+A")
        self.id_time = wx.NewIdRef()
        em.Append(self.id_time,    "&Hora/Data\tF5")
        mb.Append(em, "&Editar")

        fmt = wx.Menu()
        self.id_wrap   = wx.NewIdRef()
        self.item_wrap = fmt.AppendCheckItem(self.id_wrap, "&Quebrar linha automática")
        self.id_font   = wx.NewIdRef()
        fmt.Append(self.id_font, "&Fonte...")
        mb.Append(fmt, "&Formatar")

        vm = wx.Menu()
        self.id_zoom_in  = wx.NewIdRef()
        self.id_zoom_out = wx.NewIdRef()
        self.id_zoom_rst = wx.NewIdRef()
        vm.Append(self.id_zoom_in,  "Zoom &aumentar\tCtrl++")
        vm.Append(self.id_zoom_out, "Zoom d&iminuir\tCtrl+-")
        vm.Append(self.id_zoom_rst, "&Restaurar zoom\tCtrl+0")
        vm.AppendSeparator()
        self.id_statusbar = wx.NewIdRef()
        self.item_status  = vm.AppendCheckItem(self.id_statusbar, "&Barra de status")
        self.item_status.Check(True)
        mb.Append(vm, "E&xibir")

        hm = wx.Menu()
        hm.Append(wx.ID_ABOUT, "&Sobre o Simpad")
        mb.Append(hm, "A&juda")

        self.SetMenuBar(mb)

    def _bind_events(self):
        B = self.Bind
        B(wx.EVT_MENU, self._on_new,      id=wx.ID_NEW)
        B(wx.EVT_MENU, self._on_open,     id=wx.ID_OPEN)
        B(wx.EVT_MENU, self._on_save,     id=wx.ID_SAVE)
        B(wx.EVT_MENU, self._on_save_as,  id=wx.ID_SAVEAS)
        B(wx.EVT_MENU, self._on_save_pdf, id=self.id_savepdf)
        B(wx.EVT_MENU, self._on_print,    id=wx.ID_PRINT)
        B(wx.EVT_MENU, self._on_preview,  id=wx.ID_PREVIEW)
        B(wx.EVT_MENU, self._on_exit,     id=wx.ID_EXIT)

        B(wx.EVT_MENU, lambda _: self.text.Undo(),            id=wx.ID_UNDO)
        B(wx.EVT_MENU, lambda _: self.text.Cut(),             id=wx.ID_CUT)
        B(wx.EVT_MENU, lambda _: self.text.Copy(),            id=wx.ID_COPY)
        B(wx.EVT_MENU, lambda _: self.text.Paste(),           id=wx.ID_PASTE)
        B(wx.EVT_MENU, lambda _: self.text.DeleteSelection(), id=wx.ID_DELETE)
        B(wx.EVT_MENU, lambda _: self.text.SelectAll(),       id=wx.ID_SELECTALL)
        B(wx.EVT_MENU, self._on_find,     id=self.id_find)
        B(wx.EVT_MENU, self._on_replace,  id=self.id_replace)
        B(wx.EVT_MENU, self._on_goto,     id=self.id_goto)
        B(wx.EVT_MENU, self._on_datetime, id=self.id_time)
        B(wx.EVT_MENU, self._on_wrap,       id=self.id_wrap)
        B(wx.EVT_MENU, self._on_font,       id=self.id_font)
        B(wx.EVT_MENU, self._on_zoom_in,    id=self.id_zoom_in)
        B(wx.EVT_MENU, self._on_zoom_out,   id=self.id_zoom_out)
        B(wx.EVT_MENU, self._on_zoom_reset, id=self.id_zoom_rst)
        B(wx.EVT_MENU, self._on_statusbar,  id=self.id_statusbar)
        B(wx.EVT_MENU, self._on_about,      id=wx.ID_ABOUT)

        self.text.Bind(wx.EVT_TEXT,       self._on_text_change)
        self.text.Bind(wx.EVT_KEY_UP,     lambda e: (self._update_status(), e.Skip()))
        self.text.Bind(wx.EVT_LEFT_UP,    lambda e: (self._update_status(), e.Skip()))
        self.text.Bind(wx.EVT_MOUSEWHEEL, self._on_wheel)
        B(wx.EVT_CLOSE, self._on_close)

    def _update_title(self):
        name   = os.path.basename(self.current_file) if self.current_file else UNTITLED
        prefix = "*" if self.modified else ""
        self.SetTitle(f"{prefix}{name} - {APP_NAME}")

    def _update_status(self):
        pos  = self.text.GetInsertionPoint()
        raw  = self.text.GetValue()
        line = raw.count('\n', 0, pos) + 1
        col  = pos - raw.rfind('\n', 0, pos)
        self.status.SetStatusText(f"Ln {line}, Col {col}", 1)
        self.status.SetStatusText(f"{self.text.GetNumberOfLines()} linhas", 2)

    def _ask_save(self):
        if not self.modified:
            return True
        name = os.path.basename(self.current_file) if self.current_file else UNTITLED
        dlg  = wx.MessageDialog(
            self, f"Salvar alterações em {name}?", APP_NAME,
            wx.YES_NO | wx.CANCEL | wx.ICON_QUESTION)
        res = dlg.ShowModal(); dlg.Destroy()
        if res == wx.ID_YES:
            return self._do_save()
        return res == wx.ID_NO

    def _do_save(self, path=None):
        target = path or self.current_file
        if not target:
            return self._on_save_as()
        try:
            with open(target, "w", encoding="utf-8") as f:
                f.write(self.text.GetValue())
            self.current_file = target
            self.modified     = False
            self._update_title()
            return True
        except Exception as e:
            wx.MessageBox(str(e), "Erro ao salvar", wx.ICON_ERROR)
            return False

    def _set_font_size(self, size):
        self._font_size = max(6, min(72, size))
        f = self.text.GetFont()
        f.SetPointSize(self._font_size)
        self.text.SetFont(f)

    def _make_printout(self):
        fname = os.path.basename(self.current_file) if self.current_file else UNTITLED
        return _Printout(self.text.GetValue(), fname)

    def _on_new(self, _):
        if not self._ask_save(): return
        self.text.Clear()
        self.current_file = None
        self.modified     = False
        self._update_title()

    def _on_open(self, _):
        if not self._ask_save(): return
        dlg = wx.FileDialog(self, "Abrir",
                            wildcard="Texto (*.txt)|*.txt|Todos (*.*)|*.*",
                            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST)
        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    self.text.SetValue(f.read())
                self.current_file = path
                self.modified     = False
                self._update_title()
            except Exception as e:
                wx.MessageBox(str(e), "Erro ao abrir", wx.ICON_ERROR)
        dlg.Destroy()

    def _on_save(self, _):       self._do_save()
    def _on_save_as(self, _=None):
        dlg = wx.FileDialog(self, "Salvar como",
                            wildcard="Texto (*.txt)|*.txt|Todos (*.*)|*.*",
                            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)
        if dlg.ShowModal() == wx.ID_OK:
            self._do_save(dlg.GetPath())
        dlg.Destroy()

    def _on_save_pdf(self, _):
        if not _pdf_available():
            if wx.MessageBox(
                "A biblioteca 'reportlab' não está instalada.\n\n"
                "Instale com:  pip install reportlab\n\n"
                "Deseja copiar o comando para a área de transferência?",
                "reportlab não encontrado",
                wx.YES_NO | wx.ICON_INFORMATION
            ) == wx.YES:
                if wx.TheClipboard.Open():
                    wx.TheClipboard.SetData(wx.TextDataObject("pip install reportlab"))
                    wx.TheClipboard.Close()
            return

        default = ""
        if self.current_file:
            default = os.path.splitext(self.current_file)[0] + ".pdf"

        dlg = wx.FileDialog(self, "Salvar como PDF",
                            defaultFile=os.path.basename(default),
                            wildcard="PDF (*.pdf)|*.pdf",
                            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)
        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()
            try:
                _save_as_pdf(self.text.GetValue(), path)
                wx.MessageBox(f"PDF salvo em:\n{path}", "PDF gerado", wx.ICON_INFORMATION)
            except Exception as e:
                wx.MessageBox(str(e), "Erro ao gerar PDF", wx.ICON_ERROR)
        dlg.Destroy()

    def _on_print(self, _):
        pdd  = wx.PrintDialogData(self._print_data)
        prnt = wx.Printer(pdd)
        if not prnt.Print(self, self._make_printout(), True):
            if prnt.GetLastError() != wx.PRINTER_CANCELLED:
                wx.MessageBox("Erro ao imprimir.", APP_NAME, wx.ICON_ERROR)
        else:
            self._print_data = wx.PrintData(prnt.GetPrintDialogData().GetPrintData())

    def _on_preview(self, _):
        pdd      = wx.PrintDialogData(self._print_data)
        preview  = wx.PrintPreview(self._make_printout(), self._make_printout(), pdd)
        if not preview.IsOk():
            wx.MessageBox("Não foi possível abrir a pré-visualização.", APP_NAME, wx.ICON_ERROR)
            return
        frame = wx.PreviewFrame(preview, self, "Pré-visualizar impressão", size=(700, 600))
        frame.Initialize(); frame.Show()

    def _on_exit(self, _):  self.Close()
    def _on_close(self, event):
        if self._ask_save(): event.Skip()

    def _on_datetime(self, _):
        import datetime
        self.text.WriteText(datetime.datetime.now().strftime("%H:%M %d/%m/%Y"))

    def _on_find(self, _):    FindDialog(self, self.text).Show()
    def _on_replace(self, _): ReplaceDialog(self, self.text).Show()

    def _on_goto(self, _):
        total = self.text.GetNumberOfLines()
        dlg   = wx.TextEntryDialog(self, f"Número da linha (1–{total}):", "Ir para linha")
        if dlg.ShowModal() == wx.ID_OK:
            try:
                pos = self.text.XYToPosition(0, int(dlg.GetValue()) - 1)
                if pos >= 0:
                    self.text.SetInsertionPoint(pos)
                    self.text.ShowPosition(pos)
            except ValueError:
                pass
        dlg.Destroy()

    def _on_wrap(self, _):
        style = wx.TE_MULTILINE | wx.TE_NOHIDESEL | wx.TE_PROCESS_TAB
        if not self.item_wrap.IsChecked():
            style |= wx.HSCROLL
        content = self.text.GetValue()
        font    = self.text.GetFont()
        self.text.Destroy()
        self.text = wx.TextCtrl(self, style=style)
        self.text.SetFont(font)
        self.text.SetValue(content)
        self.text.Bind(wx.EVT_TEXT,       self._on_text_change)
        self.text.Bind(wx.EVT_KEY_UP,     lambda e: (self._update_status(), e.Skip()))
        self.text.Bind(wx.EVT_LEFT_UP,    lambda e: (self._update_status(), e.Skip()))
        self.text.Bind(wx.EVT_MOUSEWHEEL, self._on_wheel)
        self.Layout()

    def _on_font(self, _):
        data = wx.FontData()
        data.SetInitialFont(self.text.GetFont())
        dlg  = wx.FontDialog(self, data)
        if dlg.ShowModal() == wx.ID_OK:
            font = dlg.GetFontData().GetChosenFont()
            self.text.SetFont(font)
            self._font_size = font.GetPointSize()
        dlg.Destroy()

    def _on_zoom_in(self, _):    self._set_font_size(self._font_size + 1)
    def _on_zoom_out(self, _):   self._set_font_size(self._font_size - 1)
    def _on_zoom_reset(self, _): self._set_font_size(10)

    def _on_wheel(self, event):
        if event.ControlDown():
            if event.GetWheelRotation() > 0: self._on_zoom_in(None)
            else:                            self._on_zoom_out(None)
        else:
            event.Skip()

    def _on_statusbar(self, _):
        self.status.Show(self.item_status.IsChecked())
        self.Layout()

    def _on_text_change(self, _):
        self.modified = True
        self._update_title()
        self._update_status()

    def _on_about(self, _):
        wx.MessageBox(
            f"{APP_NAME}\nEditor de texto leve e simples\n\n"
            "Python + wxPython\n"
            "Impressão · Pré-visualização · Salvar PDF · Zoom",
            f"Sobre — {APP_NAME}",
            wx.OK | wx.ICON_INFORMATION
        )


class FindDialog(wx.Dialog):
    _last = ""

    def __init__(self, parent, tc):
        super().__init__(parent, title="Localizar",
                         style=wx.DEFAULT_DIALOG_STYLE | wx.STAY_ON_TOP)
        self.tc   = tc
        self._pos = 0

        sizer = wx.BoxSizer(wx.VERTICAL)
        row   = wx.BoxSizer(wx.HORIZONTAL)
        row.Add(wx.StaticText(self, label="Localizar:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
        self.inp = wx.TextCtrl(self, value=FindDialog._last, size=(220, -1),
                               style=wx.TE_PROCESS_ENTER)
        row.Add(self.inp, 1)
        sizer.Add(row, 0, wx.ALL, 10)
        self.case = wx.CheckBox(self, label="Diferenciar maiúsculas/minúsculas")
        sizer.Add(self.case, 0, wx.LEFT | wx.BOTTOM, 10)
        btns = wx.BoxSizer(wx.HORIZONTAL)
        b_f  = wx.Button(self, label="Localizar próximo")
        b_c  = wx.Button(self, wx.ID_CANCEL, label="Fechar")
        btns.Add(b_f, 0, wx.RIGHT, 6); btns.Add(b_c)
        sizer.Add(btns, 0, wx.ALL | wx.ALIGN_RIGHT, 10)
        self.SetSizerAndFit(sizer)

        b_f.Bind(wx.EVT_BUTTON, self._find)
        self.inp.Bind(wx.EVT_TEXT_ENTER, self._find)
        b_c.Bind(wx.EVT_BUTTON, lambda _: self.Destroy())

    def _find(self, _):
        needle = self.inp.GetValue()
        if not needle: return
        FindDialog._last = needle
        hay = self.tc.GetValue()
        n, h = (needle, hay) if self.case.IsChecked() else (needle.lower(), hay.lower())
        idx  = h.find(n, self._pos)
        if idx == -1: idx = h.find(n, 0)
        if idx == -1:
            wx.MessageBox("Não encontrado.", "Localizar", wx.ICON_INFORMATION, self); return
        self.tc.SetSelection(idx, idx + len(needle))
        self.tc.ShowPosition(idx)
        self._pos = idx + len(needle)


class ReplaceDialog(wx.Dialog):
    def __init__(self, parent, tc):
        super().__init__(parent, title="Substituir",
                         style=wx.DEFAULT_DIALOG_STYLE | wx.STAY_ON_TOP)
        self.tc = tc

        grid = wx.FlexGridSizer(2, 2, 6, 8)
        grid.Add(wx.StaticText(self, label="Localizar:"),     0, wx.ALIGN_CENTER_VERTICAL)
        self.src = wx.TextCtrl(self, size=(220, -1))
        grid.Add(self.src)
        grid.Add(wx.StaticText(self, label="Substituir por:"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.dst = wx.TextCtrl(self, size=(220, -1))
        grid.Add(self.dst)

        outer = wx.BoxSizer(wx.VERTICAL)
        outer.Add(grid, 0, wx.ALL, 10)
        self.case = wx.CheckBox(self, label="Diferenciar maiúsculas/minúsculas")
        outer.Add(self.case, 0, wx.LEFT | wx.BOTTOM, 10)
        btns = wx.BoxSizer(wx.HORIZONTAL)
        b_ra = wx.Button(self, label="Substituir todos")
        b_c  = wx.Button(self, wx.ID_CANCEL, label="Fechar")
        btns.Add(b_ra, 0, wx.RIGHT, 6); btns.Add(b_c)
        outer.Add(btns, 0, wx.ALL | wx.ALIGN_RIGHT, 10)
        self.SetSizerAndFit(outer)

        b_ra.Bind(wx.EVT_BUTTON, self._replace_all)
        b_c.Bind(wx.EVT_BUTTON, lambda _: self.Destroy())

    def _replace_all(self, _):
        import re
        needle = self.src.GetValue()
        if not needle: return
        repl    = self.dst.GetValue()
        content = self.tc.GetValue()
        flags   = 0 if self.case.IsChecked() else re.IGNORECASE
        count   = len(re.findall(re.escape(needle), content, flags))
        if count:
            self.tc.SetValue(re.sub(re.escape(needle), repl, content, flags=flags))
            wx.MessageBox(f"{count} substituição(ões) feita(s).", "Substituir",
                          wx.ICON_INFORMATION, self)
        else:
            wx.MessageBox("Não encontrado.", "Substituir", wx.ICON_INFORMATION, self)


def main():
    app   = wx.App(False)
    frame = SimpadFrame()

    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        try:
            with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
                frame.text.SetValue(f.read())
            frame.current_file = sys.argv[1]
            frame.modified     = False
            frame._update_title()
        except Exception:
            pass

    app.MainLoop()


if __name__ == "__main__":
    main()
