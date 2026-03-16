<div align="center">
 
<br/>
 
```
███████╗██╗███╗   ███╗██████╗  █████╗ ██████╗
██╔════╝██║████╗ ████║██╔══██╗██╔══██╗██╔══██╗
███████╗██║██╔████╔██║██████╔╝███████║██║  ██║
╚════██║██║██║╚██╔╝██║██╔═══╝ ██╔══██║██║  ██║
███████║██║██║ ╚═╝ ██║██║     ██║  ██║██████╔╝
╚══════╝╚═╝╚═╝     ╚═╝╚═╝     ╚═╝  ╚═╝╚═════╝
```
 
**Editor de texto leve, simples e direto ao ponto.**
 
[![Status](https://img.shields.io/badge/Status-Alpha-red?style=flat-square)](.)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![wxPython](https://img.shields.io/badge/wxPython-4.2%2B-2E8B57?style=flat-square)](https://wxpython.org)
[![RAM](https://img.shields.io/badge/RAM-~18MB-brightgreen?style=flat-square)](.)
[![License](https://img.shields.io/badge/Licença-MIT-yellow?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/Plataforma-Windows-0078D6?style=flat-square&logo=windows&logoColor=white)](.)
 
<br/>
 
> ⚠️ **O Simpad está em fase Alpha.** Pode conter bugs. Contribuições e relatos de problemas são muito bem-vindos!
 
<br/>
 
</div>
 
---
 
## ✦ O que é o Simpad?
 
**Simpad** é um clone do clássico Bloco de Notas do Windows, reescrito em Python com wxPython. O objetivo é ser o editor mais leve e funcional possível — sem abas, sem plugins, sem inchaço. Apenas você e o texto.
 
> _"Faça uma coisa. Faça bem."_
 
---
 
## 📥 Download
 
> **Não quer instalar o Python?** Baixe direto o executável para Windows:
 
<div align="center">
 
[![Download .exe](https://img.shields.io/badge/⬇️%20Download%20Simpad.exe-v0.1.0--alpha-0078D6?style=for-the-badge&logo=windows&logoColor=white)](../../releases/latest)
 
</div>
 
O `.exe` é standalone — **não precisa instalar nada**. Basta baixar e executar.
 
> 💡 Se o Windows Defender alertar, clique em **"Mais informações" → "Executar mesmo assim"**. Isso é comum em executáveis gerados com PyInstaller e não indica risco real.
 
---
 
## ⚡ Funcionalidades
 
### 📄 Arquivo
| Ação | Atalho |
|------|--------|
| Novo | `Ctrl + N` |
| Abrir | `Ctrl + O` |
| Salvar | `Ctrl + S` |
| Salvar como | `Ctrl + Shift + S` |
| **Salvar como PDF** | `Ctrl + Shift + P` |
| **Imprimir** | `Ctrl + P` |
| Pré-visualizar impressão | — |
| Sair | `Alt + F4` |
 
### ✏️ Editar
| Ação | Atalho |
|------|--------|
| Desfazer | `Ctrl + Z` |
| Recortar / Copiar / Colar | `Ctrl + X / C / V` |
| Selecionar tudo | `Ctrl + A` |
| **Localizar** | `Ctrl + F` |
| **Substituir** | `Ctrl + H` |
| Ir para linha | `Ctrl + G` |
| Inserir data e hora | `F5` |
 
### 🎨 Formatar & Exibir
- Quebra de linha automática (word wrap)
- Escolha de fonte (família, tamanho, estilo)
- Zoom in / out / reset — `Ctrl + =` / `Ctrl + -` / `Ctrl + 0`
- Zoom com `Ctrl + Scroll` do mouse
- Mostrar / ocultar barra de status
 
### 📊 Barra de Status
Exibe em tempo real: **linha**, **coluna** e **total de linhas**.
 
---
 
## 🚀 Como usar
 
### Requisitos
 
- Python **3.8+**
- wxPython **4.2+**
 
### Instalação
 
```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/simpad.git
cd simpad
 
# 2. Instale as dependências
pip install wxPython
 
# 3. (Opcional) Para salvar como PDF
pip install reportlab
 
# 4. Execute
python simpad.py
```
 
### Abrindo um arquivo diretamente
 
```bash
python simpad.py meutexto.txt
```
 
Ou simplesmente **arraste um `.txt` para cima do executável** no Windows Explorer.
 
---
 
## 📦 Compilar para .exe
 
Gere um executável standalone para Windows, sem precisar do Python instalado:
 
```bash
# Instale o PyInstaller
pip install pyinstaller
 
# Compile
python -m PyInstaller --onefile --windowed --name "Simpad" simpad.py
```
 
O executável ficará em `dist\Simpad.exe`.
 
**Com ícone personalizado:**
```bash
python -m PyInstaller --onefile --windowed --icon=simpad.ico --name "Simpad" simpad.py
```
 
> 💡 **Dica:** Para um `.exe` menor, compile dentro de um ambiente virtual limpo com apenas `wxPython` instalado.
 
---
 
## 🗂️ Exportar como PDF
 
O Simpad usa `reportlab` para gerar PDFs com fonte monoespaçada, margens confortáveis e paginação automática.
 
```bash
pip install reportlab
```
 
Caso não esteja instalado, o Simpad avisa e oferece copiar o comando automaticamente para a área de transferência.
 
---
 
## 🧠 Consumo de memória
 
| Situação | RAM aproximada |
|----------|----------------|
| Sem arquivo aberto | ~18–22 MB |
| Arquivo de 1 MB de texto | ~24–28 MB |
| Notepad++ (comparação) | ~60 MB |
| VS Code (comparação) | ~300 MB |
 
O Simpad usa imports **lazy** (carrega módulos só quando necessário), sem `wx.adv`, sem `TE_RICH2`, mantendo o footprint mínimo.
 
---
 
## 🛠️ Tecnologias
 
| | |
|---|---|
| **Linguagem** | Python 3 |
| **Interface gráfica** | [wxPython](https://wxpython.org) |
| **Geração de PDF** | [ReportLab](https://www.reportlab.com) _(opcional)_ |
| **Empacotamento** | [PyInstaller](https://pyinstaller.org) |
 
---
 
## 📁 Estrutura do projeto
 
```
simpad/
├── simpad.py       ← código principal (arquivo único)
├── README.md       ← você está aqui
└── LICENSE         ← licença MIT
```
 
---
 
## 🤝 Contribuindo
 
Contribuições são bem-vindas! Sinta-se livre para abrir uma _issue_ ou enviar um _pull request_.
 
1. Faça um fork do projeto
2. Crie uma branch: `git checkout -b minha-feature`
3. Commit suas mudanças: `git commit -m 'feat: minha feature'`
4. Push para a branch: `git push origin minha-feature`
5. Abra um Pull Request
 
---
 
## 📜 Licença
 
Distribuído sob a licença **MIT**. Veja [`LICENSE`](LICENSE) para mais informações.
 
---
 
<div align="center">
 
Feito com 🖊️ e Python
 
</div>
