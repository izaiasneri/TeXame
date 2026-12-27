<p align="center">
  <img src="img/Main.png" alt="TeXame — provas em LaTeX" width="350">
</p>

<h1 align="center">TeXame para Cálculo Numérico</h1>

<p align="center">
  <a href="https://github.com/izaiasneri/TeXame/releases/download/v1.0.0/TeXame_Setup.exe"><strong>Baixar para Windows x64</strong></a> ·
  <a href="#banco-de-questões">Banco de questões</a> ·
  <a href="#primeira-prova">Primeira prova</a> ·
  <a href="docs/Manual_TeXame.pdf">Manual em PDF</a>
</p>

O **TeXame** é um aplicativo para professores que montam provas em LaTeX. Você escolhe os assuntos e define quantas questões de cada tipo deseja. O programa sorteia os enunciados do seu banco local, aplica o modelo de avaliação e abre o PDF pronto para revisão.

![Prova híbrida com seis questões distribuídas entre Bases numéricas, Bissecção e Derivadas numéricas](docs/telas/hibrida.png)

## Funcionalidades

- **Provas de 5 a 10 questões.** Escolha entre dissertativa, objetiva ou híbrida. Na híbrida, um mesmo assunto pode aparecer nos dois tipos.
- **Controle por assunto.** Consulte a quantidade disponível, ajuste cada coluna e acompanhe quantas vagas restam. O programa verifica se a seleção é possível antes de liberar a geração.
- **Sorteio sem repetição.** Cada arquivo entra no máximo uma vez na mesma prova. As objetivas vêm primeiro, na ordem da folha de respostas.
- **Modelos e imagens.** Use o cabeçalho e os estilos de LaTeX incluídos ou adapte os arquivos de [Base_provas](Base_provas/). Cada assunto pode ter suas próprias figuras.
- **Compilação automática.** Revise a distribuição, confirme o sorteio e acompanhe o progresso. O programa salva o arquivo LaTeX e o PDF numerados e mantém os auxiliares em uma pasta temporária.

## Instalação no Windows

