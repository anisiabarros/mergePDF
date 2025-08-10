# merge_pdfs.py
# pip install PyPDF2
from PyPDF2 import PdfMerger
import os, sys, shlex

def is_pdf(path: str) -> bool:
    return path.lower().endswith(".pdf")

def normalize_paths(paths):
    # remove vazios, expande ~, resolve relativos e elimina duplicados preservando ordem
    seen = set()
    result = []
    for p in paths:
        if not p:
            continue
        p = os.path.expanduser(p.strip())
        p = os.path.abspath(p)
        if p not in seen:
            seen.add(p)
            result.append(p)
    return result

def pick_output_name(default="pdf_unido.pdf"):
    nome = input(f"Digite o nome do PDF final [{default}]: ").strip()
    if not nome:
        nome = default
    if not nome.lower().endswith(".pdf"):
        nome += ".pdf"
    return nome

def juntar_pdfs(arquivos, saida):
    merger = PdfMerger()
    count_ok = 0
    for arq in arquivos:
        if not os.path.exists(arq):
            print(f"⚠ Arquivo não encontrado: {arq}")
            continue
        if not is_pdf(arq):
            print(f"⚠ Ignorado (não é PDF): {arq}")
            continue
        try:
            merger.append(arq)
            count_ok += 1
            print(f"✅ Adicionado: {os.path.basename(arq)}")
        except Exception as e:
            print(f"❌ Falha ao adicionar {arq}: {e}")

    if count_ok < 2:
        print("⚠ É necessário juntar pelo menos dois PDFs válidos.")
        try:
            merger.close()
        except:
            pass
        return

    # Evita sobrescrever sem querer
    if os.path.exists(saida):
        resp = input(f"⚠ '{saida}' já existe. Sobrescrever? [s/N]: ").strip().lower()
        if resp != "s":
            print("Operação cancelada.")
            merger.close()
            return

    merger.write(saida)
    merger.close()
    print(f"\n📄 PDFs unidos com sucesso! Arquivo gerado: {saida}")

def coletar_por_drag_and_drop():
    print("\n👉 Dica: você pode **arrastar e soltar** os PDFs aqui no terminal e pressionar Enter.")
    print("   (No Windows/PowerShell, arraste vários arquivos após o comando; no macOS/Linux também funciona.)")
    linha = input("\nArraste e solte os PDFs aqui (ou deixe vazio para pular):\n> ").strip()
    if not linha:
        return []
    # shlex trata caminhos com espaços e aspas
    lexer = shlex.shlex(linha, posix=(os.name != "nt"))
    lexer.whitespace_split = True
    lexer.commenters = ''
    return list(lexer)

def listar_pasta_atual():
    pdfs = [f for f in os.listdir() if f.lower().endswith(".pdf")]
    pdfs.sort()
    return pdfs

def selecao_interativa():
    disponiveis = listar_pasta_atual()
    if not disponiveis:
        print("⚠ Nenhum PDF encontrado na pasta atual.")
        return []
    print("\n📂 PDFs na pasta atual:")
    for i, f in enumerate(disponiveis, 1):
        print(f"{i:2d} - {f}")
    sel = input("\nDigite os números na ORDEM desejada (ex: 3,1,2): ").strip()
    idx = [int(x) for x in sel.replace(" ", "").split(",") if x.isdigit()]
    escolhidos = []
    for i in idx:
        if 1 <= i <= len(disponiveis):
            escolhidos.append(disponiveis[i-1])
    return escolhidos

def main():
    # 1) Caminhos vindos por argumentos (suporta drag-and-drop ao lado do comando)
    argv_paths = [p for p in sys.argv[1:] if p]

    # 2) Se não vieram, oferece drag-and-drop na linha de entrada
    if not argv_paths:
        dnd_paths = coletar_por_drag_and_drop()
    else:
        dnd_paths = []

    # 3) Se ainda vazio, oferece seleção interativa pela pasta atual
    if not argv_paths and not dnd_paths:
        interativos = selecao_interativa()
    else:
        interativos = []

    # Consolida e normaliza
    entradas = normalize_paths(argv_paths + dnd_paths + interativos)

    if not entradas:
        print("\n⚠ Nenhum arquivo informado. Encerrando.")
        return

    print("\n📜 Ordem final dos PDFs:")
    for i, p in enumerate(entradas, 1):
        print(f"{i:2d} - {p}")

    # Confirma reordenação opcional
    resp = input("\nDeseja reordenar? [s/N]: ").strip().lower()
    if resp == "s":
        print("Informe NOVAMENTE os índices na ordem desejada (ex: 2,1,3,...).")
        for i, _ in enumerate(entradas, 1):
            print(f"{i:2d} - {os.path.basename(entradas[i-1])}")
        novo = input("> ").strip()
        idx = [int(x) for x in novo.replace(" ", "").split(",") if x.isdigit()]
        entradas = [entradas[i-1] for i in idx if 1 <= i <= len(entradas)]

    if len(entradas) < 2:
        print("⚠ É necessário selecionar pelo menos dois PDFs.")
        return

    saida = pick_output_name()
    juntar_pdfs(entradas, saida)

if __name__ == "__main__":
    main()
