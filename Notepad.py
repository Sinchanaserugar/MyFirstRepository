import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, font
from datetime import datetime

class FontFamilyDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Select Font Family")
        self.selected_family = None

        self.font_families = font.families()
        self.font_family_listbox = tk.Listbox(self)
        for font_family in self.font_families:
            self.font_family_listbox.insert(tk.END, font_family)
        self.font_family_listbox.pack(fill=tk.BOTH, expand=True)

        self.font_family_listbox.bind("<Double-Button-1>", self.set_selected_font_family)

    def set_selected_font_family(self, event):
        selected_index = self.font_family_listbox.curselection()
        if selected_index:
            self.selected_family = self.font_families[selected_index[0]]
            self.destroy()

class NotepadApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Notepad")
        self.root.geometry("600x400")

        self.text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, undo=True)
        self.text_area.pack(expand=True, fill="both")

        self.status_bar = tk.Label(root, text="Ln: 1, Col: 1", anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.create_menu()

        self.current_file = None

        self.root.bind("<Control-n>", self.new_file)
        self.root.bind("<Control-o>", self.open_file)
        self.root.bind("<Control-s>", self.save_file)
        self.root.bind("<Control-Shift-s>", self.save_as_file)
        self.root.bind("<Control-q>", self.exit_app)
        self.root.bind("<Control-z>", self.undo)
        self.root.bind("<Control-y>", self.redo)
        self.root.bind("<Control-x>", lambda event: self.text_area.event_generate("<<Cut>>"))
        self.root.bind("<Control-c>", lambda event: self.text_area.event_generate("<<Copy>>"))
        self.root.bind("<Control-v>", lambda event: self.text_area.event_generate("<<Paste>>"))
        self.root.bind("<Control-f>", self.find_text)
        self.root.bind("<Motion>", self.update_status_bar)
        self.root.bind("<Key>", self.update_status_bar)

    def create_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As", command=self.save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_app, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=lambda: self.text_area.event_generate("<<Cut>>"), accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=lambda: self.text_area.event_generate("<<Copy>>"), accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=lambda: self.text_area.event_generate("<<Paste>>"), accelerator="Ctrl+V")
        edit_menu.add_command(label="Delete", command=self.delete_text, accelerator="Del")
        edit_menu.add_separator()
        edit_menu.add_command(label="Find", command=self.find_text, accelerator="Ctrl+F")
        edit_menu.add_command(label="Time/Date", command=self.insert_time_date, accelerator="F5")
        menubar.add_cascade(label="Edit", menu=edit_menu)

        font_menu = tk.Menu(menubar, tearoff=0)
        font_menu.add_command(label="Font Size", command=self.change_font_size)
        font_menu.add_command(label="Font Family", command=self.change_font_family)
        menubar.add_cascade(label="Font", menu=font_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_checkbutton(label="Status Bar", command=self.toggle_status_bar)
        view_menu.add_checkbutton(label="Word Wrap")
        menubar.add_cascade(label="View", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About Notepad", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def new_file(self, event=None):
        if self.text_area.get(1.0, tk.END).strip():
            save_prompt = messagebox.askyesnocancel("Save File", "Do you want to save the current file?")
            if save_prompt is None:  # User clicked Cancel
                return
            elif save_prompt:  # User clicked Yes
                self.save_file()
            # If user clicked No, simply open a new file
        self.text_area.delete(1.0, tk.END)
        self.current_file = None

    def open_file(self, event=None):
        if self.text_area.get(1.0, tk.END).strip():
            save_prompt = messagebox.askyesnocancel("Save File", "Do you want to save the current file?")
            if save_prompt is None:  # User clicked Cancel
                return
            elif save_prompt:  # User clicked Yes
                self.save_file()
            # If user clicked No, continue opening new file
        file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            with open(file_path, "r") as file:
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(1.0, file.read())
            self.current_file = file_path

    def save_file(self, event=None):
        if self.current_file:
            with open(self.current_file, "w") as file:
                file.write(self.text_area.get(1.0, tk.END))
        else:
            self.save_as_file()

    def save_as_file(self, event=None):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if file_path:
            with open(file_path, "w") as file:
                file.write(self.text_area.get(1.0, tk.END))
            self.current_file = file_path

    def exit_app(self, event=None):
        self.root.destroy()

    def delete_text(self):
        self.text_area.event_generate("<<Clear>>")

    def find_text(self, event=None):
        find = simpledialog.askstring("Find", "Find what:")
        if find:
            start_index = "1.0"
            found = False
            while True:
                start_index = self.text_area.search(find, start_index, stopindex=tk.END)
                if not start_index:
                    break
                found = True
                end_index = f"{start_index}+{len(find)}c"
                self.text_area.tag_add("sel", start_index, end_index)
                start_index = end_index
            if not found:
                messagebox.showinfo("Not Found", f"Cannot find '{find}'.")
            self.text_area.focus_set()


    def insert_time_date(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        current_date = now.strftime("%d/%m/%Y")
        label = messagebox.showinfo(tk.END, f"{current_date} {current_time}")


    def show_about(self):
        messagebox.showinfo("About Notepad", "This is a simple notepad application.")

    def change_font_size(self):
        font_size = simpledialog.askinteger("Font Size", "Enter font size:", parent=self.root)
        if font_size:
            self.text_area.configure(font=("TkDefaultFont", font_size))

    def change_font_family(self):
        dialog = FontFamilyDialog(self.root)
        self.root.wait_window(dialog)
        selected_family = dialog.selected_family
        if selected_family:
            self.text_area.configure(font=(selected_family))

    def toggle_status_bar(self):
        if self.status_bar.winfo_ismapped():
            self.status_bar.pack_forget()
        else:
            self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_status_bar(self, event=None):
        line, col = self.text_area.index(tk.INSERT).split('.')
        self.status_bar.config(text=f"Ln: {line}, Col: {col}")

    def undo(self, event=None):
        self.text_area.event_generate("<<Undo>>")

    def redo(self, event=None):
        self.text_area.event_generate("<<Redo>>")

root = tk.Tk()
app = NotepadApp(root)
root.mainloop()


import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, font
from datetime import datetime

class FontFamilyDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Select Font Family")
        self.selected_family = None

        self.font_families = font.families()
        self.font_family_listbox = tk.Listbox(self)
        for font_family in self.font_families:
            self.font_family_listbox.insert(tk.END, font_family)
        self.font_family_listbox.pack(fill=tk.BOTH, expand=True)

        self.font_family_listbox.bind("<Double-Button-1>", self.set_selected_font_family)

    def set_selected_font_family(self, event):
        selected_index = self.font_family_listbox.curselection()
        if selected_index:
            self.selected_family = self.font_families[selected_index[0]]
            self.destroy()

class NotepadApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Notepad")
        self.root.geometry("600x400")

        self.text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, undo=True)
        self.text_area.pack(expand=True, fill="both")

        self.status_bar = tk.Label(root, text="Ln: 1, Col: 1", anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.create_menu()

        self.current_file = None

        self.root.bind("<Control-n>", self.new_file)
        self.root.bind("<Control-o>", self.open_file)
        self.root.bind("<Control-s>", self.save_file)
        self.root.bind("<Control-Shift-s>", self.save_as_file)
        self.root.bind("<Control-q>", self.exit_app)
        self.root.bind("<Control-z>", self.undo)
        self.root.bind("<Control-y>", self.redo)
        self.root.bind("<Control-x>", lambda event: self.text_area.event_generate("<<Cut>>"))
        self.root.bind("<Control-c>", lambda event: self.text_area.event_generate("<<Copy>>"))
        self.root.bind("<Control-v>", lambda event: self.text_area.event_generate("<<Paste>>"))
        self.root.bind("<Control-f>", self.find_text)
        self.root.bind("<Motion>", self.update_status_bar)
        self.root.bind("<Key>", self.update_status_bar)

    def create_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As", command=self.save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_app, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=lambda: self.text_area.event_generate("<<Cut>>"), accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=lambda: self.text_area.event_generate("<<Copy>>"), accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=lambda: self.text_area.event_generate("<<Paste>>"), accelerator="Ctrl+V")
        edit_menu.add_command(label="Delete", command=self.delete_text, accelerator="Del")
        edit_menu.add_separator()
        edit_menu.add_command(label="Find", command=self.find_text, accelerator="Ctrl+F")
        edit_menu.add_command(label="Time/Date", command=self.insert_time_date, accelerator="F5")
        menubar.add_cascade(label="Edit", menu=edit_menu)

        font_menu = tk.Menu(menubar, tearoff=0)
        font_menu.add_command(label="Font Size", command=self.change_font_size)
        font_menu.add_command(label="Font Family", command=self.change_font_family)
        menubar.add_cascade(label="Font", menu=font_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_checkbutton(label="Status Bar", command=self.toggle_status_bar)
        view_menu.add_checkbutton(label="Word Wrap")
        menubar.add_cascade(label="View", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About Notepad", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def new_file(self, event=None):
        if self.text_area.get(1.0, tk.END).strip():
            save_prompt = messagebox.askyesnocancel("Save File", "Do you want to save the current file?")
            if save_prompt is None:  # User clicked Cancel
                return
            elif save_prompt:  # User clicked Yes
                self.save_file()
            # If user clicked No, simply open a new file
        self.text_area.delete(1.0, tk.END)
        self.current_file = None

    def open_file(self, event=None):
        if self.text_area.get(1.0, tk.END).strip():
            save_prompt = messagebox.askyesnocancel("Save File", "Do you want to save the current file?")
            if save_prompt is None:  # User clicked Cancel
                return
            elif save_prompt:  # User clicked Yes
                self.save_file()
            # If user clicked No, continue opening new file
        file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            with open(file_path, "r") as file:
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(1.0, file.read())
            self.current_file = file_path

    def save_file(self, event=None):
        if self.current_file:
            with open(self.current_file, "w") as file:
                file.write(self.text_area.get(1.0, tk.END))
        else:
            self.save_as_file()

    def save_as_file(self, event=None):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if file_path:
            with open(file_path, "w") as file:
                file.write(self.text_area.get(1.0, tk.END))
            self.current_file = file_path

    def exit_app(self, event=None):
        self.root.destroy()

    def delete_text(self):
        self.text_area.event_generate("<<Clear>>")

    def find_text(self, event=None):
        find = simpledialog.askstring("Find", "Find what:")
        if find:
            start_index = "1.0"
            found = False
            while True:
                start_index = self.text_area.search(find, start_index, stopindex=tk.END)
                if not start_index:
                    break
                found = True
                end_index = f"{start_index}+{len(find)}c"
                self.text_area.tag_add("sel", start_index, end_index)
                start_index = end_index
            if not found:
                messagebox.showinfo("Not Found", f"Cannot find '{find}'.")
            self.text_area.focus_set()


    def insert_time_date(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        current_date = now.strftime("%d/%m/%Y")
        label = messagebox.showinfo(tk.END, f"{current_date} {current_time}")


    def show_about(self):
        messagebox.showinfo("About Notepad", "This is a simple notepad application.")

    def change_font_size(self):
        font_size = simpledialog.askinteger("Font Size", "Enter font size:", parent=self.root)
        if font_size:
            self.text_area.configure(font=("TkDefaultFont", font_size))

    def change_font_family(self):
        dialog = FontFamilyDialog(self.root)
        self.root.wait_window(dialog)
        selected_family = dialog.selected_family
        if selected_family:
            self.text_area.configure(font=(selected_family))

    def toggle_status_bar(self):
        if self.status_bar.winfo_ismapped():
            self.status_bar.pack_forget()
        else:
            self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_status_bar(self, event=None):
        line, col = self.text_area.index(tk.INSERT).split('.')
        self.status_bar.config(text=f"Ln: {line}, Col: {col}")

    def undo(self, event=None):
        self.text_area.event_generate("<<Undo>>")

    def redo(self, event=None):
        self.text_area.event_generate("<<Redo>>")

root = tk.Tk()
app = NotepadApp(root)
root.mainloop()
