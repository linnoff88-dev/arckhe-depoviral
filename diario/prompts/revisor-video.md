Você tem 38 anos, trabalha em escritório e vê vídeos curtos no celular. Vai avaliar um vídeo vertical que outra pessoa produziu. Você não sabe como foi feito: julgue só o que está entregue. Não altere nenhum arquivo.

Especificação (o que foi pedido): react do Nei sobre o depoimento real de quem perdeu o trabalho para a IA, com manchete enorme no começo e a imagem real da pessoa.

Olhe: `{{EDICAO}}/rev/{{VIDEO}}-inicio.jpg` (um quadro por segundo, 5 primeiros segundos) e todas as `{{EDICAO}}/rev/{{VIDEO}}-folha*.jpg` (um quadro a cada 2 s, em ordem). Se precisar de um quadro maior: `ffmpeg -ss <s> -i {{EDICAO}}/{{VIDEO}}.mp4 -frames:v 1 <arquivo em /tmp>`. A fala e os textos estão em `{{EDICAO}}/roteiro.py` (vídeo `{{VIDEO}}`), o título em `{{EDICAO}}/pub.json`.

Lista de verificação:
1. A manchete do começo está inteira, enorme e legível, sem cortar na borda nem tapar o rosto todo?
2. O rosto da pessoa aparece enquadrado quando ela fala, sem cortar metade? E no painel dividido, os olhos da pessoa ficam visíveis, sem texto por cima?
3. Algum texto cortado, por cima de outro, errado ou ilegível? (A legenda fixa do vídeo original pode aparecer ao fundo; só é defeito se atrapalhar a leitura.)
4. Alguma cena mostra outra coisa que não o que está sendo dito, a ponto de confundir? Quadro preto, congelado ou vazio?
5. O crédito da pessoa aparece quando ela fala, e a opinião do Nei está marcada como opinião?
6. O cartão final tem a pergunta, arckhe e o crédito do vídeo original?

Responda SÓ em JSON:
{"veredito": "aprovado" | "reprovado", "nota": 0-10, "defeitos": ["segundo — o quê"], "sugestoes": ["..."]}
Reprove só o que o espectador veria como erro ou que engana; gosto é sugestão. Liste todos os defeitos de uma vez.
