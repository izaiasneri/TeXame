# TeXame — Cálculo Numérico

Aplicativo desktop em Python e PySide6 para montar provas dissertativas, objetivas ou híbridas de 5 a 10 questões. O TeXame sorteia os arquivos conforme a distribuição escolhida e compila o PDF usando os modelos LaTeX incluídos.

[Manual de instruções](docs/Manual_TeXame.pdf)

## Instalação

Instale Python 3.10 ou superior e uma distribuição LaTeX com pdfLaTeX disponível no PATH. Na pasta do projeto, execute:

~~~sh
python -m pip install -r requirements.txt
python texame.py
~~~

No Windows, depois da instalação, abra TeXame.bat com dois cliques.

## Primeira prova

O repositório não inclui provas nem banco de questões. O programa cria as pastas dos assuntos na primeira abertura. Clique em **Banco de questões**, cadastre os seus arquivos e clique em **Atualizar**. As quantidades exibidas no manual são ilustrativas.

Para experimentar, escolha 5 questões, marque Híbrida e defina 2 dissertativas e 3 objetivas. Na linha Bissecção, indique 1 dissertativa e 2 objetivas. Em Bases numéricas, indique 1 de cada tipo. Use os botões de cada coluna diretamente. Desmarcar um assunto zera as duas colunas. Clique em Gerar prova e confira a prévia. Iniciar sorteia as questões e compila a prova. Cancelar mantém a seleção sem gerar arquivos. Os números D / O indicam o estoque de dissertativas e objetivas.

## Banco

Cada subpasta de questões representa um assunto. Para adicionar assuntos ou arquivos com o programa aberto, clique em Atualizar.

Use um arquivo UTF-8 por questão. Comece o nome com d ou o e termine com .tex. Escreva o enunciado sem preâmbulo. Nas objetivas, use o ambiente alternativas com quatro itens. Também é possível incluir o ambiente questao completo com pontuação opcional. 

## Imagens das questões

Cada assunto tem sua própria pasta img, criada ao abrir ou atualizar o banco. Para usar questões/bissecção/img/grafico.png, escreva no arquivo da questão:

~~~tex
\includegraphics[width=0.7\linewidth]{grafico.png}
~~~

Também funciona com img/grafico.png. Assuntos diferentes podem ter imagens com o mesmo nome. A pasta Base_provas/img continua disponível para imagens compartilhadas.

## Saída

Iniciar cria Provas/provaXX.tex e Provas/provaXX.pdf e abre o PDF automaticamente. Os auxiliares são temporários. As referências usam diretamente Base_provas e questões. Alterar ou excluir uma questão pode afetar provas já geradas. Para preservar uma versão final, guarde o PDF. Os comentários antes de cada inclusão indicam a origem. O próximo número segue o maior número existente em Provas. As objetivas vêm primeiro para corresponder à folha de respostas.

O pdfLaTeX deve estar disponível no PATH. Em caso de erro, o programa preserva o .tex e mostra o diagnóstico. Para testar os três formatos com dados temporários e TeX Live instalado, execute python check_tex.py. O teste usa uma pasta temporária.
