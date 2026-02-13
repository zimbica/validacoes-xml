import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from processador import processar_pasta, processar_xml_unico


class App:

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Interno - Leitor de NF-e / NFC-e")
        self.root.geometry("1000x600")

        self.pasta = ""
        self.criar_interface()

    def criar_interface(self):

        frame_top = tk.Frame(self.root)
        frame_top.pack(pady=10)

        tk.Button(frame_top, text="Selecionar Pasta", command=self.selecionar_pasta).pack(side=tk.LEFT, padx=5)

        tk.Button(frame_top, text="Selecionar XML", command=self.selecionar_xml).pack(side=tk.LEFT, padx=5)

        tk.Button(frame_top, text="Processar", command=self.processar).pack(side=tk.LEFT, padx=5)

        tk.Button(frame_top, text="Exportar Excel", command=self.exportar_excel).pack(side=tk.LEFT, padx=5)

        colunas = ("Chave","Data","Numero","Servicos","Frete","Impostos","Total","Status")

        self.tree = ttk.Treeview(self.root, columns=colunas, show="headings")

        for col in colunas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)

        self.tree.pack(expand=True, fill="both")

    def selecionar_pasta(self):
        self.pasta = filedialog.askdirectory()
        self.xml_unico = None

    def selecionar_xml(self):
        self.xml_unico = filedialog.askopenfilename(filetypes=[("XML files", "*.xml")])
        self.pasta = None

    def processar(self):

        if not self.pasta and not hasattr(self, "xml_unico"):
            messagebox.showwarning("Aviso", "Selecione uma pasta ou um XML.")
            return

        if self.pasta:
            dados = processar_pasta(self.pasta)
        else:
            dados = processar_xml_unico(self.xml_unico)

        for row in self.tree.get_children():
            self.tree.delete(row)

        for nota in dados:
            self.tree.insert("", tk.END, values=(
                nota.get("Chave",""),
                nota.get("Data",""),
                nota.get("Numero",""),
                nota.get("Servicos",0),
                nota.get("Frete",0),
                nota.get("Impostos",0),
                nota.get("Total",0),
                nota.get("Status","")
            ))

        self.df = pd.DataFrame(dados)

    def exportar_excel(self):
        if not hasattr(self, "df"):
            messagebox.showwarning("Aviso", "Nenhum dado para exportar.")
            return

        caminho = filedialog.asksaveasfilename(defaultextension=".xlsx")

        if caminho:
            self.df.to_excel(caminho, index=False)
            messagebox.showinfo("Sucesso", "Arquivo exportado com sucesso!")


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()