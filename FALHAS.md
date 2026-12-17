# FALHAS

| data | o que quebrou | menor correção | tipo |
|---|---|---|---|
| 2026-12-17 | a cota do Claude acabou no meio do caso e a produção ficou parada, sem nova tentativa | `retoma()` em `diario/depoviral.py` religa o serviço 10 min depois da volta da cota | infra |
| 2026-12-17 | no painel de cima o texto (135 px, 2 linhas) cobria os olhos da pessoa quando ela está perto da câmera | `motor/palco.html`: imagem 90 px mais alta quando há texto e texto em 104 px | infra |
| 2026-12-16 | a tradução EN veio com uma palavra em coreano no meio da frase | depois do `arckhe-traduz`, `grep -nP` por caracteres não latinos nas páginas en/ e es/ | infra |
| 2026-12-16 | guia prometia crédito e aviso "o tempo todo", música separada e omitia o inemavox | conferir cada promessa de tela contra `motor/palco.html` e os vídeos antes do revisor | prompt |
| 2026-12-16 | guia dizia que a manchete "A IA destruiu meu futuro" foi "tirada da boca dela"; é o título do vídeo da Emily, ela não fala a frase | conferir toda aspa do guia em `ref/tr/transcript.txt`; texto corrigido nas 3 línguas | prompt |
| 2026-12-14 | lives3: distribuição TikTok/Instagram parou com o token do `gh` vencido | `gh auth login` + `yt-pubx distribuir --canal lives3 <id>` | infra |
| 2026-12-13 | manchete cortada na borda: o texto foi medido antes de a fonte carregar | `render.mjs` espera `document.fonts.load('100px M')` e falha se não carregar | infra |
| 2026-12-13 | crédito "História de Emily Hong" sobre a opinião do Nei | rótulo ANÁLISE/OPINIÃO pelos cartões e por `op=` no roteiro | prompt |
| 2026-12-13 | legenda "arckhe ponto" no lugar de arckhe | troca de "arckhe ponto club" no alinhamento da legenda | prompt |