**[Baixar TeXame 1.0.0 para Windows 10 e 11 x64 (149 MB)](https://github.com/izaiasneri/TeXame/releases/download/v1.0.0/TeXame_Setup.exe)** · [Manual em PDF](https://github.com/izaiasneri/TeXame/releases/download/v1.0.0/Manual_TeXame.pdf) · [SHA-256](https://github.com/izaiasneri/TeXame/releases/download/v1.0.0/SHA256.txt)

O instalador inclui Python, PySide6 e o compilador pdfLaTeX com os pacotes necessários aos modelos fornecidos. O aplicativo funciona offline.

1. Baixe e execute **TeXame_Setup.exe**. Se já usa o TeXame, feche o programa antes de atualizar.
2. Escolha se deseja um atalho na área de trabalho e clique em **Instalar**.
3. Clique em **Abrir TeXame**. Use **Banco de questões** para cadastrar os enunciados e **Atualizar** para recarregar a lista.

Os arquivos ficam em `%LOCALAPPDATA%\Programs\TeXame`. O instalador não tem assinatura digital. Para conferir a integridade, execute `Get-FileHash .\TeXame_Setup.exe -Algorithm SHA256` no PowerShell na pasta do download e compare o resultado com o arquivo SHA-256 da versão.

### Executar pelo código-fonte (opcional)

As instruções a seguir são para quem deseja rodar o código Python diretamente. Se você instalou o executável, siga para [Banco de questões](#banco-de-questões).

Instale [Python](https://www.python.org/downloads/windows/) 3.10 ou superior, em uma versão compatível com PySide6, e uma distribuição LaTeX como o [TeX Live](https://tug.org/texlive/). Confirme no PowerShell que os dois comandos estão disponíveis no `PATH`.

~~~powershell
python --version
pdflatex --version
~~~

#### 1. Baixe o projeto

[Baixe o ZIP](https://github.com/izaiasneri/TeXame/archive/refs/heads/main.zip), extraia os arquivos e abra o PowerShell na pasta que contém `requirements.txt`. Se preferir usar Git, execute estes comandos para baixar e entrar na pasta.

~~~powershell
git clone https://github.com/izaiasneri/TeXame.git
cd TeXame
~~~

#### 2. Instale as dependências e abra o programa

~~~powershell
python -m pip install -r requirements.txt
python texame.py
~~~

Nas próximas vezes, dê dois cliques em **TeXame.bat**. O botão **Manual de instruções**, no canto superior direito, abre o [guia ilustrado](docs/Manual_TeXame.pdf) no leitor de PDF do computador.

## Banco de questões

> **O banco começa vazio.** O repositório inclui os modelos LaTeX. As provas e os enunciados ficam no computador do professor. As telas preenchidas deste guia usam dados de demonstração.

Na primeira abertura, o TeXame cria a pasta `questões` com 13 assuntos de Cálculo Numérico. O contador acima da lista mostra o total de dissertativas e objetivas disponíveis. Ao lado de **Assuntos da prova**, outro contador indica quantas provas já foram salvas.

![Primeira abertura do TeXame com o banco vazio, os botões do cabeçalho e os contadores zerados](docs/telas/inicio.png)

1. Clique em **Banco de questões** para abrir a pasta no Explorador de Arquivos.
2. Escolha a subpasta do assunto ou crie uma nova. Salve cada enunciado em um arquivo `.tex` separado, em UTF-8.
3. Comece o nome com **d** para dissertativas ou **o** para objetivas. Use nomes diferentes para cada questão.
4. Volte ao TeXame e clique em **Atualizar**. Na coluna **Disp. D / O**, o primeiro valor indica dissertativas e o segundo, objetivas.

### Organização dos arquivos

A estrutura abaixo ilustra como organizar seus arquivos locais.

~~~text
TeXame/
├── Base_provas/                 Modelos, cabeçalho e estilos LaTeX
├── docs/                        Manual e imagens da interface
├── img/                         Logotipo e ícone do aplicativo
├── questões/
│   ├── bases-numericas/
│   └── bissecção/
│       ├── dbissec01.tex        Dissertativa
│       ├── obissec01.tex        Objetiva
│       └── img/
│           └── grafico.png      Figura do assunto
└── Provas/                      Criada ao gerar a primeira prova
    ├── prova01.tex
    └── prova01.pdf
~~~

### Formato dos enunciados

Escreva o conteúdo sem preâmbulo e sem o ambiente `document`. O TeXame envolve o enunciado no ambiente `questao` quando ele ainda não está presente. Para uma dissertativa, basta escrever o enunciado. Para uma objetiva, use quatro alternativas, como neste modelo.

~~~tex
Insira o enunciado aqui.

\begin{alternativas}
  \item Primeira alternativa
  \item Segunda alternativa
  \item Terceira alternativa
  \item Quarta alternativa
\end{alternativas}
~~~

Para incluir uma figura, salve-a em `img` dentro da pasta do assunto. Por exemplo, uma questão de Bissecção pode usar `questões/bissecção/img/grafico.png` com o comando abaixo.

~~~tex
\includegraphics[width=0.7\linewidth]{grafico.png}
~~~

## Primeira prova

Para reproduzir a tela do início deste guia, cadastre pelo menos as quantidades indicadas abaixo. Escolha **6** em **Total de questões**, selecione **Híbrida** e defina **3 dissertativas**. O TeXame reserva as outras 3 vagas para objetivas.

| Assunto | Dissertativas (azul) | Objetivas (verde) | Total |
|---|---:|---:|---:|
| Bases numéricas | 2 | 0 | 2 |
| Bissecção | 1 | 2 | 3 |
| Derivadas numéricas | 0 | 1 | 1 |
| **Total** | **3** | **3** | **6** |

Use **+** e **−** ou digite as quantidades nas colunas. Ao completar o total, os assuntos livres ficam esmaecidos. Para trocar uma questão, reduza primeiro a quantidade na coluna correspondente. Desmarcar um assunto zera a linha inteira.

### Prévia e compilação

| 1. Confira a seleção | 2. Acompanhe a geração |
|---|---|
| ![Janela de prévia com os assuntos, totais e botões Cancelar e Iniciar](docs/telas/previa.png) | ![Progresso da segunda etapa de compilação em 60%](docs/telas/progresso.png) |
| Clique em **Gerar prova**. Confira os totais. **Cancelar** permite editar a seleção sem criar arquivos. | Clique em **Iniciar** para sortear e compilar. Ao chegar a 100%, a janela fecha e o PDF abre automaticamente. |

Use **Limpar** para voltar à configuração inicial de cinco dissertativas. As provas salvas e o banco permanecem intactos.

### Onde ficam as provas?

Em `Provas/`, cada avaliação recebe um par de arquivos, como `prova01.tex` e `prova01.pdf`. A numeração continua a partir do maior número existente. O contador considera o par uma única prova.

**Guarde o PDF aprovado.** O arquivo principal usa caminhos relativos para ler o banco e os modelos. Se precisar recompilar exatamente a mesma prova no futuro, preserve também as versões originais dos enunciados, das figuras e dos modelos.

## Solução de problemas

| Situação | O que verificar |
|---|---|
| O programa não abre | Execute `python texame.py` no PowerShell para ver a mensagem de erro. Confira se instalou as dependências com o mesmo Python. |
| Um arquivo não aparece na contagem | Confira o prefixo, a extensão `.tex` e a pasta do assunto. Verifique se o arquivo tem conteúdo e clique em **Atualizar**. |
| **Gerar prova** está desabilitado | Compare os totais com a distribuição solicitada e com a disponibilidade de cada tipo por assunto. |
| A compilação falhou | Confira `pdflatex --version` e o diagnóstico exibido. O arquivo `.tex` preservado em `Provas/` identifica os enunciados utilizados. |
| O PDF não abriu | Localize o arquivo em `Provas/` e verifique o leitor de PDF padrão do Windows. |

Na versão em código-fonte, para testar os três formatos sem usar seu banco, execute `python check_tex.py`. O teste utiliza arquivos temporários e requer o pdfLaTeX instalado.

---

Programa elaborado por **Prof. Izaias Neri**.
